# 04 — Business Performance Analysis

**Final full-pipeline run (December 20, 2026):** 1.30 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

Part of **Programmatic Advertising Analytics & Optimization**.

## Objective

Identify opportunities for a Demand-Side Platform (DSP) to improve bidding and media cost efficiency while maintaining delivery, engagement and acquisition performance. Translate historical advertising data into measurable optimization hypotheses, prioritized business recommendations and a foundation for downstream reporting.

## Inputs and execution

Run `04_Business_Performance_Analysis.ipynb` after Notebook 03 — Data Modeling, from the project directory or a descendant directory. The notebook reads the validated Parquet model and `model_validation_manifest.json` from `analytical_model/`.

The public iPinYou RTB research dataset covers June 6–12, 2013 (seven days). The model contains two facts, twelve dimensions and one audience profile–tag bridge.

| Input | Records | Attributes |
|---|---:|---:|
| `fact_bidding` | 53,289,330 | 22 |
| `fact_impression` | 12,190,434 | 37 |
| Dimensions and bridge | 6,371,620 | 72 |
| **Total model** | **71,851,384** | **131** |

Combined model rows include reference and bridge records, not distinct advertising opportunities. The persisted model occupies approximately 3.20 GiB.

Python, DuckDB SQL, Pandas, NumPy, PyArrow and Plotly are used for analytical processing, validation and interactive visualization. DuckDB uses an in-memory connection, a configured 4 GB memory limit, up to four threads and temporary disk storage. Parquet-backed views avoid loading entire fact tables into Pandas.

## Analytical framework

```mermaid
flowchart TD
    M[Validated analytical model and manifest] --> K[Executive KPI baseline]
    K --> B[Bidding and media cost efficiency]
    K --> I[Inventory and commercial performance]
    K --> T[Targeting performance]
    K --> F[Reach and frequency]
    B --> S[Historical optimization scenarios]
    I --> S
    T --> S
    F --> S
    S --> R[Business insights and strategic recommendations]
    R -. Methodology .-> D[05 Reporting datamart]
    M --> D
    D --> G[06 Streamlit dashboard]
    D --> H[07 Web dashboard and independent validation]
```

## Implementation workflow

| Section | Analytical focus | Visualizations |
|---|---|---:|
| 2–3 | Environment configuration, model registration and validation | — |
| 4 | Executive performance overview and shared KPI baseline | — |
| 5 | Bid and floor prices, exchange and advertiser bidding, domain and placement efficiency | 4 |
| 6 | Media price distributions, exchange cost efficiency and bid-paying price gaps | 3 |
| 7 | Domain, placement and creative performance | 4 |
| 8 | Advertiser, creative portfolio and landing page performance | 3 |
| 9 | Temporal, geographical, technology and audience targeting | 4 |
| 10 | Overall and advertiser-level reach and frequency | 7 |
| 11 | Bid reduction, frequency caps and inventory exclusion scenarios | 9 |
| 12 | Consolidated findings, strategic recommendations and implementation roadmap | — |
| 13–14 | Resource cleanup and final execution summary | — |
| **Total** | | **34** |

## Technical implementation

- Validate the upstream model contract, table inventory, schemas, row counts and persisted file metadata before analysis. Reuse Notebook 03's centralized validity assessment rather than repeating full attribute scans. File metadata checks are not cryptographic content verification.
- Aggregate bidding and impression facts independently using their respective stage-specific classifications. Reconcile additive counts and costs before calculating ratios.
- Use SQL grouping sets to reuse fact scans for multiple analytical levels, including inventory and pricing profiles. Reuse aggregated results for downstream metrics and visualizations.
- Aggregate audience performance at profile grain before expanding overlapping tag memberships; deduplicate affected profiles for combined populations.
- Calculate reach from distinct known user identifiers. Use chronological advertiser-user exposure ranking and aggregate exposure-level results before evaluating frequency cap scenarios.
- Encode domain, placement and creative candidate membership into mutually exclusive binary combinations to calculate union exclusions without double-counting impressions or costs.
- Generate interactive Plotly figures from aggregated tables, including scenario explorers, retention comparisons, efficiency heatmaps and advertiser-specific views.
- Apply section-level reconciliation and validation checks, fail on unsuccessful required checks, close the DuckDB connection and remove temporary resources after analysis.

## Executive KPI baseline

| Metric | Recorded value |
|---|---:|
| Bidding opportunities | 53,289,330 |
| Won bids / consolidated impressions | 12,190,434 |
| Win rate | 22.88% |
| Recorded clicks | 9,978 |
| Clicked impressions | 8,838 |
| Converted impressions | 404 |
| CTR | 0.08185% |
| Click-associated CVR | 4.57% |
| Cost-eligible impressions | 12,190,346 |
| Cost-eligible clicks | 9,874 |
| Cost-eligible converted impressions | 391 |
| Estimated media cost | 1,555.01 USD |
| CPM | 0.1276 USD |
| CPC | 0.1575 USD |
| CPA | 3.9770 USD |
| Identified impression-level user IDs (distinct) | 10,071,915 |

Media cost and monetary KPIs depend on the documented source-price interpretation and currency conversion assumptions in Notebook 03. Monetary metrics use cost-eligible populations; delivery and engagement metrics retain their own denominators.

## Key business findings

| Analytical area | Finding | Recommended action |
|---|---|---|
| Bidding | Tencent accounts for 63.85% of bids but achieves a 12.91% win rate, compared with 62.80% for Tanx. | Investigate exchange-specific bidding allocation and pricing. |
| Media cost | Tanx generates 56.27% of cost-eligible converted impressions using 38.47% of media cost. | Evaluate acquisition efficiency alongside CPM and win rate. |
| Pricing | Average paying price is 70.86% below average bid price in the price-eligible population. | Validate auction mechanics and pricing conventions before bid adjustments. |
| Inventory | Three domain candidates account for 13.06% of media cost and only 2.56% of cost-eligible converted impressions. | Prioritize selective domain exclusion testing. |
| Placement | Six placement candidates account for 31.25% of media cost and 14.58% of cost-eligible converted impressions. | Review individual placements rather than broad exclusions. |
| Commercial | Software generates 93.09% of cost-eligible converted impressions using 16.70% of media cost. | Establish advertiser-specific engagement and acquisition benchmarks. |
| Frequency | Repeat exposure generally exhibits weaker impression-level engagement efficiency; advertiser-level cap results differ. | Test frequency caps by advertiser and objective rather than imposing a uniform policy. |

Targeting analysis additionally evaluates time, geography, device, browser, client type and audience interests. Landing page screening identifies no qualifying review candidates under the implemented criteria; limited eligible populations prevent a conclusion that all landing pages are efficient.

## Historical optimization scenarios

| Approach | Non-baseline scenarios | Method |
|---|---:|---|
| Bid price reduction | 5 | Evaluate 10%, 20%, 30%, 40% and 50% reductions against historical paying prices, with a separate 0% compatibility scenario. |
| Frequency caps | 12 | Retain the first N chronological impressions per advertiser-user over the seven-day observation period; N = 1–10, 15 or 20. |
| Inventory exclusion | 7 | Evaluate all nonempty combinations of domain, placement and advertiser-creative candidate sets. |
| **Total** | **24** | Baseline and 0% compatibility cases excluded from this count. |

Scenario screening requires at least 0.01 USD of qualifying media cost reduction, at least 90% retention of the relevant outcome population and cost-eligible outcome retention exceeding cost retention. Frequency and inventory scenarios evaluate both total and cost-eligible outcome retention; bid scenarios use their price-eligible population and additional savings relative to the 0% compatibility case. Engagement and acquisition opportunities are selected separately.

### Selected overall opportunities

| Scenario | Media cost reduction | Click retention | Converted impression retention |
|---|---:|---:|---:|
| Domain exclusion — engagement | 203.16 USD (13.06%) | 94.68% | 97.52% |
| Domain + creative exclusion — acquisition | 391.81 USD (25.20%) | 82.81% | 97.03% |
| Seven-day advertiser-level Cap 1 | 125.59 USD (8.11%) | 94.22% | 94.36% |
| 10% bid reduction — engagement | 176.54 USD (11.35%) | 91.56% | 79.28% |

Retention percentages refer to each approach's eligible baseline population (inventory rows report total observed outcome retention). Domain + creative exclusion retains 96.93% of cost-eligible converted impressions. The 10% bid reduction includes 100.24 USD of additional cost reduction beyond the 0% compatibility case (6.45% of observed eligible baseline cost); no overall bid reduction qualifies for acquisition screening.

Cap 1 preserves 100% of scenario-eligible distinct-user reach by construction. Advertiser-level screening selects Cap 1 for engagement across all five advertisers, but Cap 2 for Tire acquisition. Software and Chinese vertical e-commerce qualify for Cap 1 acquisition, with the latter supported by only one observed conversion. Acquisition screening is not applicable to advertisers without observed conversions.

The combined inventory candidate union represents 687.77 USD (44.23%) of media cost, compared with 924.78 USD when individual candidate costs are summed. Approximately 237.02 USD of overlap is removed from the naive sum (minor differences reflect rounding). This broad exclusion does not satisfy the overall outcome-retention screening criteria.

**Business priority:** validate pricing conventions and advertiser objectives, test selective inventory exclusions and advertiser-specific frequency caps, then refine bidding, exchange allocation and targeting through controlled experiments. Monitor cost, delivery, reach, engagement and acquisition guardrails during implementation.

## Measurement rules and limitations

- Win rate uses bidding-stage won bids divided by bidding opportunities. Delivery and engagement use impression-stage classifications.
- CTR uses recorded clicks divided by impressions; click-associated CVR uses converted impressions divided by clicked impressions. CPC and CPA use cost-eligible recorded clicks and converted impressions, respectively.
- Known user identifiers represent cookie-level reach, not unique people. Reach is nonadditive across segments; audience tags and inventory candidate sets may overlap.
- Reconstructed impressions and missing paying prices require metric-specific eligibility. Frequency cap scenarios exclude reconstructed impressions and unidentified users.
- Monetary calculations retain full precision and follow the upstream source-price and currency conventions. These assumptions should be independently verified before commercial use.
- Historical observations cover only seven days; sparse conversion populations and unavailable advertiser objectives, budgets, revenue and profitability restrict interpretation.
- Historical scenario estimates are not causal effects, forecasts, guaranteed savings or optimal bidding policies. Replacement inventory, budget reallocation, competitive responses and future user behavior are not simulated.
- Scenario populations differ and may overlap. Cost reductions across approaches must not be added together. Screening thresholds require stakeholder validation and prospective testing.

## Final execution and validation

| Analytical component | Status |
|---|---|
| Environment Configuration | PASS |
| Analytical Model Registration | PASS |
| Executive KPI Analysis | PASS |
| Bidding Performance Analysis | PASS |
| Media Cost Analysis | PASS |
| Inventory Performance Analysis | PASS |
| Commercial Performance Analysis | PASS |
| Targeting Performance Analysis | PASS |
| Reach and Frequency Analysis | PASS |
| Optimization Scenario Analysis | PASS |
| Resource Cleanup | PASS |
| **Overall notebook validation** | **11/11 PASS** |

| Deliverable | Recorded result |
|---|---:|
| Source analytical model tables | 15 |
| Analyzed bids | 53,289,330 |
| Analyzed impressions | 12,190,434 |
| Analytical visualizations | 34 |
| Optimization approaches | 3 |
| Non-baseline optimization scenarios | 24 |
| Minimum qualifying cost reduction | 0.01 USD |
| **Earlier notebook elapsed time** | **67.58 seconds (1.13 minutes)** |

The elapsed time is from the earlier reported notebook run and includes any pauses between cells. It is environment-dependent, not a general performance benchmark. The 11/11 result counts notebook components rather than individual validation checks.

## Outputs and downstream reporting

Results, analytical tables, visualizations and business recommendations remain in the notebook. The source analytical model and its validation manifest are preserved; no analytical marts, new manifests or reporting metadata files are exported by Notebook 04.

Notebook 05 constructs and validates persistent reporting datasets from the validated analytical model, using the established KPI definitions and business methodologies. Notebooks 06 and 07 independently generate the Streamlit and web dashboards from those reporting datasets. Notebook 07 also includes independent web dashboard validation. Notebook 04 outputs are not a runtime dependency. See [reporting datamart](05_Reporting_Datamart_README.md) and [dashboard development](06_Dashboard_Development_README.md).
