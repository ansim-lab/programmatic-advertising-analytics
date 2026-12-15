# Programmatic Advertising Analytics & Optimization

*From large-scale auction data to actionable advertising intelligence*

An end-to-end analytics project combining large-scale data engineering, dimensional modeling, business performance analysis and interactive decision support to identify opportunities for improving bidding efficiency, media cost effectiveness and advertising outcomes.

**Technologies:** Python · DuckDB SQL · Pandas · NumPy · PyArrow · Parquet · Jupyter · Streamlit · Plotly

**Interactive dashboard:** Developed and validated locally. Explore the dashboard screenshots and reproducible implementation below.

![Executive Overview](images/01_Executive_Overview.png)

| Project scale | Recorded results |
|---|---:|
| Bidding opportunities | 53.3 million |
| Consolidated impressions | 12.2 million |
| Analytical tables | 15 |
| Interactive dashboard pages | 7 |
| Historical optimization scenarios | 144 |
| Counted validation checks passed | 1,242/1,242 |

## 1. Business Objectives

Help demand-side platform (DSP) stakeholders improve bidding and media cost efficiency while maintaining delivery, engagement and acquisition performance.

- Where should advertising bids be allocated?
- How much should be bid for advertising opportunities?
- Which inventory offers stronger cost and outcome efficiency?
- Which targeting characteristics support stronger performance?
- How can exposure frequency be optimized while preserving reach and outcomes?

## 2. Interactive Dashboard

| Page | Business purpose | Screenshot |
|---|---|---|
| Executive Overview | Monitor overall advertising KPIs, trends and advertiser performance | [View](images/01_Executive_Overview.png) |
| Bidding Efficiency | Evaluate auction participation, win rates and bid pricing | [View](images/02_Bidding_Efficiency.png) |
| Media Cost Efficiency | Compare media prices and engagement and acquisition costs | [View](images/03_Media_Cost_Efficiency.png) |
| Inventory & Commercial | Assess domains, placements, creatives and advertiser performance | [View](images/04_Inventory_Commercial.png) |
| Targeting Performance | Explore temporal, geographic, technology and audience performance | [View](images/05_Targeting_Performance.png) |
| Reach & Frequency | Evaluate distinct cookie reach, frequency and exposure efficiency | [View](images/06_Reach_Frequency.png) |
| Optimization Simulator | Explore historical cost and outcome trade-offs | [View](images/07_Optimization_Simulator.png) |
| ↳ Bid Price Optimization | Evaluate historical bid reduction scenarios | [View](images/07a_Bid_Price_Optimization.png) |
| ↳ Ad Exposure Optimization | Evaluate frequency caps and outcome retention | [View](images/07b_Ad_Exposure_Optimization.png) |
| ↳ Inventory Optimization | Evaluate selective domain and creative exclusions | [View](images/07c_Inventory_Optimization.png) |

The application supports interactive filtering, advertiser comparisons, dynamic KPI calculations and historical scenario evaluation. Exact reach and optimization scenarios use the full observation period and All-or-one advertiser selection.

**Optimization simulator:** [Bid Price Optimization](images/07a_Bid_Price_Optimization.png) · [Ad Exposure Optimization](images/07b_Ad_Exposure_Optimization.png) · [Inventory Optimization](images/07c_Inventory_Optimization.png)

## 3. Key Business Findings

| Historical optimization opportunity | Potential media cost reduction | Outcome retention |
|---|---:|---|
| Selective domain exclusion | 13.06% | 94.68% of clicks |
| Combined domain and creative exclusion | 25.20% | 97.03% of converted impressions |
| One impression per advertiser-user | 8.11% | 94.22% of clicks; 94.36% of converted impressions |
| 10% bid reduction | 11.35% | 91.56% of cost-eligible clicks |

The bid result uses the original observed price-eligible baseline. The dashboard separately evaluates incremental savings relative to the price-compatible 0% baseline (approximately 6.78% for the 10% reduction). No overall bid reduction scenario qualifies for acquisition under the implemented screening criteria.

### Strategic recommendations

- Prioritize selective inventory exclusion testing rather than broad exclusions.
- Evaluate exchange-level acquisition efficiency alongside CPM and win rate.
- Test advertiser-specific frequency caps and outcome guardrails.
- Validate source pricing conventions before implementing bid adjustments.
- Use controlled experiments to validate historical optimization hypotheses.

These historical scenarios are not causal forecasts. Savings across approaches are not additive.

## 4. Technical Architecture

```mermaid
flowchart TD
    A["Raw Source Data — 31 source files"] --> B["01 — Data Preprocessing & Load — 7 processed datasets"]
    B --> C["02 — Quality & Standardization — 10 standardized datasets"]
    C --> D["03 — Data Modeling — 15 analytical tables"]
    D --> E["04 — Business Performance Analysis — Insights & recommendations"]
    D --> F["05 — Reporting Datamart — 9 reporting tables"]
    F --> G["06 — Dashboard Development — 7 interactive pages"]

    classDef source fill:#e2e8f0,stroke:#64748b,color:#334155
    classDef process fill:#dbeafe,stroke:#3975b5,color:#1e40af
    classDef analysis fill:#f3e8ff,stroke:#8063b5,color:#6b21a8
    classDef reporting fill:#dcfce7,stroke:#25846c,color:#166534

    class A source
    class B,C process
    class D,E analysis
    class F,G reporting
```

Notebook 00 orchestrates all six stages. Notebooks 04 and 05 independently consume the analytical model; Notebook 05 does not depend on exported results from Notebook 04.

| Stage | Implementation | Deliverable |
|---|---|---|
| 00 | [Run Pipeline](notebooks/00_Run_Pipeline.ipynb) | End-to-end orchestration |
| 01 | [Data Preprocessing and Load](notebooks/01_Data_Preprocessing_and_Load.ipynb) | Seven processed datasets |
| 02 | [Data Quality and Standardization](notebooks/02_Data_Quality_and_Standardization.ipynb) | Ten standardized datasets |
| 03 | [Data Modeling](notebooks/03_Data_Modeling.ipynb) | Fifteen analytical tables and validation manifest |
| 04 | [Business Performance Analysis](notebooks/04_Business_Performance_Analysis.ipynb) | Business insights and optimization scenarios |
| 05 | [Reporting Datamart](notebooks/05_Reporting_Datamart.ipynb) | Nine reporting tables and validation manifest |
| 06 | [Dashboard Development](notebooks/06_Dashboard_Development.ipynb) | Seven-page Streamlit application |

## 5. Large-Scale Data Engineering

- Chunked ingestion of compressed event logs and conversion to Parquet.
- Memory-aware DuckDB SQL processing and selective materialization.
- Cross-event consistency assessment and deduplication.
- Evidence-based recovery of missing attributes.
- User-agent normalization and technology classification.
- Geographic, inventory and audience standardization.
- Integrity validation and temporary resource cleanup.

## 6. Analytical Data Model

The dimensional model contains two fact tables, twelve dimensions and one audience profile–tag bridge. Bidding and impression facts preserve their respective analytical grains and metric eligibility rules.

SQL window functions, grouping sets and conditional aggregations support performance analysis, chronological exposure evaluation and historical optimization scenarios. Audience membership logic prevents double counting across overlapping interest segments.

## 7. Data Transformation & Storage Optimization

| Data layer | Files | Approximate recorded storage | Transformation |
|---|---:|---:|---|
| Raw source data (uncompressed) | 31 | 20.12 GiB | Original event logs and reference files |
| Processed data | 7 | 5.55 GiB | Chunked ingestion and Parquet conversion |
| Standardized data | 10 | 3.13 GiB | Deduplication, attribute recovery and standardization |
| Analytical model | 15 | 3.20 GiB | Dimensional modeling and analytical enrichment |
| Reporting datamart | 9 | 121.5 MiB | Reporting aggregation and compression |

Through large-scale data processing, compression, evidence-based data standardization, dimensional modeling and reporting aggregation, the project transforms 20.12 GiB of original uncompressed source data into a compact reporting datamart of approximately 121.5 MiB, achieving a **99.41% reduction in storage footprint**.

The reporting datamart occupies approximately 1/170 of the original uncompressed source data footprint, enabling efficient interactive business intelligence without loading the original event datasets.

The analytical model retains detailed event-level analytical capabilities, while the reporting datamart provides a specialized, dashboard-ready representation of business metrics and optimization scenarios.

Reporting implementation includes shared hourly aggregates, population-aware KPI calculations, deduplicated audience membership, exact reach at supported grains, historical scenario tables, ZSTD and SNAPPY compression, parameterized SQL and cached query results. The dashboard reads the reporting datamart directly without requiring the raw data or full analytical model at runtime.

## 8. Reproducibility and Quality Assurance

The workflow supports independent notebook execution with appropriate upstream inputs, fresh kernels, input and output validation, persisted data contracts, metric-specific eligibility rules and execution monitoring.

### End-to-end execution results

The complete analytical pipeline was successfully executed using Python 3.12.5, from original compressed source files to the interactive Streamlit application.

**Final full-pipeline execution: December 14, 2026**

| Pipeline stage | Execution time (minutes) | Counted validation checks passed |
|---|---:|---:|
| Data Preprocessing and Load | 22.40 | PASS |
| Data Quality and Standardization | 87.14 | 233/233 |
| Data Modeling | 6.04 | 437/437 |
| Business Performance Analysis | 1.43 | 246/246 |
| Reporting Datamart | 6.13 | 140/140 |
| Dashboard Development | 0.50 | 186/186 |
| **Total pipeline execution** | **123.64** | **1,242/1,242** |

The complete workflow was executed in approximately 2 hours and 4 minutes, with all six implementation stages completed successfully.

All 1,242 counted validation checks passed. Notebook 01 also passed its overall validation stages, although individual check counts were not included in the final orchestration summary.

See the [pipeline execution summary](docs/00_Run_Pipeline_README.md) for validation counting methodology. Runtime is environment-dependent.

## 9. Getting Started — Three Ways to Explore the Project

| | Explore Screenshots | Run the Dashboard Locally | Reproduce the Pipeline |
|---|---|---|---|
| Intended audience | Recruiters and business stakeholders | Analysts and technical reviewers | Analysts and data engineers |
| Installation required | No | Yes | Yes |
| Required data | None | Generated reporting datamart | Original source dataset |
| Main deliverable | Dashboard previews | Interactive Streamlit dashboard | Complete analytical workflow |

### Option A — Explore the dashboard screenshots

Review the seven dashboard pages and optimization simulator screenshots in [Section 2](#2-interactive-dashboard).

No installation or dataset download is required. A publicly hosted interactive application is not currently available.

### Option B — Run the interactive dashboard locally

Generate the reporting datamart and validation manifest using the analytical pipeline described in Option C.

Once these files are available, run the following commands from the project root using Python 3.12.5:

```bash
pip install -r requirements.txt
cd dashboard
python -m streamlit run app.py
```

The full pipeline does not need to be rerun for each dashboard launch.

### Option C — Reproduce the complete analytical pipeline

1. Install Python 3.12.5 and the project dependencies using `pip install -r requirements.txt`.
2. Obtain the original iPinYou Season 2 dataset from the original provider.
3. Place the source files in `archive/ipinyou.contest.dataset/training2nd/`.
4. Open [00_Run_Pipeline.ipynb](notebooks/00_Run_Pipeline.ipynb) in Jupyter.
5. Select the `full` execution mode.
6. Restart the kernel and run all cells.

The complete pipeline and dashboard were validated locally. Clean-environment installation and hosted deployment have not been independently verified.

## 10. Repository Structure and Documentation

```text
programmatic-advertising-analytics/
├── dashboard/
├── docs/
├── images/
├── notebooks/
├── .gitignore
├── requirements.txt
└── README.md
```

| Directory | Purpose |
|---|---|
| `dashboard/` | Streamlit application and shared components |
| `docs/` | Detailed technical documentation |
| `images/` | Dashboard screenshots and branding logo |
| `notebooks/` | Seven reproducible implementation notebooks |

Raw source data, intermediate datasets, the reporting datamart, temporary files, local credentials and previous project versions are excluded from the public repository.

The reporting datamart is generated locally through the reproducible analytical pipeline and is not distributed with the repository.

### Stage documentation

- [00 Run Pipeline](docs/00_Run_Pipeline_README.md)
- [01 Data Preprocessing and Load](docs/01_Data_Preprocessing_and_Load_README.md)
- [02 Data Quality and Standardization](docs/02_Data_Quality_and_Standardization_README.md)
- [03 Data Modeling](docs/03_Data_Modeling_README.md)
- [04 Business Performance Analysis](docs/04_Business_Performance_Analysis_README.md)
- [05 Reporting Datamart](docs/05_Reporting_Datamart_README.md)
- [06 Dashboard Development](docs/06_Dashboard_Development_README.md)

## 11. Data Source and Attribution

This independent, non-commercial analytics portfolio project uses the publicly released **iPinYou Global RTB Bidding Algorithm Competition Dataset (2013)**.

The analysis focuses on the Season 2 training dataset, covering June 6–12, 2013, and includes historical bidding, impression, click and conversion events from real programmatic advertising campaigns.

The project extends the original research dataset through large-scale data engineering, dimensional modeling, business performance analysis, interactive visualization and historical optimization scenario evaluation.

All rights to the original dataset remain with the respective rights holders. Neither the original event-level datasets nor the derived analytical and reporting datasets are distributed through this repository.

The repository provides the analytical implementation, documentation and reproducible workflow required to generate these datasets from the original source data.

The project is intended for educational and professional portfolio purposes and is not affiliated with or endorsed by iPinYou.

**Original dataset sources:**

- [iPinYou Competition — Dataset Release](http://contest.ipinyou.com/data-release.html)
- [Computational Advertising Research Data](http://data.computational-advertising.org/)

## 12. Analytical Limitations

- The observation period covers seven historical days; results are not representative of current market conditions.
- Known user identifiers represent cookies, not individual people.
- Monetary estimates depend on the source price denomination assumption and historical exchange rate.
- Sparse conversions limit acquisition-level conclusions.
- Revenue, profit, campaign budgets and original commercial objectives are unavailable.
- Historical scenario evaluation does not simulate future auctions, budget reallocation or replacement inventory.

The findings support further investigation and controlled testing rather than guaranteed future savings.

## Research References

1. Liao, H., Peng, L., Liu, Z., & Shen, X. (2014). *iPinYou Global RTB Bidding Algorithm Competition Dataset.*

   [Original publication — DOI: 10.1145/2648584.2648590](https://doi.org/10.1145/2648584.2648590)

2. Zhang, W., Yuan, S., Wang, J., & Shen, X. (2014). *Real-Time Bidding Benchmarking with iPinYou Dataset.*

   [Research paper — arXiv:1407.7073](https://arxiv.org/abs/1407.7073)

Special acknowledgment is extended to the original dataset creators and researchers for making real-world programmatic advertising data available to the research community.
