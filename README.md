# Programmatic Advertising Analytics & Optimization

*From large-scale auction data to actionable advertising intelligence*

**[Launch Interactive Web Dashboard](https://ansim-lab.github.io/programmatic-advertising-analytics/web_dashboard/)**

Explore all seven dashboard pages, interactive filters, and advertising optimization scenarios directly in your browser. No installation required.

An end-to-end analytics project combining large-scale data engineering, dimensional modeling, business performance analysis and interactive decision support to identify opportunities for improving bidding efficiency, media cost effectiveness and advertising outcomes.

**Technologies:** Python · DuckDB SQL · Pandas · NumPy · PyArrow · Parquet · Jupyter · Streamlit · Plotly · HTML · CSS · JavaScript · Playwright

**Interactive dashboards:** Seven analytical pages delivered through a standalone browser application and a separate Streamlit implementation. Explore the [web dashboard instructions](web_dashboard/README.md), screenshots and reproducible workflow below. 

![HTML dashboard — Executive Overview](images/web_dashboard/01_Executive_Overview.png)

| Project scale | Recorded results |
|---|---:|
| Bidding opportunities | 53.3 million |
| Consolidated impressions | 12.2 million |
| Analytical tables | 15 |
| Interactive dashboard pages | 7 |
| Historical optimization scenarios | 144 |
| Final pipeline validation (counted checks) | 1,360/1,360 |
| Final end-to-end execution | 122.46 min |
| Independent web dashboard validation | 74/74 |
| Standalone web dashboard build | 26.04 MiB |

## 1. Business Objectives

Help demand-side platform (DSP) stakeholders improve bidding and media cost efficiency while maintaining delivery, engagement and acquisition performance.

- Where should advertising bids be allocated?
- How much should be bid for advertising opportunities?
- Which inventory offers stronger cost and outcome efficiency?
- Which targeting characteristics support stronger performance?
- How can exposure frequency be optimized while preserving reach and outcomes?

## 2. Interactive Dashboard

| Page | Business purpose | HTML dashboard | Streamlit dashboard |
|---|---|---|---|
| Executive Overview | Monitor overall advertising KPIs, trends and advertiser performance | [View](images/web_dashboard/01_Executive_Overview.png) | [View](images/01_Executive_Overview.png) |
| Bidding Efficiency | Evaluate auction participation, win rates and bid pricing | [View](images/web_dashboard/02_Bidding_Efficiency.png) | [View](images/02_Bidding_Efficiency.png) |
| Media Cost Efficiency | Compare media prices and engagement and acquisition costs | [View](images/web_dashboard/03_Media_Cost_Efficiency.png) | [View](images/03_Media_Cost_Efficiency.png) |
| Inventory & Commercial | Assess domains, placements, creatives and advertiser performance | [View](images/web_dashboard/04_Inventory_Commercial.png) | [View](images/04_Inventory_Commercial.png) |
| Targeting Performance | Explore temporal, geographic, technology and audience performance | [View](images/web_dashboard/05_Targeting_Performance.png) | [View](images/05_Targeting_Performance.png) |
| Reach & Frequency | Evaluate distinct cookie reach, frequency and exposure efficiency | [View](images/web_dashboard/06_Reach_Frequency.png) | [View](images/06_Reach_Frequency.png) |
| Optimization Simulator | Explore historical cost and outcome trade-offs | [View](images/web_dashboard/07_Optimization_Simulator.png) | [View](images/07_Optimization_Simulator.png) |
| ↳ Bid Price Optimization | Evaluate historical bid reduction scenarios | [View](images/web_dashboard/07a_Bid_Price_Optimization.png) | [View](images/07a_Bid_Price_Optimization.png) |
| ↳ Ad Exposure Optimization | Evaluate frequency caps and outcome retention | [View](images/web_dashboard/07b_Ad_Exposure_Optimization.png) | [View](images/07b_Ad_Exposure_Optimization.png) |
| ↳ Inventory Optimization | Evaluate selective domain and creative exclusions | [View](images/web_dashboard/07c_Inventory_Optimization.png) | [View](images/07c_Inventory_Optimization.png) |

Both dashboard implementations support interactive filtering, advertiser comparisons, dynamic KPI calculations and historical scenario evaluation. Exact reach and optimization scenarios use the full observation period and All-or-one advertiser selection. Filter availability depends on the page and analytical grain. The main project preview shows the HTML dashboard. The table provides screenshots of both implementations.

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
    F --> G["06 — Streamlit Dashboard — 7 interactive pages"]
    F --> H["07 — Web Dashboard — 7 interactive pages"]
    H --> I["07 — Independent Validation Phase"]
    F --> I

    classDef source fill:#e2e8f0,stroke:#64748b,color:#334155
    classDef process fill:#dbeafe,stroke:#3975b5,color:#1e40af
    classDef analysis fill:#f3e8ff,stroke:#8063b5,color:#6b21a8
    classDef reporting fill:#dcfce7,stroke:#25846c,color:#166534

    class A source
    class B,C process
    class D,E analysis
    class F,G,H,I reporting
```

Notebook 00 orchestrates the selected stages. Notebooks 04 and 05 independently consume the analytical model. Notebooks 06 and 07 independently consume the reporting datamart; neither depends on the other. Notebook 07 includes a separate, independent validation phase that reconciles the generated web dashboard against the datamart. Validation is not required to view the prebuilt dashboard.

| Stage | Implementation | Deliverable |
|---|---|---|
| 00 | [Run Pipeline](notebooks/00_Run_Pipeline.ipynb) | End-to-end orchestration |
| 01 | [Data Preprocessing and Load](notebooks/01_Data_Preprocessing_and_Load.ipynb) | Seven processed datasets |
| 02 | [Data Quality and Standardization](notebooks/02_Data_Quality_and_Standardization.ipynb) | Ten standardized datasets |
| 03 | [Data Modeling](notebooks/03_Data_Modeling.ipynb) | Fifteen analytical tables and validation manifest |
| 04 | [Business Performance Analysis](notebooks/04_Business_Performance_Analysis.ipynb) | Business insights and optimization scenarios |
| 05 | [Reporting Datamart](notebooks/05_Reporting_Datamart.ipynb) | Nine reporting tables and validation manifest |
| 06 | [Dashboard Development](notebooks/06_Dashboard_Development.ipynb) | Seven-page Streamlit application |
| 07 | [Web Dashboard Development](notebooks/07_Web_Dashboard_Development.ipynb) | Standalone HTML dashboard, compressed analytical exports and independent analytical and browser validation |

## 5. Large-Scale Data Engineering

- Chunked ingestion of compressed event logs and conversion to Parquet.
- Memory-aware DuckDB SQL processing and selective materialization.
- Cross-event consistency assessment and deduplication.
- Evidence-based recovery of missing attributes.
- User-agent normalization and hybrid technology classification using ua-parser and dataset-specific rules.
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

Reporting implementation includes shared hourly aggregates, population-aware KPI calculations, deduplicated audience membership, exact reach at supported grains, historical scenario tables, ZSTD and SNAPPY compression, parameterized SQL and cached query results. The Streamlit dashboard reads the reporting datamart directly without requiring the raw data or full analytical model at runtime.

### Browser delivery optimization

Notebook 07 extracts purpose-specific aggregates, dictionary-encodes JSON and applies lossless gzip compression. The 12 compressed exports and manifest occupy approximately 20.34 MiB; the complete generated release occupies 26.04 MiB before standalone documentation. Local Plotly assets, HTML, CSS and JavaScript support browser-side filtering and scenario calculations without an analytical backend. The complete release is approximately 99.87% smaller than the original uncompressed source footprint; it is a specialized reporting representation, not a lossless copy of the original event logs.

## 8. Reproducibility and Quality Assurance

The workflow supports independent notebook execution with appropriate upstream inputs, fresh kernels, input and output validation, persisted data contracts, metric-specific eligibility rules and execution monitoring.

### End-to-end execution results

The complete analytical pipeline was successfully executed using Python 3.12.5, from original compressed source files to both interactive dashboard applications.

**Final full-pipeline execution (01–07): December 20, 2026**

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

Notebook 07 independently reconciled 3,726,093 analytical export records and checked representative filters, rendered KPIs, selected chart data, optimization scenarios and all seven pages at three desktop viewport sizes. The final run retained 32 QA screenshots locally. The optional Node.js syntax check was skipped because Node.js was unavailable; Chromium validation passed. The standalone web dashboard has been successfully published on GitHub Pages. Manual post-deployment functionality checks passed across all seven analytical pages, including chart rendering, interactive filters, reset functionality, navigation, and the Optimization Simulator.

See the [pipeline execution summary](docs/00_Run_Pipeline_README.md) and [web dashboard documentation](docs/07_Web_Dashboard_Development_README.md) for historical benchmarks, counting methodology and coverage limitations. Runtime is environment-dependent.

## 9. Getting Started — Three Ways to Explore the Project

| | Explore online | Run the prebuilt web dashboard locally | Reproduce the pipeline |
|---|---|---|---|
| Installation required | No | Python 3 for local HTTP serving | Python and project dependencies |
| Required data | None separately | Complete web dashboard folder | Original source dataset |
| Main deliverable | Browser dashboard or screenshots | Interactive HTML dashboard | Complete analytical workflow |

### Option A — Explore online

Review the screenshots in [Section 2](#2-interactive-dashboard). **[Launch Interactive Web Dashboard](https://ansim-lab.github.io/programmatic-advertising-analytics/web_dashboard/)**
.

### Option B — Run the prebuilt web dashboard locally

Retain the complete `web_dashboard/` directory from the generated release. From the project root:

```bash
cd web_dashboard
python -m http.server 8000 --bind 127.0.0.1
```

Open <http://localhost:8000/> in a modern browser. Keep the terminal running and press Ctrl+C to stop the server. No additional Python packages, notebooks, raw data or reporting datamart are required. See the [standalone instructions](web_dashboard/README.md).

### Option C — Reproduce the complete analytical pipeline

1. Install Python 3.12.5 and dependencies using `python -m pip install -r requirements.txt`.
2. Obtain the original iPinYou Season 2 dataset from the original provider.
3. Place the source files in `archive/ipinyou.contest.dataset/training2nd/`.
4. Open [00_Run_Pipeline.ipynb](notebooks/00_Run_Pipeline.ipynb) in Jupyter.
5. Set `execution_mode = 'full'` and `RUN_WEB_VALIDATION = True` in Notebook 00 for the complete workflow.
6. Restart the kernel and run all cells.
7. After successful execution, launch either dashboard using the commands in this section. Notebook 00 does not keep application servers running.

Notebook 07 supports independent execution with an existing reporting datamart. Set `REBUILD_DATA` and `RUN_VALIDATION` to control export regeneration and independent validation. Install Playwright and Chromium before running browser validation (`python -m pip install playwright` and `python -m playwright install chromium`). See the [Notebook 07 documentation](docs/07_Web_Dashboard_Development_README.md) and [pipeline documentation](docs/00_Run_Pipeline_README.md).

#### Alternative: Streamlit dashboard

With the reporting datamart and manifest available, generate the Streamlit application using Notebook 06 if needed, then run from the project root:

```bash
cd dashboard
python -m streamlit run app.py
```

Open the local URL displayed in the terminal. Keep the terminal running and press Ctrl+C to stop the application. The full pipeline does not need to be rerun for each launch. The consolidated pipeline passed the final local end-to-end run; clean-environment installation remains unverified.

## 10. Repository Structure and Documentation

```text
programmatic-advertising-analytics/
├── dashboard/
├── docs/
├── images/
│   └── web_dashboard/
├── notebooks/
├── web_dashboard/
├── .gitignore
├── requirements.txt
└── README.md
```

| Directory | Purpose |
|---|---|
| `dashboard/` | Streamlit application and shared components |
| `docs/` | Detailed technical documentation |
| `images/` | Streamlit screenshots and branding logo |
| `images/web_dashboard/` | HTML dashboard screenshots |
| `notebooks/` | Eight reproducible notebooks, including orchestration and validation |
| `web_dashboard/` | Standalone browser application and purpose-specific compressed analytical exports |

Raw source data, intermediate datasets, the reporting datamart, temporary files, local credentials and previous project versions are excluded from the public repository.

The reporting datamart is generated locally and is not distributed. The standalone web dashboard uses separate derived analytical aggregates without direct user identifiers in the reviewed export schemas. Browser-delivered data is retrievable by visitors.

### Stage documentation

- [00 Run Pipeline](docs/00_Run_Pipeline_README.md)
- [01 Data Preprocessing and Load](docs/01_Data_Preprocessing_and_Load_README.md)
- [02 Data Quality and Standardization](docs/02_Data_Quality_and_Standardization_README.md)
- [03 Data Modeling](docs/03_Data_Modeling_README.md)
- [04 Business Performance Analysis](docs/04_Business_Performance_Analysis_README.md)
- [05 Reporting Datamart](docs/05_Reporting_Datamart_README.md)
- [06 Dashboard Development](docs/06_Dashboard_Development_README.md)
- [07 Web Dashboard Development](docs/07_Web_Dashboard_Development_README.md)
- [Development Standards](docs/DEVELOPMENT_STANDARDS.md)
- [Web Dashboard Development and Validation Standards](docs/WEB_DASHBOARD_DEVELOPMENT_STANDARDS.md)

## 11. Data Source and Attribution

This independent, non-commercial analytics portfolio project uses the publicly released **iPinYou Global RTB Bidding Algorithm Competition Dataset (2013)**.

The analysis focuses on the Season 2 training dataset, covering June 6–12, 2013, and includes historical bidding, impression, click and conversion events from real programmatic advertising campaigns.

The project extends the original research dataset through large-scale data engineering, dimensional modeling, business performance analysis, interactive visualization and historical optimization scenario evaluation.

All rights to the original dataset remain with the respective rights holders. The original event-level datasets, intermediate analytical datasets and full reporting datamart are excluded from the public repository. The dashboard presents derived analytical aggregates, visualizations and historical optimization scenarios. The source website specifies non-commercial use; its brief terms do not expressly address redistribution of derived aggregates.

The repository provides the analytical implementation, documentation and reproducible workflow required to generate these datasets from the original source data.

The project is intended for educational and professional portfolio purposes and is not affiliated with or endorsed by iPinYou.

**Dataset sources and documentation:**

- [Official iPinYou Dataset Website](https://contest.ipinyou.com/)
- [Alternative Dataset Download — Kaggle](https://www.kaggle.com/datasets/lastsummer/ipinyou)
- [Original Dataset Documentation](https://contest.ipinyou.com/ipinyou-dataset.pdf)

## 12. Analytical Limitations

- The observation period covers seven historical days; results are not representative of current market conditions.
- Known user identifiers represent cookies, not individual people.
- Monetary estimates depend on the source price denomination assumption and historical exchange rate.
- Sparse conversions limit acquisition-level conclusions.
- Revenue, profit, campaign budgets and original commercial objectives are unavailable.
- Historical scenario evaluation does not simulate future auctions, budget reallocation or replacement inventory.

The findings support further investigation and controlled testing rather than guaranteed future savings.

## 13. Development and AI Collaboration

This project was developed in collaboration with ChatGPT, combining human-led analytical design, business expertise, and decision-making with AI-assisted code development, optimization, testing, and documentation.

The project demonstrates how human expertise and generative AI can work together to develop a comprehensive, reproducible analytical solution.

## Research References

1. Liao, H., Peng, L., Liu, Z., & Shen, X. (2014). *iPinYou Global RTB Bidding Algorithm Competition Dataset.*

   [Original publication — DOI: 10.1145/2648584.2648590](https://doi.org/10.1145/2648584.2648590)

2. Zhang, W., Yuan, S., Wang, J., & Shen, X. (2014). *Real-Time Bidding Benchmarking with iPinYou Dataset.*

   [Research paper — arXiv:1407.7073](https://arxiv.org/abs/1407.7073)

Special acknowledgment is extended to the original dataset creators and researchers for making real-world programmatic advertising data available to the research community.
