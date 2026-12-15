# 00 — Run Pipeline

## Purpose

Orchestrate the complete Programmatic Advertising Analytics & Optimization workflow using fresh Jupyter kernels. The pipeline runs six notebooks in dependency order, preserves their execution outputs, checks expected deliverables and reports elapsed time. It generates the Streamlit application but does not start the server.

## Project structure and prerequisites

Use Python 3.12 (the tested environment used 3.12.5), Jupyter, `nbformat`, `nbclient`, and the dependencies required by the six child notebooks. Install the relevant notebook kernel and ensure sufficient disk space and memory. Place the original iPinYou dataset under `archive/ipinyou.contest.dataset/training2nd/` in the project root. The pipeline locates the project root by searching the current directory and its parents for `notebooks/00_Run_Pipeline.ipynb`. If not found, it searches for `00_Run_Pipeline.ipynb` directly in those directories. Project root detection is independent of source data availability. Child kernels execute with the project root as their working directory.

## Pipeline stages

| Stage | Notebook | Deliverables |
|---|---|---|
| 01 | Data Preprocessing and Load | Seven processed datasets |
| 02 | Data Quality and Standardization | Ten standardized event/reference datasets |
| 03 | Data Modeling | Fifteen analytical tables and model validation manifest |
| 04 | Business Performance Analysis | Analytical findings and optimization scenarios in notebook outputs |
| 05 | Reporting Datamart | Nine reporting Parquet tables and reporting validation manifest |
| 06 | Dashboard Development | Streamlit entry point, shared modules, theme and seven pages |

```mermaid
flowchart TD
    A[01 Preprocessing] --> B[02 Standardization]
    B --> C[03 Data modeling]
    C --> D[04 Business analysis]
    C --> E[05 Reporting datamart]
    E --> F[06 Dashboard development]
```

Notebook 04 is executed before Notebook 05 in full mode, but Notebook 05 reads the persisted analytical model rather than Notebook 04 outputs.

## Execution modes

Set `execution_mode` in Section 1, then restart the kernel and run all cells.

| Mode | Stages | Required existing inputs |
|---|---|---|
| `full` (default) | 01–06 | Raw source data |
| `data_preparation` | 01–03 | Raw source data |
| `business_analysis` | 04 | Analytical model and manifest |
| `reporting_dashboard` | 05–06 | Analytical model and manifest |
| `dashboard_only` | 06 | Reporting datamart and manifest |

## Execution and validation design

- Uses `NotebookClient` with fresh child kernels, unlimited cell timeout and errors disallowed.
- Streams text output, reports cell progress and emits a heartbeat every 60 seconds during long cells.
- Clears prior child outputs before execution and saves completed outputs (including errors if any) using temporary-file replacement.
- Checks expected predecessor and output files; Notebook 04 has no separate exported deliverables.
- Records per-stage and total wall-clock elapsed time and verifies all selected stages are represented in the final summary.

## Full pipeline test — December 14, 2026

| Stage | Minutes | Counted checks passed |
|---|---:|---:|
| 01 | 22.40 | Processed dataset and DuckDB view validation: PASS; individual counts not printed |
| 02 | 87.14 | 233/233 |
| 03 | 6.04 | 437/437 |
| 04 | 1.43 | 246/246 |
| 05 | 6.13 | 140/140 |
| 06 | 0.50 | 186/186 |
| **Total** | **123.64** | **1,242/1,242** |

All six stages completed; no saved error outputs were found. The counted total includes 147 explicitly numbered overall validation summaries from child notebooks, not repeated parent logs. Notebook 04's separate 11-component overall summary is excluded to avoid double counting. Dashboard display was confirmed locally by the project author after regeneration.

Data preparation and modeling account for approximately 93.48% of runtime; standardization alone accounts for 70.48%. Reporting and dashboard generation take 6.63 minutes combined. These are local measurements, not deployment benchmarks.

## Launch the dashboard

From the project root:

```bash
cd dashboard
python -m streamlit run app.py
```

The generated application consumes the persisted reporting datamart; it does not require rerunning the complete pipeline for each launch.

## Publication and limitations

The publication notebooks retain the tested source and execution results, with personal local paths redacted in saved outputs. Re-execution may regenerate local paths. The full pipeline requires the original data and appropriate resources; the dashboard has not yet been verified in a clean hosted environment. Dataset redistribution permissions and output privacy require review before public publication. Notebook 02 retains two initialization cells and local resource defaults remain unchanged to preserve the tested execution behavior.
