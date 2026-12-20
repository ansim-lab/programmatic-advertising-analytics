# Programmatic Advertising Analytics & Optimization

**Final full-pipeline run (December 20, 2026):** 0.44 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

## Notebook 06 — Dashboard Development

### 1. Business objective

Develop an interactive seven-page Streamlit application to help demand-side platform (DSP) stakeholders evaluate bidding efficiency, media investment, inventory quality, targeting performance and audience exposure. The application supports historical optimization scenarios that quantify potential cost reductions and the associated trade-offs in delivery, clicks and converted impressions.

The analysis uses the historical iPinYou real-time bidding dataset for June 6–12, 2013. Results are descriptive and scenario-based, not predictions of future campaign performance.

### 2. Project workflow and input data

```mermaid
flowchart LR
    A[01 Preprocessing and Load] --> B[02 Quality and Standardization]
    B --> C[03 Data Modeling]
    C --> D[04 Business Performance Analysis]
    C --> E[05 Reporting Datamart]
    D -. Methods and findings .-> E
    D -. Business insights .-> F[06 Dashboard Development]
    E --> F
    F --> G[Streamlit Application]
```

Notebook 06 consumes the persisted reporting datamart produced by Notebook 05. It does not require raw auction logs, the analytical model or an active upstream notebook kernel at application runtime.

| Reporting input | Purpose |
|---|---|
| `agg_bidding_hourly.parquet` | Auction participation, wins and bid pricing |
| `agg_impression_hourly.parquet` | Delivery, engagement, conversion and cost |
| `reporting_audience_tag.parquet` | Audience definitions |
| `reporting_audience_profile_tag.parquet` | Audience membership filtering |
| `report_reach.parquet` | Distinct User ID reach |
| `report_frequency.parquet` | Exposure frequency distributions |
| `report_exposure.parquet` | Chronological exposure and stopping thresholds |
| `report_bid_scenario.parquet` | Bid price reduction scenarios |
| `report_inventory_scenario.parquet` | Inventory exclusion scenarios and overlap |
| `reporting_validation_manifest.json` | Reporting schemas, sizes, monetary conventions and validation |

The finalized export contains nine Parquet tables totaling **121.51 MiB**, as documented in the notebook. The two shared aggregates use sorted ZSTD level 3 compression (51.10 and 63.35 MiB); the smaller tables retain SNAPPY compression. DuckDB reads both codecs directly.

### 3. Technical implementation

**Technologies:** Python, Jupyter, DuckDB, Parquet, Pandas, NumPy, Streamlit and Plotly.

```mermaid
flowchart TD
    A[Parquet reporting tables and manifest] --> B[DuckDB data access]
    B --> C[Parameterized analytical queries]
    C --> D[Streamlit cached results]
    D --> E[Seven dashboard pages]
    F[Shared metrics, filters, labels and styling] --> E
    E --> G[Interactive browser application]
```

The notebook generates the application and reusable modules under `dashboard/`.

| Module | Responsibility |
|---|---|
| `app.py` | Application entry point, navigation and branding |
| `data_access.py` | Manifest validation, DuckDB connections, reporting views and fingerprints |
| `metrics.py` | KPI calculations and numerical formatting |
| `filters.py` | Population-aware filter definitions and parameterized SQL clauses |
| `sidebar.py` | Interactive filter controls and cached options |
| `labels.py` | Display labels without modifying source identifiers |
| `styling.py` | Shared page headers, KPI cards and Plotly chart formatting |
| `.streamlit/config.toml` | Streamlit theme and server settings |
| `pages/` | Seven analytical page modules |

Key design decisions:

- Query persisted Parquet directly through DuckDB rather than loading raw event logs into memory.
- Cache reporting queries and filter options where implemented; use reporting fingerprints to support cache invalidation.
- Recalculate aggregate ratios from summed numerators and denominators rather than averaging subgroup ratios.
- Apply shared filters to the appropriate bidding and impression populations; impression-only filters do not alter bidding metrics.
- Use independently calculated reach populations rather than summing non-additive distinct counts.
- Preserve source monetary precision; display total media cost KPI cards in whole USD.
- Use reusable styling defaults and chart-specific options. Some page-specific Plotly overrides remain.

DuckDB defaults to a 512MB memory limit and two threads (subject to available CPU count). Override these with `DASHBOARD_DUCKDB_MEMORY_LIMIT` and `DASHBOARD_DUCKDB_THREADS` if required.

### 4. Dashboard pages

| Page | Analytical focus |
|---|---|
| Executive Overview | Overall delivery, auction, cost and outcome KPIs; performance trends and advertiser comparisons |
| Bidding Efficiency | Win rates, hourly auction activity, exchange performance and bid price distribution |
| Media Cost Efficiency | Media investment, CPM, CPC, CPA and cost-versus-outcome efficiency |
| Inventory & Commercial | Exchange, advertiser, domain, placement and creative performance |
| Targeting Performance | Geographic, technology and audience-related performance differences |
| Reach & Frequency | User ID reach, exposure concentration, frequency distributions and single-versus-repeat exposure efficiency |
| Optimization Simulator | Interactive bid reduction, ad exposure and inventory exclusion scenarios |

The first five pages use applicable shared filters. Reach & Frequency and Optimization Simulator use specialized full-period advertiser selections; the simulator also supports outcome selection.

### 5. Historical business results

The following reference findings come from the validated business analysis summarized in Notebook 06, not from a new independent analysis of the source logs. Values refer to the full observation period unless otherwise specified.

| KPI | Reference value |
|---|---:|
| Submitted bids | 53,289,330 |
| Impressions | 12,190,434 |
| Win rate | 22.88% |
| Media cost (USD) | 1,555.01 |
| Clicks | 9,978 |
| Converted impressions | 404 |

| Analytical area | Finding and implication |
|---|---|
| Bidding | Tencent represents 63.85% of bids with a 12.91% win rate, versus 62.80% for Tanx. Investigate exchange-specific allocation and pricing. |
| Media cost | Tanx accounts for 38.47% of cost and 56.27% of cost-eligible converted impressions. Evaluate acquisition efficiency alongside CPM. |
| Inventory | Three domains, six placements and four advertiser-creative candidates warrant review. Software generates 93.09% of cost-eligible converted impressions using 16.70% of cost. |
| Targeting | Tablets account for 1.44% of cost and 11.76% of cost-eligible converted impressions. Investigate device performance while accounting for sample size. |
| Reach and frequency | 86.10% of identified users receive one impression; repeat-exposure CPC and CPA exceed single-exposure values by 46.04% and 52.57%. Test advertiser-specific frequency management. |

### 6. Optimization Simulator

#### 6.1 Bid price optimization

The simulator reduces submitted bids and retains historical impressions whose paying prices remain compatible with the reduced bids. Retained impressions keep their observed paying prices. The price-compatible 0% scenario is the dashboard baseline, so zero bid reduction produces zero incremental savings and 100% retention for defined outcomes. The original observed eligible baseline includes a separate price-compatibility adjustment; it is not attributed to bid reduction.

#### 6.2 Ad exposure optimization

Evaluate stopping after the first N impressions per advertiser-user over the seven-day period. The explorer compares cost savings and outcome retention; the qualifying threshold matrix screens scenarios using selected minimum savings and retention requirements, cost-eligible outcome retention and efficiency advantage.

#### 6.3 Inventory optimization

The analysis identifies high-spend inventory with weak engagement efficiency for further review.

| Category | Screening population | Benchmark | Candidates |
|---|---|---|---:|
| Domain | Top 10 known domains by media cost | Overall performance | 3 |
| Placement | Top 10 placements by media cost | Overall performance | 6 |
| Creative | Top 3 creatives by media cost per advertiser | Respective advertiser performance | 4 |

Candidates have positive spend and either below-benchmark CTR together with above-benchmark CPC, or zero cost-eligible clicks. Screening includes ties at the cutoff. CTR is clicks divided by impressions; CPC uses media cost and cost-eligible clicks. Candidates are review opportunities, not automatic exclusion recommendations.

Combined exclusions remove impressions matching any selected category, counting each impression once. The overlap diagram and non-overlapping cost bars explain why individual category savings cannot simply be added.

#### 6.4 Reference optimization opportunities

| Scenario | Potential cost reduction | Historical outcome retention |
|---|---:|---|
| Domain exclusion | 13.06% (USD 203.16) | 94.68% of clicks |
| Domain and creative exclusion | 25.20% (USD 391.81) | 97.03% of converted impressions |
| One impression per advertiser-user | 8.11% (USD 125.59) | 94.22% of clicks; 94.36% of converted impressions |
| 10% bid reduction | Approximately 6.78% (USD 100.24) | Dashboard uses the price-compatible baseline |

The bid percentage uses incremental savings of USD 100.24 relative to the price-compatible baseline cost of USD 1,478.72. Other approaches use their respective historical populations. Savings across approaches are not additive.

### 7. Notebook execution and validation

The earlier executed Version 77 notebook records sequential execution counts 1–22, no error outputs, and 17 counted validation stages passing all 186 recorded checks. The reporting manifest also records PASS separately.

| Validation stage | Passed / total |
|---|---:|
| Application structure | 5/5 |
| Data access | 6/6 |
| Application initialization | 2/2 |
| Theme configuration | 4/4 |
| Shared KPI calculations | 8/8 |
| Shared filter logic | 6/6 |
| Interactive sidebar | 8/8 |
| Display labels | 3/3 |
| Sidebar integration | 8/8 |
| Navigation | 10/10 |
| Shared visual styling | 8/8 |
| Plotly formatting | 12/12 |
| Integrated infrastructure | 18/18 |
| Executive KPI cards | 15/15 |
| Performance trends | 50/50 |
| Advertiser comparison and reach | 11/11 |
| Bidding efficiency | 12/12 |
| **Total recorded checks** | **186/186** |

**Earlier notebook elapsed time: 20.01 seconds (0.33 minutes).** This measures environment initialization, application generation, validation and cleanup, including pauses between cells. It excludes subsequent Streamlit server execution.

Historical initial uncached Executive Overview query timings on the earlier SNAPPY export were 1.524 seconds for bidding aggregation and 0.169 seconds for impression aggregation (1.693 seconds combined). These are historical reference measurements, not current mixed-codec or browser latency benchmarks.

The executed notebook contains Streamlit cache warnings when modules are used outside a running Streamlit server. No execution error outputs are recorded. Dedicated numerical validation is strongest for Executive Overview and Bidding Efficiency; the recorded checks do not establish exhaustive seven-page browser or scenario validation.

### 8. Run the application locally

Python 3.12.5 was used for project development and testing. Install the required dependencies from the project root:

```bash
python -m pip install -r requirements.txt
```

**Option A — Launch an existing application**

If the generated `dashboard/` application and validated `reporting_datamart/` are already available, no notebook execution is required.

**Option B — Generate the application**

1. Complete Notebook 05 to generate the reporting tables and manifest, if not already available.
2. Open Notebook 06 from the project directory or a subdirectory.
3. Restart the kernel and run all cells to generate and validate the application.

For either option, from a terminal in the project root, launch the dashboard:

```bash
cd dashboard
python -m streamlit run app.py
```

Open <http://localhost:8501> or the local URL printed by Streamlit. Keep the terminal running; press `Ctrl+C` to stop the server. The notebook kernel is not needed after generation. Keep `dashboard/` and `reporting_datamart/` under the same project root. The optional branding image is read from `images/Ansim Analytics Orbit Logo.png`.

### 9. Interpretation, limitations and release status

- Historical scenarios are sensitivity analyses, not causal estimates or guaranteed savings. Controlled testing is required before implementing exclusions or bid and exposure changes.
- User identifiers are reach proxies; sparse conversion populations require caution.
- Validate pricing conventions, advertiser objectives and outcome tracking before operational use.
- The local seven-page application is implemented and the supplied notebook execution completed successfully. Public deployment is not established by these outputs.
- Further browser regression testing, page-level reconciliation, query benchmarking and styling refinements are optional future enhancements for the Streamlit implementation. The static web dashboard is the separate portfolio delivery implementation described in Notebook 07.

The README documents the supplied executed notebook; it does not claim an independent rerun or public deployment.
