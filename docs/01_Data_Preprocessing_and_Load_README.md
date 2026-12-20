# Programmatic Advertising Analytics & Optimization

**Final full-pipeline run (December 20, 2026):** 21.28 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

## 01 Data Preprocessing and Load

[00](00_Run_Pipeline_README.md) | [01](01_Data_Preprocessing_and_Load_README.md) | [02](02_Data_Quality_and_Standardization_README.md) | [03](03_Data_Modeling_README.md)

## Purpose
Prepare iPinYou Season 2 training files and establish memory-efficient SQL access for subsequent quality assessment. The original archive is preserved.

## Inputs and implementation
Source directory: `archive/ipinyou.contest.dataset/training2nd/`. Event files are read in chunks of 500,000 records with explicit source schemas; reference files are parsed separately. Large event datasets are stored in Snappy-compressed Parquet and smaller datasets in CSV. File inventories and DuckDB views are reconciled before cleanup.

```mermaid
flowchart LR
 A[Compressed source logs] --> B[Chunked Parquet conversion]
 R[Reference files] --> C[Reference parsing]
 B --> D[Processed files]
 C --> D
 D --> E[DuckDB views and validation]
```

## Recorded results
| File | Records | Attributes |
|---|---:|---:|
| bids.parquet | 53,289,330 | 21 |
| impressions.parquet | 12,237,087 | 24 |
| clicks.csv | 9,978 | 24 |
| conversions.csv | 494 | 24 |
| city.csv | 362 | 2 |
| region.csv | 35 | 2 |
| user_profile_tags.csv | 44 | 2 |
| Total | 65,537,330 | 99 |

31 source files were consolidated into seven datasets occupying 5.5521 GiB. Seven SQL views passed row and column reconciliation. Registration took 1.24 seconds and validation 0.08 seconds; earlier recorded internal runtime was 19.70 minutes. Cleanup passed.

## Scope and next stage
Structural reconciliation does not establish attribute validity or event uniqueness. SQL views are session-scoped. Notebook 02 independently opens the processed files and performs analytical cleaning and standardization.

## Evidence and references

- [Implementation notebook](../notebooks/01_Data_Preprocessing_and_Load.ipynb) — executed implementation; figures are from saved outputs.
- [Development standards](DEVELOPMENT_STANDARDS.md)
- Zhang et al., *Real-Time Bidding Benchmarking with iPinYou Dataset*, [arXiv:1407.7073](https://arxiv.org/abs/1407.7073).
