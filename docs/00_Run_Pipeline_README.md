# 00 — Run Pipeline

## Purpose

Orchestrate the complete Programmatic Advertising Analytics & Optimization workflow using fresh Jupyter kernels. The pipeline runs selected notebooks in dependency order, preserves their execution outputs, checks expected deliverables and reports elapsed time. It generates Streamlit and/or static web dashboard releases according to the selected mode.

## Project structure and prerequisites

Use Python 3.12 (the tested environment used 3.12.5), Jupyter, `nbformat`, `nbclient`, and the dependencies required by the selected child notebooks. Install the relevant notebook kernel and ensure sufficient disk space and memory. Place the original iPinYou dataset under `archive/ipinyou.contest.dataset/training2nd/` in the project root. The pipeline locates the project root by searching the current directory and its parents for `notebooks/00_Run_Pipeline.ipynb`. If not found, it searches for `00_Run_Pipeline.ipynb` directly in those directories. Project root detection is independent of source data availability. Child kernels execute with the project root as their working directory.

## Pipeline stages

| Stage | Notebook | Deliverables |
|---|---|---|
| 01 | Data Preprocessing and Load | Seven processed datasets |
| 02 | Data Quality and Standardization | Ten standardized event/reference datasets |
| 03 | Data Modeling | Fifteen analytical tables and model validation manifest |
| 04 | Business Performance Analysis | Analytical findings and optimization scenarios in notebook outputs |
| 05 | Reporting Datamart | Nine reporting Parquet tables and reporting validation manifest |
| 06 | Dashboard Development | Streamlit entry point, shared modules, theme and seven pages |
| 07 | Web Dashboard Development | Static web release with 12 compressed analytical tables and optional independent validation |

```mermaid
flowchart TD
    A[01 Preprocessing] --> B[02 Standardization]
    B --> C[03 Data modeling]
    C --> D[04 Business analysis]
    C --> E[05 Reporting datamart]
    E --> F[06 Streamlit dashboard]
    E --> G[07 Web dashboard and independent validation]
```

Notebook 04 is executed before Notebook 05 in full mode, but Notebook 05 reads the persisted analytical model rather than Notebook 04 outputs.

## Execution modes

Set `execution_mode` in Section 1, then restart the kernel and run all cells.

| Mode | Stages | Required existing inputs |
|---|---|---|
| `full` (default) | 01–07 | Raw source data, logo and browser dependencies (when validation enabled) |
| `data_preparation` | 01–03 | Raw source data |
| `business_analysis` | 04 | Analytical model |
| `reporting_dashboard` | 05–06 | Analytical model |
| `dashboard_only` | 06 | Reporting datamart |
| `reporting_web_dashboard` | 05, 07 | Analytical model |
| `web_dashboard_only` | 07 | Reporting datamart and logo |
| `web_validation_only` | 07 | Reporting datamart and generated web dashboard, logo and browser dependencies |

Independent validation is integrated into Notebook 07. `RUN_WEB_VALIDATION = True` (default) enables it for modes containing stage 07; set it to `False` for build-only execution. `web_validation_only` forces validation with existing exports and regenerates application assets. Validation is not needed to view either dashboard. Notebook 06 is not required for the HTML dashboard.

## Execution and validation design

- Uses `NotebookClient` with fresh child kernels, unlimited cell timeout and errors disallowed.
- Streams text output, reports cell progress and emits a heartbeat every 60 seconds during long cells.
- Clears prior child outputs before execution and saves completed outputs (including errors if any) using temporary-file replacement.
- Checks expected predecessor and output files; Notebook 04 has no separate exported deliverables.
- Records per-stage and total wall-clock elapsed time and verifies all selected stages are represented in the final summary.

## Final full pipeline execution — December 20, 2026 (stages 01–07)

| Stage | Minutes | Counted checks passed |
|---|---:|---:|
| 01 | 21.28 | PASS (separate validation summaries) |
| 02 | 78.56 | 229/229 |
| 03 | 5.56 | 437/437 |
| 04 | 1.30 | 246/246 |
| 05 | 5.26 | 140/140 |
| 06 | 0.44 | 186/186 |
| 07 | 10.06 | 36/36 aggregate; 12/12 compression; 74/74 independent |
| **Total** | **122.46** | **1,360/1,360** |

All seven stages completed in 7,347.65 seconds (2 hours, 2 minutes, 28 seconds). The counted total includes 1,238 numbered overall checks from stages 02–06 and 122 checks from stage 07. It excludes stage 01's separate summaries and stage 04's 11-component rollup to avoid mixing counting conventions. The count represents executed checks, not unique requirements. Rounded stage times may not sum exactly to the total.

The full run regenerated both dashboards and passed independent web validation. The earlier validation-only orchestration test also passed 74/74 checks in 290.20 seconds.

## Historical full pipeline test — December 14, 2026 (stages 01–06)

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

## Dashboard launch instructions

In full mode, both dashboards are generated and configured validation checks run. Application servers are not kept running by Notebook 00. Open a terminal in the project root after successful generation; no pipeline rerun is needed.

### Launch the Streamlit dashboard

From the project root:

```bash
cd dashboard
python -m streamlit run app.py
```

Open the local URL displayed in the terminal. Keep the terminal running and press Ctrl+C to stop the application. The generated application consumes the persisted reporting datamart; it does not require rerunning the complete pipeline for each launch.

### Launch the prebuilt web dashboard

**[Launch Interactive Web Dashboard](https://ansim-lab.github.io/programmatic-advertising-analytics/web_dashboard/)**

The published web dashboard is accessible directly through GitHub Pages without local installation or pipeline execution.

Alternatively, to launch the prebuilt web dashboard locally, run the following from the project root:

```bash
cd web_dashboard
python -m http.server 8000 --bind 127.0.0.1
```

Open <http://localhost:8000/> in a modern browser. Keep the terminal running; press Ctrl+C to stop the server. Do not open index.html directly from the filesystem. No notebooks, original dataset, reporting datamart or additional Python packages are required for local viewing of the complete prebuilt release.

## Execution evidence and limitations

The December 20 full run verifies consolidated orchestration in the existing local environment. Clean-environment installation remains unverified. The standalone web dashboard has been successfully published on GitHub Pages, and manual post-deployment functionality checks passed across all seven analytical pages, including chart rendering, interactive filters, reset functionality, navigation, and the Optimization Simulator. Notebook 07 has passed independent validation in standalone full-build and reuse runs (74/74 each). Install Playwright and Chromium before selecting validation modes; see the Notebook 07 README. The runner disables automatic browser opening for Notebook 07 during orchestration; the preview server ends with its child kernel. Review child error outputs for local paths before publishing. File presence checks do not replace analytical validation. The original dataset and intermediate data layers are kept local; the portfolio web dashboard uses derived analytical aggregates.

## Development and AI Collaboration

Developed in collaboration with ChatGPT, combining human-led analytical design and decision-making with AI-assisted implementation, testing and documentation.
