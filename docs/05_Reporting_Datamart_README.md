# Programmatic Advertising Analytics & Optimization

**Final full-pipeline run (December 20, 2026):** 5.26 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

## Notebook 05 — Reporting Datamart

### 1. Objective

Construct, validate and export a compact reporting datamart for the separate seven-page Streamlit and web dashboards. The reporting layer preserves analytical flexibility while avoiding runtime access to the full event-level analytical model.

The design supports joint dimensional filtering, weighted price analysis, audience membership, exact reach and historical optimization scenarios. Notebook 04 supplies established business methodologies; it is not a runtime dependency.

### 2. Pipeline and architecture

```mermaid
flowchart TD
    A[03 — Validated Analytical Model: 15 tables] --> B[DuckDB reporting construction]
    C[04 — Business Performance Analysis] -. Methodology .-> B
    B --> D[Shared performance aggregates]
    B --> E[Audience references]
    B --> F[Reach and exposure summaries]
    B --> G[Optimization scenarios]
    D --> H[Integrated validation]
    E --> H
    F --> H
    G --> H
    H --> I[9 Parquet tables and validation manifest]
    I --> J[06 — Streamlit Dashboard]
    I --> K[07 — Web Dashboard and Independent Validation]
```

The source is the validated `analytical_model/` directory and its validation manifest. The observation period is June 6–12, 2013. Reporting outputs are independently consumable by Notebooks 06 and 07 without a shared kernel.

### 3. Reporting data model

| Table | Records | Attributes | Grain and purpose |
|---|---:|---:|---|
| `agg_bidding_hourly` | 18,747,559 | 19 | Hourly joint dimensions and bid/floor prices; bid and matched-bid counts |
| `agg_impression_hourly` | 11,618,255 | 28 | Hourly joint dimensions, prices and audience attributes; delivery and outcomes |
| `reporting_audience_tag` | 42 | 4 | Interest dictionary |
| `reporting_audience_profile_tag` | 5,263,794 | 2 | Profile-interest membership bridge |
| `report_reach` | 6 | 5 | Exact overall and advertiser reach |
| `report_frequency` | 113 | 14 | Population and total exposure frequency |
| `report_exposure` | 88 | 11 | Population and chronological exposure number |
| `report_bid_scenario` | 42 | 7 | Population and bid reduction parameter |
| `report_inventory_scenario` | 31 | 11 | Advertiser and exclusive inventory membership code |
| **Total** | **35,629,930** | **101** | **9 tables** |

The two shared aggregates reduce 65,479,764 source records to 30,365,814 reporting records (53.63% reduction). Bidding and impression facts are aggregated independently to prevent fact-to-fact multiplication. Observed joint dimension combinations are retained rather than generating a Cartesian product.

Price values remain part of the grouping grain, allowing weighted distributions and monetary calculations without separate price tables. Missing prices remain distinct from valid zeros. Ratios are calculated from summed numerators and denominators; undefined ratios are reported as N/A. Monetary conversion follows the validated source conventions.

### 4. Dashboard coverage and measurement boundaries

| Dashboard page | Reporting foundation |
|---|---|
| Executive Overview | Shared aggregates and reach |
| Bidding Efficiency | Bidding aggregate |
| Media Cost Efficiency | Impression aggregate |
| Inventory & Commercial | Shared aggregates |
| Targeting Performance | Impression aggregate and audience references |
| Reach & Frequency | Reach, frequency and chronological exposure |
| Optimization Simulator | Bid, exposure and inventory scenarios |

Shared dimensions include date, hour, advertiser, exchange, creative, domain, region, city, slot attributes, device, browser and client type. Landing page and audience classifications apply only to impression measures. Domain labels are anonymized; actual website identities are unavailable.

Exact reach and scenario summaries support the full observation period and All-or-one advertiser selection. Overall distinct reach is calculated independently, not by summing advertiser counts. Audience filters use deduplicated membership selection; audience-specific bidding win rates are not supported.

### 5. Technical implementation

- Python, DuckDB SQL, Pandas, NumPy, PyArrow and Plotly in Jupyter.
- In-memory DuckDB connection with a 4 GB memory limit, up to four threads and a temporary spill directory.
- Reusable SQL helpers, project-relative directory discovery and staged validation gates.
- Compact numerical grouping keys before descriptive labels are attached.
- Integrated price and audience attributes; redundant intersection measures omitted only after source relationships were validated.
- Parquet export and manifest publication only after required validation passes.

#### Audience and reach results

Known interests cover 85.79% of impressions. The dictionary contains 41 observed interest segments across two audience categories. The representative News/Entertainment OR filter returns 148,693 impressions; 76,527 overlapping impressions would otherwise be counted twice, overstating the union by 51.46%.

| Reach measure | Count |
|---|---:|
| Total impressions | 12,190,434 |
| Identified impressions | 12,151,133 |
| Distinct known User IDs | 10,071,915 |
| Chronologically eligible impressions | 12,151,046 |
| Eligible distinct User IDs | 10,071,836 |
| Unidentified impressions excluded from reach | 39,301 |
| Reconstructed identified impressions excluded from chronological exposure | 87 |

Chronological exposure is ordered within advertiser–User ID pairs. The first eligible impression is retained in every frequency-cap scenario, preserving eligible reach.

### 6. Historical optimization reporting

| Approach | Parameters | Populations | Scenarios |
|---|---|---:|---:|
| Bid price reduction | 10%, 20%, 30%, 40%, 50% | 6 | 30 |
| Frequency cap | 1–10, 15, 20 | 6 | 72 |
| Inventory exclusion | Seven nonempty category combinations | 6 | 42 |
| **Total** | | | **144** |

Counts exclude observed baselines and the 0% bid compatibility scenario. Frequency cap reporting reuses `report_exposure`. Inventory membership uses eight mutually exclusive binary combinations, including the unflagged population, to prevent double counting.

| Inventory candidate category | Candidates | Historical media cost (USD) | Cost share |
|---|---:|---:|---:|
| Domain | 3 | 203.16 | 13.06% |
| Placement | 6 | 485.96 | 31.25% |
| Creative | 4 | 235.67 | 15.16% |
| Deduplicated union | | 687.77 | 44.23% |

Scenario screening requires at least USD 0.01 in qualifying savings, at least 90% total and cost-eligible outcome retention, and cost-eligible outcome retention greater than cost retention. Bid screening uses additional savings relative to the 0% compatibility scenario.

| Selected overall scenario | Historical cost reduction | Outcome retention |
|---|---:|---|
| 10% bid reduction | 11.35% (USD 176.54) | 91.56% clicks |
| Cap 1 | 8.11% (USD 125.59) | 94.22% clicks; 94.36% converted impressions |
| Domain exclusion | 13.06% (USD 203.16) | 94.68% clicks |
| Domain + creative exclusion | 25.20% (USD 391.81) | 97.03% converted impressions |

The bid row uses Notebook 05's original observed eligible baseline; the dashboard's incremental bid savings use the price-compatible 0% baseline instead. No overall bid reduction scenario qualifies for acquisition under the notebook's screening criteria. Excluding all three inventory categories fails outcome retention requirements.

### 7. Storage and query performance

The shared aggregates are sorted by date, hour and shared reporting dimensions and exported using ZSTD level 3. The seven smaller tables use SNAPPY. The final recorded storage reduction is 96.29% relative to the analytical model; the notebook documents an approximately 121.5 MiB complete datamart.

Separate compression experiment (not the current export inventory):

| Shared table | SNAPPY (MiB) | Sorted ZSTD 3 (MiB) | Reduction |
|---|---:|---:|---:|
| Bidding | 156.65 | 51.09 | 67.38% |
| Impressions | 140.56 | 63.34 | 54.93% |
| Combined | 297.21 | 114.43 | 61.50% |

All 17 experimental checks passed. Date-and-advertiser queries improved by 3.83x and 2.31x for bidding and impressions respectively; seven other queries were slower by approximately 10–64 ms. Optimized benchmark queries completed within 0.53 seconds locally. These are warm-cache SQL benchmarks, not cloud or end-to-end application timings. Export validation checks the 100 MiB per-file target dynamically.

### 8. Validation and execution results

| Validation stage | Checks passed |
|---|---:|
| Environment and source registration (Sections 5–6) | 18/18 |
| Shared aggregates (Section 7) | 18/18 |
| Audience references and filters (Section 8) | 10/10 |
| Reach, frequency and exposure (Section 9) | 32/32 |
| Optimization scenarios (Section 10) | 24/24 |
| Integrated readiness, filters and coverage (Section 11) | 20/20 |
| Export, persisted validation and manifest (Section 12) | 18/18 |

The executed notebook records 140 passing checks across 21 validation stages. The stage totals above are reconciled against the recorded outputs. Validation includes source reconciliation, unique grain, joint filters, price distributions, audience overlap, population coverage, scenario eligibility, schema, record counts, file sizes and order-independent row hash sum/XOR signatures.

| Execution measure | Result |
|---|---:|
| Executed code cells | 22 |
| Earlier notebook elapsed time | 311.13 seconds (5.19 minutes) |
| Export | 131.58 seconds |
| Persisted validation | 47.99 seconds |
| Resource cleanup | Completed |

Elapsed time includes pauses between notebook cells. The notebook records successful completion and connection cleanup. Reporting coverage establishes data availability, not comprehensive dashboard browser validation.

### 9. Reproduce and consume the datamart

Install the notebook dependencies in the project environment from the project root:

```bash
python -m pip install -r requirements.txt
```

Ensure Notebook 03 has produced the validated analytical model and its manifest. Open `05_Reporting_Datamart.ipynb` from the project directory or a descendant, restart the kernel and run all cells in order. The notebook locates the project root by searching for `analytical_model/`.

```text
reporting_datamart/
├── agg_bidding_hourly.parquet
├── agg_impression_hourly.parquet
├── reporting_audience_tag.parquet
├── reporting_audience_profile_tag.parquet
├── report_reach.parquet
├── report_frequency.parquet
├── report_exposure.parquet
├── report_bid_scenario.parquet
├── report_inventory_scenario.parquet
└── reporting_validation_manifest.json
```

The previous reporting validation manifest is invalidated before a new export to prevent an outdated manifest from representing a partially regenerated reporting datamart as valid.

The manifest records the contract version, table schemas, counts, file sizes, timestamps, compression and sorting configuration, monetary conventions, validation status and dashboard dependencies. Run Notebooks 06 and 07 independently using these persisted outputs in separate kernels. Notebook 07 generates purpose-specific compressed browser exports and supports independent validation.

### 10. Interpretation and limitations

Historical scenarios are sensitivity estimates, not causal effects or guaranteed future savings. Replacement inventory, budget reallocation, auction responses and changes in user behavior are not simulated. Scenario populations differ and may overlap; savings across approaches are not additive. Candidates warrant controlled testing rather than automatic exclusion.

The reporting architecture preserves required analytical measures while substantially reducing storage and supporting independent application initialization. Public hosting performance and interactive application behavior require separate validation.
