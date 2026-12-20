# 03 — Data Modeling

**Final full-pipeline run (December 20, 2026):** 5.56 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

Part of **Programmatic Advertising Analytics & Optimization**.

## Objective

Transform validated programmatic advertising events and reference structures into a dimensional analytical model supporting bidding efficiency, delivery, engagement, media cost and audience analysis. Establish a persistent data contract for independent downstream analytics and reporting.

## Inputs and execution

Run after Notebook 02 — Data Quality and Standardization. The notebook reads ten Parquet files from `standardized_data/`: four event datasets and six reference structures (71,860,436 combined input rows in the recorded execution).

Python, DuckDB SQL, Pandas and NumPy are used for model construction and validation. DuckDB operates with a configured 4 GB memory limit, up to four threads and temporary disk storage. Run `03_Data_Modeling.ipynb` from the project directory or a descendant directory, with the standardized inputs available.

## Analytical model

| Fact | Grain | Records | Attributes |
|---|---|---:|---:|
| `fact_bidding` | One bidding opportunity per bid ID | 53,289,330 | 22 |
| `fact_impression` | One consolidated delivered opportunity per bid ID | 12,190,434 | 37 |

Nine shared dimensions support advertiser, exchange, creative, domain, placement, geography, technology, date and time analysis. Landing page and audience profile dimensions are specific to the impression fact. Audience tags are accessed indirectly through the audience profile–tag bridge.

```mermaid
flowchart TD
    S[Standardized events and reference structures] --> B[fact_bidding]
    S --> I[fact_impression]
    D[Nine shared dimensions] --> B
    D --> I
    L[Landing page] --> I
    T[Audience tag] --> R[Profile–tag bridge] --> P[Audience profile] --> I
    B --> V[Integrated model validity and readiness]
    I --> V
    V --> E[Parquet export and independent validation]
    E --> M[Validated model and JSON manifest]
```

| Component | Tables | Records | Attributes |
|---|---:|---:|---:|
| Facts | 2 | 65,479,764 | 59 |
| Dimensions | 12 | 591,818 | 70 |
| Bridge | 1 | 5,779,802 | 2 |
| **Total** | **15** | **71,851,384** | **131** |

Combined records include dimension and bridge rows, not distinct advertising opportunities.

## Implementation workflow

| Section | Implementation |
|---|---|
| 2–3 | Environment setup and validated source registration |
| 4 | Business requirements, KPI definitions, fact grains and relationship design |
| 5 | Dimension preparation, audience enrichment and integrated dimension assessment |
| 6 | Monetary conventions, bidding outcome integration, bidding fact construction and assessment |
| 7 | Engagement integration, metric eligibility, impression fact construction and assessment |
| 8 | Model inventory, cross-fact relationships, integrated validity and analytical readiness |
| 9 | Sequential Parquet export, independent persisted-model validation and manifest publication |

## Centralized data validity

Validity is assessed during dimension and fact construction, reusing existing population queries where possible. Section 8.3 consolidates the resulting attribute-level metadata in Pandas without rescanning the underlying data. All 131 modeled attributes are reconciled against final schemas and table populations.

| Assessment | Checks passed |
|---|---:|
| 5.7 Dimensions and bridge | 49/49 |
| 6.1 Source monetary attributes | 11/11 |
| 6.3 Bidding fact | 22/22 |
| 7.3 Impression fact | 28/28 |
| 8.3 Integrated model validity | 19/19 |
| 8.4 Analytical readiness | 15/15 |
| 9.1 Model export | 12/12 |
| 9.2 Independent export validation | 15/15 |
| **Total across these sections** | **171/171** |

The recorded execution detected no unexpected NULLs, NaN values, infinite values, blank strings or negative derived monetary prices under the implemented rules. Source prices are finite, nonnegative and integer-valued, permitting lossless SMALLINT storage. Derived USD CPM values use DOUBLE precision.

### Permitted missing values

| Attribute | Permitted NULLs |
|---|---:|
| dim_audience_profile.standardized_user_tags | 1 |
| dim_audience_tag.audience_subcategory | 42 |
| dim_domain.domain | 1 |
| fact_bidding.user_id | 21,854,947 |
| fact_impression.user_id | 39,301 |
| fact_impression.paying_price | 88 |
| fact_impression.paying_price_usd_cpm | 88 |
| fact_impression.click_timestamp | 12,181,596 |
| fact_impression.conversion_timestamp | 12,190,030 |
| **Total** | **46,266,094** |

These counts represent attribute values, not distinct records. Missing user identifiers limit cookie-level analysis; absent engagement timestamps are structurally inapplicable; missing paying prices restrict monetary eligibility. Explicit unknown dimension members preserve mapped relationships without implying complete source classifications.

## Analytical measurement rules

- Calculate win rate using bidding-stage classifications and won bids divided by all eligible bidding opportunities in the same context.
- Calculate delivery, engagement and cost metrics from impression-stage classifications. Aggregate facts independently before combining results on shared reporting keys.
- Preserve click multiplicity: 9,978 recorded clicks across 8,838 clicked impressions. Distinguish CTR from impression click rate and CPC from cost per clicked impression.
- Measure cookie-level reach using known identifiers; reach is nonadditive across groups. Deduplicate overlapping audience memberships when filtering through the bridge.
- Preserve reconstructed impressions for eligible delivery and engagement metrics. Apply monetary and temporal eligibility independently.

| Metric eligibility population | Records or outcomes |
|---|---:|
| Media cost impressions | 12,190,346 |
| Cost-eligible recorded clicks | 9,874 |
| Cost-eligible clicked impressions | 8,751 |
| Cost-eligible converted impressions | 391 |
| Impression-to-click latency | 8,108 |
| Impression-to-conversion latency | 391 |
| Click-to-conversion latency | 404 |

Zero paying prices are valid; 88 missing paying prices are excluded from cost metrics. Reconstructed impression timestamps and inconsistent event chronology are excluded from the corresponding impression-based latency measurements. The model supports 11 business objectives and 26 KPI definitions.

### Monetary convention and limitations

Original iPinYou publications differ on the denomination of CPM prices. The notebook adopts the fen-per-CPM interpretation as an analytical assumption, preserves original prices, and uses a fixed historical conversion rate of 6.13382 CNY/USD. USD CPM = source price / (100 × 6.13382); individual USD impression cost = paying_price_usd_cpm / 1,000. The denomination and exchange-rate calculation have not been independently reverified for this README. Reported costs are normalized estimates rather than independently verified commercial expenditure.

The historical observation period is June 6–12, 2013. Sparse conversions, cookie coverage and event-stage classification differences limit interpretation; descriptive performance does not establish causal effects or future campaign outcomes.

## Persisted analytical model and data contract

Output directory: `analytical_model/`.

The notebook exports 15 Snappy-compressed Parquet files sequentially, validates temporary files before replacement, and independently checks persisted metadata and DuckDB accessibility. After successful validation it publishes `model_validation_manifest.json` using a temporary file and atomic replacement. The previous manifest is invalidated before a new export.

The JSON manifest (contract version 1) includes:

- UTC validation timestamp and integrated validity, readiness, export and persisted-model status.
- Model inventory and aggregate attribute validity counts.
- Monetary conversion conventions.
- Per-table file name, record count, attribute count, schema, compression, byte size and nanosecond modification timestamp.

Notebooks 04 (Business Performance Analysis) and 05 (Reporting Datamart) independently verify the manifest and corresponding file metadata before consuming the model. They rely on the established validity contract rather than repeating full attribute validity scans. Metric-specific eligibility rules remain necessary.

File size and modification timestamps provide lightweight change detection, not cryptographic integrity guarantees. Metadata and sample accessibility checks do not constitute exhaustive record-level comparison. Parquet files are replaced individually rather than as a single transactional model snapshot.

## Recorded execution results

| Metric | Result |
|---|---:|
| Parquet files | 15 |
| Independently accessible tables | 15/15 |
| Validated attributes | 131/131 |
| Detected attribute validity violations | 0 |
| Compressed model storage | 3.1994 GiB |
| Integrated validity consolidation | 0.08 seconds |
| Model export | 81.87 seconds |
| Independent export validation | 1.34 seconds |
| Earlier recorded notebook runtime | 4.89 minutes |
| Persisted model validation and cleanup | PASS |

The detailed timings above reflect the saved December 8, 2026 execution. Subsequent full pipeline runs completed successfully on December 14 and December 20, including downstream manifest integration. Runtime and storage depend on the execution environment.
