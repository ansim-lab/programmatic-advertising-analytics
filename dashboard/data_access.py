"""Shared data access layer for the programmatic advertising dashboard."""

import hashlib
import json
import os
import time
from pathlib import Path

import duckdb


# Application configuration

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTING_DIR = PROJECT_DIR / "reporting_datamart"
MANIFEST_PATH = REPORTING_DIR / "reporting_validation_manifest.json"

MEMORY_LIMIT = os.getenv("DASHBOARD_DUCKDB_MEMORY_LIMIT", "512MB")
THREADS = min(max(1, int(os.getenv("DASHBOARD_DUCKDB_THREADS", "2"))), os.cpu_count() or 1)
CONTRACT_VERSION = 1


def load_manifest():
    """Load and validate the reporting data contract, including mixed-codec metadata."""

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError("Reporting manifest is missing.")

    with MANIFEST_PATH.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    if manifest["contract_version"] != CONTRACT_VERSION:
        raise RuntimeError("Unsupported reporting contract version.")

    if not manifest["validation"] or not all(
        manifest["validation"].values()
    ):
        raise RuntimeError("Reporting validation has not passed.")

    if len(manifest["tables"]) != manifest["inventory"]["tables"]:
        raise RuntimeError("Reporting table inventory mismatch.")

    for table, metadata in manifest["tables"].items():
        codec = metadata.get("compression", manifest.get("compression"))
        if codec not in {"SNAPPY", "ZSTD"}:
            raise RuntimeError(f"Unsupported reporting compression: {table}")
        file_path = REPORTING_DIR / metadata["file"]

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Reporting file is missing: {metadata['file']}"
            )

        if file_path.stat().st_size != metadata["size_bytes"]:
            raise RuntimeError(
                f"Reporting file size mismatch: {table}"
            )

    return manifest


def reporting_fingerprint():
    """Invalidate cached results when the manifest or reporting files change."""
    manifest = load_manifest()
    digest = hashlib.sha256(MANIFEST_PATH.read_bytes())
    for table, metadata in sorted(manifest["tables"].items()):
        stat = (REPORTING_DIR / metadata["file"]).stat()
        digest.update(f"{table}:{stat.st_size}:{stat.st_mtime_ns}".encode())
    return digest.hexdigest()


def create_connection(manifest=None):
    """Register Parquet views; DuckDB automatically decodes each file codec."""

    if manifest is None:
        manifest = load_manifest()

    connection = duckdb.connect(database=":memory:")

    try:
        connection.execute("SET memory_limit = ?", [MEMORY_LIMIT])
        connection.execute(f"SET threads = {THREADS}")
        connection.execute("SET preserve_insertion_order = false")
        connection.execute("SET enable_progress_bar = false")

        for table, metadata in manifest["tables"].items():
            file_path = REPORTING_DIR / metadata["file"]
            file_sql = file_path.as_posix().replace("'", "''")
            table_sql = '"' + table.replace('"', '""') + '"'

            connection.execute(f"""
                CREATE VIEW {table_sql} AS
                SELECT *
                FROM read_parquet('{file_sql}')
            """)

            actual_schema = connection.execute(f"""
                DESCRIBE SELECT * FROM {table_sql}
            """).fetchall()

            actual_schema = [
                {"name": row[0], "type": row[1]}
                for row in actual_schema
            ]

            if actual_schema != metadata["schema"]:
                raise RuntimeError(
                    f"Reporting schema mismatch: {table}"
                )

        return connection

    except Exception:
        connection.close()
        raise


def query_df(connection, sql, parameters=None):
    """Execute a query and return a Pandas DataFrame."""

    if parameters is None:
        return connection.execute(sql).fetchdf()

    return connection.execute(sql, parameters).fetchdf()


def query_scalar(connection, sql, parameters=None):
    """Execute a query and return its first scalar value."""

    if parameters is None:
        result = connection.execute(sql).fetchone()
    else:
        result = connection.execute(sql, parameters).fetchone()

    return result[0] if result else None


def timed_query(connection, sql, parameters=None):
    """Return query results and execution time in seconds."""

    start_time = time.perf_counter()

    result = query_df(connection, sql, parameters)

    return result, time.perf_counter() - start_time
