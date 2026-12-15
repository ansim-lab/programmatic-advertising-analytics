# Notebook 02 — Data Quality and Standardization

**Final full-pipeline run (December 14, 2026):** 87.14 minutes wall-clock for this stage; completed successfully. See [pipeline execution summary](00_Run_Pipeline_README.md). Detailed historical timings below are retained as earlier execution evidence, not substituted for the final orchestration timings.

Companion documentation for the iPinYou programmatic advertising portfolio. The full assessment and decision record is retained below in notebook order. Executable implementation and generated tables are in the notebook.

## Saved execution results

- Exported datasets: **10**
- Event records: **65,489,006**
- Reference records: **6,371,430**
- Storage: **3.1304 GiB**
- Earlier saved internal runtime: **85.44 minutes**
- Final assessment, export validation and cleanup: **PASS**

## Reading the assessment and decision record

The executable cells and their generated tables are the authoritative results for the current execution. The detailed assessment narratives below preserve the development evidence, alternatives considered, interpretation and decision rationale from the original notebook. Numerical examples in these narratives describe the earlier assessment, not a new execution or a fixed acceptance target. Where the current implementation differs, the current code and its outputs take precedence. In particular, the audience compatibility assessment and final audience reference populations must be read from the current outputs. The final execution summary reports the actual saved run.

---

# Programmatic Advertising Analytics & Optimization

## Notebook 02 — Data Quality and Standardization

### 1. Introduction

#### Objective
Prepare validated event data for dimensional modeling through evidence-based consolidation, recovery and standardization.

## Input, execution and output

Run Notebook 01 (`01_Data_Preprocessing_and_Load.ipynb`) first. This notebook reads its processed event and reference datasets, creates a fresh working database, and exports standardized datasets for `03_Data_Modeling.ipynb`. No earlier execution of Notebook 02 is required.

The expected input is an iPinYou-compatible schema. Recovery rules are conservative, schema-specific hypotheses, not guarantees about a new dataset. Current-data assessments and validation outputs govern each execution. A failed validation must be investigated before using the exports.

Historical iPinYou observations retained in the Markdown are illustrative development evidence, not expected counts, acceptance thresholds or current execution results. Use the live code outputs for current results.

#### Workflow

```mermaid
flowchart LR
 A[processed_data] --> B[Quality and consolidation] --> C[Recovery and standardization] --> D[Validation] --> E[standardized_data] --> F[Notebook 03]
```

Outputs: four standardized event datasets and six reference structures in `standardized_data/`.

---

## Execution architecture

A fresh disk-backed DuckDB database uses a 4 GB configured memory limit and up to four threads. Prepared event and user-agent relations are materialized for reuse. Query timings remain in notebook outputs; no persistent performance log is created. Successful cleanup removes the dedicated working directory. Standardized outputs are written separately from processed inputs.

Earlier development encountered memory pressure during large joins. Disk-backed processing and selective materialization address this constraint; actual runtime depends on the dataset and environment.

Validation results are tracked using stable validation group identifiers. Re-executing a validation group replaces its previous results rather than accumulating duplicate counts. The final execution summary distinguishes completed and unexecuted validation groups. Environment reinitialization resets the validation tracking state.

---

#### 2.7 Environment Configuration — Summary

The analytical environment has been successfully configured 
for large-scale data quality assessment using DuckDB.

The implementation uses a disk-backed database with up to four 
processing threads and a configured memory limit of 4 GB.

Dynamic project directory detection ensures portability 
without requiring machine-specific file paths.

Reusable SQL execution, file path handling and validation 
functions have been established to support consistent 
processing throughout the notebook.

Insertion order preservation is disabled to reduce memory 
requirements during large-scale transformations. Explicit 
ordering will be applied where analytically required.

All environment configuration checks passed.

---

## 3. Source Dataset Registration

---

#### 3.8 Source Dataset Registration — Summary


All seven processed source datasets have been successfully 
registered as DuckDB views, providing direct SQL access 
without loading complete datasets into memory.

##### Source Dataset Inventory

| Dataset | Records | Attributes | Format |
|---|---:|---:|---|
| Bids | 53,289,330 | 21 | Parquet |
| Impressions | 12,237,087 | 24 | Parquet |
| Clicks | 9,978 | 24 | CSV |
| Conversions | 494 | 24 | CSV |
| City | 362 | 2 | CSV |
| Region | 35 | 2 | CSV |
| User profile tags | 44 | 2 | CSV |
| **Total** | **65,537,330** | **99** | |

##### Source Dataset Composition

The source data consists of four event datasets and three 
supporting reference datasets.

The event datasets contain 65,536,889 records and account 
for approximately 5.55 GiB of physical storage.

The reference datasets contain 441 records supporting 
geographic and audience attribute interpretation.

Bidding and impression datasets represent the majority 
of the source data volume and will require memory-efficient 
processing during subsequent assessments.

##### Source Schema Observations

- All source attributes are currently represented as VARCHAR.
- The four event datasets share 21 common attributes.
- Impression, click and conversion datasets contain three 
  additional attributes: log_type, paying_price and 
  landing_page_url.
- All event datasets contain bid identifiers and timestamps, 
  providing a foundation for cross-event relationship assessment.
- Geographic and audience reference datasets contain identifier 
  and descriptive attribute pairs.

Source data types and missing-value representations are 
retained at this stage to support accurate initial profiling.

Data type conversions and attribute transformations will 
be determined based on observed data characteristics and 
analytical requirements.

All source registration checks passed.

---

## 4. Initial Data Quality Assessment

### 4.1 Attribute Completeness Assessment

---

#### 4.1.6 Attribute Completeness Assessment — Summary


##### Key Findings

All core event identifiers, timestamps, advertiser, exchange,
creative, placement and pricing attributes are fully populated.

Missing values are represented by textual NULL values and
empty strings rather than actual SQL NULL values.

The principal attribute completeness limitations are
summarized below.

| Attribute | Bids | Impressions | Clicks | Conversions |
|---|---:|---:|---:|---:|
| User ID | 56.79% | 100.00% | 100.00% | 100.00% |
| Domain | 80.24% | 95.13% | 94.47% | 93.72% |
| URL | 83.29% | 98.90% | 96.54% | 96.36% |
| User tags | 0.00% | 86.18% | 90.51% | 96.36% |
| Anonymous URL ID | 3.05% | 0.00% | 0.00% | 0.00% |

User agent and IP attributes have high completeness across
all event datasets.

All supporting geographic and audience reference attributes
are fully populated.

##### Analytical Implications and Proposed Treatment

| Data Quality Finding | Potential Analytical Impact | Proposed Treatment |
|---|---|---|
| Missing bidding user IDs | Limited user-level bidding analysis | Assess reliable recovery opportunities |
| Missing domains and URLs | Reduced inventory analysis coverage | Preserve records and assess recoverability |
| Missing audience tags | Limited audience segmentation | Define eligible analytical populations |
| Fully missing bidding user tags | No direct bidding audience information | Consider attribute exclusion |
| Predominantly missing anonymous URL IDs | Limited inventory identification value | Assess analytical relevance before exclusion |
| Inconsistent missing-value representation | Inconsistent filtering and aggregation | Standardize to SQL NULL |

##### Data Quality Priorities

| Priority | Assessment |
|---|---|
| High | Event identifier validity, uniqueness and attribution integrity |
| High | Timestamp and pricing validity |
| Medium | Contextual attribute completeness and reliable recovery |
| Medium | Geographic and audience reference coverage |
| Low | Recovery of attributes with limited analytical relevance |

Missing contextual attributes do not independently justify
removing otherwise valid event records.

Attribute reconstruction will be addressed in the standardization stage,
with priority given to attributes that support the defined
business questions.

No source data has been modified during this assessment.

---

##### Analytical Implications and Proposed Treatment

| Data Quality Finding | Potential Analytical Impact | Proposed Treatment |
|---|---|---|
| Missing bidding user IDs | Limited user-level bidding analysis | Assess reliable recovery opportunities |
| Missing domains and URLs | Reduced inventory analysis coverage | Preserve records and assess recoverability |
| Missing audience tags | Limited audience segmentation | Define eligible analytical populations |
| Fully missing bidding user tags | No direct bidding audience information | Consider attribute exclusion |
| Predominantly missing anonymous URL IDs | Limited inventory identification value | Assess analytical relevance before exclusion |
| Inconsistent missing-value representation | Inconsistent filtering and aggregation | Standardize to SQL NULL |



##### Data Quality Priorities

| Priority | Assessment |
|---|---|
| High | Event identifier validity, uniqueness and attribution integrity |
| High | Timestamp and pricing validity |
| Medium | Contextual attribute completeness and reliable recovery |
| Medium | Geographic and audience reference coverage |
| Low | Recovery of attributes with limited analytical relevance |

Missing contextual attributes do not independently justify
removing otherwise valid event records.

Attribute reconstruction will be addressed in the standardization stage,
with priority given to attributes that support the defined
business questions.

No source data has been modified during this assessment.

---

### 4.2 Attribute Validity Assessment

---

##### Core Attribute Validity


All assessed core event attributes satisfy the defined
technical validity rules, except for region and city
attributes in the bidding dataset.

| Dataset | Attribute | Invalid Records | Invalid (%) |
|---|---|---:|---:|
| Bids | Region | 2,230 | 0.0042% |
| Bids | City | 2,230 | 0.0042% |

Geographic identifiers are considered technically valid
when they can be converted to non-negative integers.

The identified invalid values do not satisfy this
requirement, despite being populated in the source data.
Their specific values and causes have not yet been assessed.

Interestingly, the number of invalid region and city
values corresponds to the number of missing IP values
identified in Section 4.1, suggesting a potential
relationship between these attributes. However, record-level
agreement has not yet been established.

Two aspects of geographic data quality should be distinguished:

| Assessment | Purpose |
|---|---|
| Technical validity | Confirm that identifiers satisfy the expected numeric format |
| Reference integrity | Confirm that identifiers correspond to documented geographic locations |

The current assessment addresses technical validity only.

Given the small affected population and the importance of
preserving bidding records, further investigation and
appropriate treatment will be performed during geographic
standardization in the standardization stage.

No invalid timestamp formats, negative pricing values
or non-positive placement dimensions were identified
under the applied validity rules.

---

### 4.3 Event Uniqueness Assessment

---

#### 4.3.5 Event Uniqueness Assessment — Summary


##### Event Identifier Uniqueness

The bidding dataset contains one record per bid identifier.
Repeated bid identifiers are present in all downstream
event datasets.

| Dataset | Unique Bid IDs | Repeated Bid IDs | Additional Records | Additional (%) |
|---|---:|---:|---:|---:|
| Bids | 53,289,330 | 0 | 0 | 0.00% |
| Impressions | 12,190,347 | 45,044 | 46,740 | 0.38% |
| Clicks | 8,838 | 719 | 1,140 | 11.43% |
| Conversions | 404 | 57 | 90 | 18.22% |

Additional records represent records beyond the first
record associated with each distinct bid identifier.

Repeated bid identifiers do not necessarily indicate
erroneous or redundant event records.

##### Additional Record Classification

| Dataset | Exact Duplicates | Non-Identical Additional Records | Exact Duplicate Share |
|---|---:|---:|---:|
| Impressions | 6 | 46,734 | 0.01% |
| Clicks | 0 | 1,140 | 0.00% |
| Conversions | 76 | 14 | 84.44% |

Exact duplicates contain identical values across all
source attributes.

Non-identical additional records contain differences
in at least one source attribute and require
event-specific assessment.

##### Event-Specific Findings

| Dataset | Key Finding | Analytical Implication |
|---|---|---|
| Bids | All bid identifiers are unique | Supports opportunity-level bidding analysis |
| Impressions | Almost all additional records are non-identical | Requires assessment of conflicting or repeated impression information |
| Clicks | All additional records are non-identical | May represent multiple click events associated with an opportunity |
| Conversions | Most additional records are exact duplicates | Requires duplicate removal and assessment of remaining differences |

##### Proposed Data Treatment

- Preserve the bidding dataset at its existing record grain.
- Remove redundant exact duplicate records.
- Assess non-identical impression records before consolidation.
- Preserve meaningful click multiplicity for engagement analysis.
- Assess non-identical conversion records before establishing
  opportunity-level conversion outcomes.
- Evaluate cross-event relationships before finalizing
  downstream event consolidation rules.

Consolidation decisions should preserve meaningful event
information while preventing double counting in
opportunity-level performance metrics.

No source data has been modified during this assessment.

---

### 4.4 Initial Data Quality Assessment — Summary


The initial assessment evaluated attribute completeness,
technical validity and event identifier uniqueness across
the four event datasets and three supporting reference datasets.

#### 4.4.1 Data Quality Overview

| Quality Dimension | Bids | Impressions | Clicks | Conversions |
|---|---|---|---|---|
| Core attribute completeness | Complete | Complete | Complete | Complete |
| Contextual attribute completeness | Limited | Partial | Partial | Partial |
| Technical validity | Geographic exceptions | Passed | Passed | Passed |
| Timestamp validity | Passed | Passed | Passed | Passed |
| Bid ID uniqueness | Unique | Repeated | Repeated | Repeated |
| Exact duplicate records | 0 | 6 | 0 | 76 |

All supporting reference datasets contain fully populated
attributes and unique, technically valid identifiers.

Reference coverage and geographic consistency have not
yet been assessed.

#### 4.4.2 Identified Data Quality Issues

| Issue | Affected Population | Priority |
|---|---|---|
| Non-standard missing-value representation | All event datasets | High |
| Non-identical additional impression records | 46,734 records | High |
| Exact duplicate records | 82 records | High |
| Non-identical additional conversion records | 14 records | High |
| Repeated click activity | 719 bid IDs | High |
| Missing bidding user identifiers | 43.21% of bids | Medium |
| Missing domain and URL information | All event datasets | Medium |
| Missing downstream audience tags | All downstream datasets | Medium |
| Invalid geographic identifiers | 0.0042% of bids per attribute | Medium |
| Fully or predominantly missing attributes | Selected event attributes | Low |

Priority reflects potential analytical impact rather than
the number of affected records alone.

#### 4.4.3 Assessment Conclusion

The source datasets provide a suitable foundation for
further data preparation and analytical modeling.

The principal remaining requirements are cross-event
attribution assessment, downstream event consolidation
and contextual attribute standardization.

All initial assessment validation checks passed.
The original source datasets remain unchanged.

---

## 5. Missing-Value Standardization and Data Type Conversion

---

### 5.6 Missing-Value Standardization and Data Type Conversion — Summary


#### Standardization Results

Textual NULL values and empty strings were standardized
to SQL NULL across all event datasets.

| Dataset | Attributes Standardized | Missing Values Standardized | Data Types Converted |
|---|---:|---:|---:|
| Bids | 7 | 147,428,183 | 5 |
| Impressions | 5 | 14,660,979 | 7 |
| Clicks | 5 | 11,832 | 7 |
| Conversions | 5 | 567 | 7 |
| **Total** | **22** | **162,101,561** | **26** |

Standardized missing values represent individual attribute
values rather than distinct event records.

Supporting reference datasets required no missing-value
standardization or data type conversion.

#### Analytical Data Types

| Attribute Group | Standardized Type | Analytical Purpose |
|---|---|---|
| Timestamp | TIMESTAMP | Temporal analysis and event sequencing |
| Placement dimensions | INTEGER | Inventory size analysis |
| Pricing attributes | DECIMAL(18,6) | Precise cost and bidding calculations |
| Event type | INTEGER | Event classification |
| Categorical identifiers | VARCHAR | Identifier preservation and event matching |
| Contextual attributes | VARCHAR | Subsequent attribute standardization |

#### Data Preservation

| Metric | Before Standardization | After Standardization |
|---|---:|---:|
| Event records | 65,536,889 | 65,536,889 |
| Reference records | 441 | 441 |
| Total records | 65,537,330 | 65,537,330 |
| Total attributes across datasets | 99 | 99 |

#### Implementation Approach

Standardized datasets were implemented as DuckDB views,
providing consistent missing-value representations and
analytical data types without creating intermediate files.

This approach preserves the original source datasets
and avoids unnecessary intermediate storage.

#### Assessment Conclusion

- All original records and attributes have been preserved.
- Missing-value representations have been standardized.
- Core analytical data types have been established.
- Geographic identifier treatment remains deferred to the standardization stage.
- No attribute imputation or event consolidation has been performed.

All validation checks passed.

The standardized datasets are ready for cross-event
relationship assessment.

---

## 6. Cross-Event Relationship Assessment

---

### 6.6 Cross-Event Relationship Assessment — Summary


#### Cross-Event Attribution Coverage

Cross-event relationships were assessed at the distinct
bid identifier level to prevent repeated event records
from inflating matching statistics.

| Source Event | Related Event | Matched Bid IDs | Unmatched Bid IDs | Match Rate |
|---|---|---:|---:|---:|
| Impressions | Bids | 12,190,347 | 0 | 100.00% |
| Clicks | Bids | 8,838 | 0 | 100.00% |
| Conversions | Bids | 404 | 0 | 100.00% |
| Clicks | Impressions | 8,751 | 87 | 99.02% |
| Conversions | Impressions | 391 | 13 | 96.78% |
| Conversions | Clicks | 404 | 0 | 100.00% |

#### Event Relationship Structure

```mermaid
flowchart TD
    B["Bidding Opportunities<br/>53,289,330 unique IDs"]
    I["Observed Impression Opportunities<br/>12,190,347 unique IDs"]
    C["Clicked Opportunities<br/>8,838 unique IDs"]
    V["Converted Opportunities<br/>404 unique IDs"]
    M["Missing Impression Records<br/>87 unique IDs<br/>Including 13 converted opportunities"]

    B -->|"100% bidding coverage"| I
    I -->|"8,751 matched"| C
    C -->|"404 matched"| V
    B -.-> M
    M -.->|"87 unmatched to impressions"| C

---

#### Analytical Implications


| Finding | Analytical Implication |
|---|---|
| Complete bidding coverage | Supports attribution of downstream events to bidding opportunities |
| Missing impression records | May result in incomplete delivery and engagement measurement |
| Complete conversion-to-click coverage | Supports opportunity-level post-click conversion analysis |
| Converted opportunities without impressions | May result in understated conversion counts in impression-based analysis |

Although the missing impression population is small relative
to total impression volume, it represents approximately
0.98% of clicked opportunities and 3.22% of converted
opportunities.

Consequently, its analytical impact is more significant
for engagement and conversion measurement than for
overall impression volume.

#### Proposed Data Treatment

- Preserve all downstream events with valid bidding identifiers.
- Assess the feasibility of reconstructing missing impression
  records using available bidding and downstream event information.
- Distinguish observed impressions from reconstructed impressions.
- Avoid unsupported reconstruction of unavailable pricing
  or contextual information.
- Establish appropriate event consolidation rules before
  calculating opportunity-level performance metrics.

All validation checks passed.

No source data has been modified during this assessment.

---

## 7. Missing Impression Assessment and Reconstruction

### 7.1 Missing Impression Assessment

---

#### 7.1.7 Missing Impression Assessment — Summary


##### Affected Event Population

| Related Event | Records | Unique Bid IDs |
|---|---:|---:|
| Bids | 87 | 87 |
| Clicks | 104 | 87 |
| Conversions | 18 | 13 |

All missing impression opportunities are supported by
existing bidding and click records.

Of these opportunities, 13 also have associated
conversion records.

##### Temporal Consistency

| Event Relationship | Opportunities | Correct Chronological Order | Median Interval |
|---|---:|---:|---:|
| Bid to first click | 87 | 100% | 44.276 sec |
| First click to conversion | 13 | 100% | 15.358 sec |

No negative or zero time intervals were identified
for the assessed event relationships.

The observed chronological consistency supports the
inference that impression delivery occurred between
the associated bidding and click events.

However, the exact impression timestamps remain unknown.

##### Attribute Recovery Availability

| Attribute | Available Opportunities | Availability | Downstream Conflicts |
|---|---:|---:|---:|
| User ID | 87 | 100.00% | 0 |
| User agent | 87 | 100.00% | 0 |
| Domain | 75 | 86.21% | 0 |
| URL | 85 | 97.70% | 0 |
| User tags | 66 | 75.86% | 0 |
| Paying price | 87 | 100.00% | 0 |
| Landing page URL | 87 | 100.00% | 0 |
| Anonymous URL ID | 0 | 0.00% | 0 |

Geographic, exchange, advertiser, creative, placement
and bidding price attributes are fully available and
consistent across the related event records.

##### Cross-Event Attribute Differences

| Attribute | Conflicting Opportunities | Affected Population | Downstream Conflicts |
|---|---:|---:|---:|
| User ID | 17 | 19.54% | 0 |
| User agent | 62 | 71.26% | 0 |

Differences between bidding and downstream records
indicate that bidding context should not automatically
be used to reconstruct impression-level user information.

Downstream records provide a consistent source of user
identifiers and user agents for the affected opportunities.

##### Proposed Reconstruction Strategy

| Attribute Group | Proposed Treatment |
|---|---|
| Bid identifier | Preserve existing identifier |
| Impression timestamp | Use a documented proxy and flag as reconstructed |
| Event type | Assign the impression event type |
| User ID and user agent | Use consistent downstream values |
| Geographic and inventory attributes | Use consistent downstream values |
| Domain, URL and user tags | Recover available values and preserve remaining NULLs |
| Anonymous URL ID | Preserve as NULL |
| Paying price | Assess reliability before reconstruction |
| Impression source | Explicitly identify reconstructed records |

Reconstructed impressions must remain distinguishable
from originally observed impression records.

All validation checks passed.

No source data has been modified during this assessment.

---

### 7.2 Paying Price Reliability Assessment

---

#### 7.2.6 Paying Price Reliability Assessment — Summary


##### Cross-Event Paying Price Agreement

Paying prices were compared between observed impressions
and their associated downstream events at the distinct
bid identifier level.

| Event Comparison | Comparable Opportunities | Matching Prices | Different Prices | Agreement |
|---|---:|---:|---:|---:|
| Impressions vs. clicks | 8,751 | 0 | 8,751 | 0.00% |
| Impressions vs. conversions | 391 | 0 | 391 | 0.00% |

All comparable downstream paying prices are zero,
while their corresponding impression paying prices
are positive.

This systematic difference indicates that downstream
paying prices cannot be used as reliable substitutes
for impression paying prices.

##### Missing Impression Paying Price Availability

| Price Classification | Opportunities | Share |
|---|---:|---:|
| Zero downstream price | 87 | 100.00% |
| Positive downstream price | 0 | 0.00% |
| Missing downstream price | 0 | 0.00% |
| Conflicting downstream prices | 0 | 0.00% |

Although downstream paying prices are fully populated
and consistent, they do not provide reliable evidence
of the original impression paying prices.

##### Data Treatment Decision

| Attribute | Treatment |
|---|---|
| Observed impression paying price | Preserve original value |
| Reconstructed impression paying price | Assign SQL NULL |
| Downstream paying price | Do not use for impression cost reconstruction |

##### Analytical Implications

Reconstructed impressions can contribute to delivery,
engagement and conversion analysis but cannot provide
verified media cost information.

Cost-based performance metrics must use populations
with available and eligible impression paying prices.

Cost coverage should be reported alongside financial
performance metrics to ensure transparent interpretation.

Unknown media costs must not be interpreted as zero costs.

No source data has been modified during this assessment.

---

### 7.3 Missing Impression Reconstruction

---

#### 7.3.7 Missing Impression Reconstruction — Summary


##### Reconstruction Results

| Metric | Observed | Reconstructed | Total |
|---|---:|---:|---:|
| Impression records | 12,237,087 | 87 | 12,237,174 |
| Unique bid IDs | 12,190,347 | 87 | 12,190,434 |
| Reconstructed timestamps | 0 | 87 | 87 |
| Missing paying prices | 0 | 87 | 87 |

Reconstructed impressions represent approximately 0.0007%
of all distinct impression opportunities.

All original impression records have been preserved.

##### Cross-Event Coverage Improvement

| Event Relationship | Before Reconstruction | After Reconstruction |
|---|---:|---:|
| Clicks to impressions | 99.02% | 100.00% |
| Conversions to impressions | 96.78% | 100.00% |
| Unmatched clicked opportunities | 87 | 0 |
| Unmatched converted opportunities | 13 | 0 |

##### Remaining Attribute Completeness Limitations

| Attribute | Populated Records | Missing Records | Completeness |
|---|---:|---:|---:|
| Domain | 75 | 12 | 86.21% |
| URL | 85 | 2 | 97.70% |
| User tags | 66 | 21 | 75.86% |
| Anonymous URL ID | 0 | 87 | 0.00% |
| Paying price | 0 | 87 | 0.00% |

All other attributes required by the impression schema
are populated in the reconstructed records.

Unavailable or unreliable attribute values remain NULL
rather than being assigned unsupported estimates.

##### Reconstruction Traceability

| Attribute | Purpose |
|---|---|
| impression_source | Distinguishes observed and reconstructed impressions |
| timestamp_reconstructed | Identifies timestamps assigned using the first observed click |

The first click timestamp provides an upper-bound proxy
for the unavailable impression timestamp, rather than
the actual impression delivery time.

##### Analytical Considerations

Reconstructed impressions support opportunity-level
delivery, engagement and conversion measurement.

However, they require special treatment in:

- Cost-based performance analysis, due to unavailable
  impression paying prices.
- Event latency analysis, due to reconstructed timestamps.
- Time-based delivery analysis, due to uncertainty in
  actual impression delivery times.

##### Assessment Conclusion

Missing impression opportunities have been successfully
reconstructed using consistent downstream event information.

Complete impression coverage has been established for
all clicked and converted opportunities.

All validation checks passed.

The extended impression dataset is ready for subsequent
event consolidation.

---

##### Remaining Attribute Completeness Limitations

All other attributes required by the impression schema
are populated in the reconstructed records.

Unavailable or unreliable attribute values remain NULL
rather than being assigned unsupported estimates.



##### Reconstruction Traceability

| Attribute | Purpose |
|---|---|
| impression_source | Distinguishes observed and reconstructed impressions |
| timestamp_reconstructed | Identifies timestamps assigned using the first observed click |

The first click timestamp provides an upper-bound proxy
for the unavailable impression timestamp, rather than
the actual impression delivery time.



##### Analytical Considerations

Reconstructed impressions support opportunity-level
delivery, engagement and conversion measurement.

However, they require special treatment in:

- Cost-based performance analysis, due to unavailable
  impression paying prices.
- Event latency analysis, due to reconstructed timestamps.
- Time-based delivery analysis, due to uncertainty in
  actual impression delivery times.

---

## 8. Downstream Event Consolidation

### 8.1 Conversion Record Assessment

---

#### 8.1.8 Conversion Record Assessment — Summary


##### Exact Duplicate Removal

| Metric | Records |
|---|---:|
| Original conversion records | 494 |
| Exact duplicates removed | 76 |
| Remaining conversion records | 418 |
| Unique conversion bid IDs | 404 |
| Remaining repeated bid IDs | 12 |
| Remaining additional records | 14 |

Exact duplicate removal eliminated 15.38% of the original
conversion records while preserving all distinct
conversion opportunities.

##### Remaining Attribute Differences

Only three attributes differ within the remaining
repeated conversion groups.

| Attribute | Affected Bid IDs | Share of Repeated Groups |
|---|---:|---:|
| User ID | 12 | 100.00% |
| User agent | 8 | 66.67% |
| User tags | 2 | 16.67% |

All other attributes, including timestamps, advertiser,
creative, geographic, inventory and pricing information,
are consistent within each repeated group.

##### Temporal Consistency

| Assessment | Opportunities |
|---|---:|
| Identical conversion timestamps | 12 |
| Different conversion timestamps | 0 |
| Conversion before first click | 0 |
| Conversion after first click | 12 |

All remaining repeated conversion groups have identical
conversion timestamps and valid chronological sequencing
relative to their associated first click.

##### Analytical Interpretation

The remaining differences are concentrated in user
identification and contextual attributes rather than
conversion timing or advertising opportunity information.

Some user agent differences indicate substantially
different device environments, rather than minor
differences in string representation.

The observed records support consolidation at the
conversion opportunity level, subject to appropriate
user attribution rules.

##### Proposed Consolidation Strategy

- Establish one conversion record per bid identifier.
- Compare conflicting user identifiers with associated
  click and impression records.
- Use consistent cross-event evidence to resolve
  user attribution where possible.
- Preserve associated user attributes from the selected
  conversion record.
- Avoid arbitrary user attribution where the available
  evidence is insufficient.
- Retain traceability of the applied consolidation method.

Detailed user agent and audience attribute standardization
will be performed in the standardization stage.

All validation checks passed.

---

### 8.2 Conversion Attribution and Consolidation

---

#### 8.2.7 Conversion Attribution and Consolidation — Summary


##### Attribution Assessment

Cross-event user identifiers were compared between
repeated conversion records and their associated
click and impression records.

| Attribution Outcome | Opportunities | Share |
|---|---:|---:|
| Uniquely resolved attribution | 0 | 0.00% |
| Unresolved multiple candidates | 12 | 100.00% |

Cross-event evidence did not identify a unique
supported conversion record for any of the remaining
repeated conversion groups.

Consequently, consistent attributes were preserved,
while conflicting attributes were assigned NULL.

##### Consolidation Results

| Metric | Records |
|---|---:|
| Original conversion records | 494 |
| Exact duplicates removed | 76 |
| Additional records consolidated | 14 |
| Final conversion opportunities | 404 |
| Total record reduction | 18.22% |
| Unique opportunity retention | 100.00% |

The consolidated conversion dataset contains one
record per distinct bid identifier.

##### Final User Attribute Completeness

| Attribute | Populated Records | Missing Records | Completeness |
|---|---:|---:|---:|
| User ID | 392 | 12 | 97.03% |
| User agent | 395 | 9 | 97.77% |
| User tags | 386 | 18 | 95.54% |

The introduction of NULL values for conflicting
attributes represents a deliberate data reliability
decision rather than a loss of conversion opportunities.

##### Analytical Implications

- All 404 conversion opportunities remain available
  for advertising performance measurement.
- Unresolved user identifiers affect 2.97% of
  conversion opportunities.
- User-level analysis must account for unavailable
  or unresolved user attribution.
- Opportunity-level conversion measurement remains
  supported through the bid identifier.
- Conversion timestamps and cross-event relationships
  have been preserved.
- The attribution_method attribute provides
  traceability of consolidation decisions.

Conversion counts represent converted advertising
opportunities rather than independently verified
individual conversion actions.

##### Assessment Conclusion

Conversion consolidation has established a unique
opportunity-level dataset while preserving consistent
source information and avoiding unsupported attribution.

Further contextual attribute recovery and standardization
will be considered in the standardization stage where supported
by reliable evidence.

All validation checks passed.

---

### 8.3 Click Record Assessment

---

#### 8.3 Click Record Assessment — Summary


##### Click Record Multiplicity

| Metric | Records |
|---|---:|
| Original click records | 9,978 |
| Unique clicked opportunities | 8,838 |
| Single-record opportunities | 8,119 |
| Repeated opportunities | 719 |
| Records within repeated groups | 1,859 |
| Additional click records | 1,140 |
| Maximum records per opportunity | 17 |

Repeated click opportunities represent 8.14% of all
distinct clicked opportunities.

Unlike repeated conversion records, additional click
records predominantly contain distinct event timestamps
and may represent separate interactions.

##### Click Record Distribution

| Records per Opportunity | Opportunities | Share |
|---|---:|---:|
| 1 | 8,119 | 91.86% |
| 2 | 516 | 5.84% |
| 3 | 117 | 1.32% |
| 4 | 40 | 0.45% |
| 5 or more | 46 | 0.52% |

##### Attribute Differences

| Attribute | Affected Bid IDs | Share of Repeated Groups |
|---|---:|---:|
| Timestamp | 718 | 99.86% |
| User ID | 84 | 11.68% |
| User agent | 52 | 7.23% |
| User tags | 29 | 4.03% |

Attribute differences are limited to event timing
and user-related information.

All remaining advertising opportunity attributes
are consistent within repeated click groups.

##### Temporal Characteristics

| Metric | Value |
|---|---:|
| Opportunities with different timestamps | 718 |
| Opportunities with identical timestamps | 1 |
| Opportunities containing repeated timestamps | 2 |
| Median first-to-last click interval | 8.625 sec |
| 95th percentile interval | 324.457 sec |
| Maximum interval | 68,869.582 sec |

The median interval indicates that repeated click
records generally occur within a short period.

However, the distribution contains a long tail,
with some recorded interactions separated by
several hours.

Distinct timestamps support the interpretation of
separate recorded events but do not independently
verify distinct genuine user interactions.

##### Click and Conversion Sequencing

| Assessment | Opportunities | Share |
|---|---:|---:|
| Converted opportunities | 404 | 100.00% |
| Conversion after first click | 404 | 100.00% |
| Conversion after last click | 386 | 95.54% |
| Conversion before last click | 18 | 4.46% |

All converted opportunities have a recorded click
preceding the conversion timestamp.

For 18 opportunities, additional click activity
was recorded after conversion.

The first click timestamp therefore provides a
consistent opportunity-level reference for
subsequent engagement and conversion analysis.

##### Proposed Consolidation Strategy

| Attribute | Proposed Treatment |
|---|---|
| Bid ID | One record per opportunity |
| Timestamp | Earliest recorded click timestamp |
| Click record count | Preserve original record multiplicity |
| Consistent attributes | Preserve original values |
| Conflicting user attributes | Resolve using available evidence |
| Selection method | Preserve consolidation traceability |

##### Analytical Implications

Two complementary engagement measures should be
supported by the consolidated dataset:

- Clicked opportunities: distinct bid identifiers
  associated with at least one click.
- Recorded clicks: total original click records,
  including repeated records.

This distinction supports opportunity-level CTR
and recorded-click CTR without discarding information
about repeated click activity.

Recorded click counts should not be interpreted
as independently verified user interactions.

All validation checks passed.

---

### 8.4 Click Consolidation

---

#### Summary and Analytical Implications


##### Click Consolidation Results

| Metric | Value |
|---|---:|
| Original click records | 9,978 |
| Consolidated clicked opportunities | 8,838 |
| Repeated click opportunities | 719 |
| Additional records retained through counts | 1,140 |
| Maximum click records per opportunity | 17 |
| Unresolved user attribution | 1 |
| Opportunity retention | 100.00% |
| Original click count retention | 100.00% |

The consolidated click dataset contains one record
per distinct bid identifier while preserving original
click record multiplicity.

##### Selection Methods

| Selection Method | Opportunities | Share |
|---|---:|---:|
| Unique click record | 8,119 | 91.8647% |
| Earliest click record | 718 | 8.1240% |
| Earliest click — unresolved attribution | 1 | 0.0113% |

The earliest recorded click was selected as the
representative event for each repeated opportunity.

For conflicting records sharing the earliest timestamp,
only independently unambiguous conversion user identifiers
were considered as additional attribution evidence.

Bid and impression user identifiers were excluded from
click attribution resolution. Conversion records previously
resolved using click evidence were also excluded to prevent
circular attribution.

For the single unresolved opportunity, consistent
attributes were preserved and conflicting attributes
were assigned NULL.

##### Final User Attribute Completeness

| Attribute | Populated Records | Missing Records | Completeness |
|---|---:|---:|---:|
| User ID | 8,837 | 1 | 99.9887% |
| User agent | 8,833 | 5 | 99.9434% |
| User tags | 8,012 | 826 | 90.6540% |

Remaining missing contextual attributes will be
considered during the standardization stage, subject to the
availability of reliable reconstruction evidence.

##### Consolidation Traceability

| Attribute | Purpose |
|---|---|
| timestamp | Earliest recorded click timestamp |
| click_record_count | Original number of click records per opportunity |
| selection_method | Applied representative record selection method |

##### Supported Engagement Metrics

| Metric | Definition |
|---|---|
| Clicked opportunities | Count of consolidated click records |
| Recorded clicks | Sum of click_record_count |
| Opportunity-level CTR | Clicked opportunities / impression opportunities |
| Recorded-click CTR | Recorded clicks / impression opportunities |
| Post-click conversion rate | Converted clicked opportunities / clicked opportunities |

Preserving click record multiplicity supports both
opportunity-level engagement analysis and analysis
of repeated recorded activity.

Recorded clicks do not necessarily represent
independently verified user interactions.

##### Assessment Conclusion

Click consolidation established a unique opportunity-level
dataset while preserving original click counts, earliest
event timestamps, supported contextual attributes,
and complete impression and conversion relationships.

All validation checks passed.

---

##### Consolidation Traceability

| Attribute | Purpose |
|---|---|
| timestamp | Earliest recorded click timestamp |
| click_record_count | Original number of click records per opportunity |
| selection_method | Applied representative record selection method |

---

### 8.5 Impression Record Assessment

---

#### Summary and Analytical Implications


##### Impression Record Uniqueness

| Metric | Records |
|---|---:|
| Total impression records | 12,237,174 |
| Unique impression opportunities | 12,190,434 |
| Single-record opportunities | 12,145,390 |
| Repeated opportunities | 45,044 |
| Records in repeated groups | 91,784 |
| Additional records | 46,740 |
| Maximum records per opportunity | 24 |

Repeated impression opportunities represent only 0.3695%
of all impression opportunities.

Most repeated opportunities contain exactly two records,
indicating that high record multiplicity is relatively rare.

##### Exact Duplicate Assessment

| Metric | Records |
|---|---:|
| Original repeated opportunities | 45,044 |
| Exact duplicate records removed | 6 |
| Opportunities resolved by exact deduplication | 4 |
| Remaining repeated opportunities | 45,040 |
| Remaining additional records | 46,734 |

Exact duplication accounts for only a small proportion
of additional impression records.

Most repeated opportunities contain genuine differences
in recorded attributes and require further assessment.

##### Attribute Differences

| Attribute | Affected Opportunities | Share |
|---|---:|---:|
| Timestamp | 44,983 | 99.8734% |
| User ID | 39,358 | 87.3845% |
| User tags | 20,362 | 45.2087% |
| User agent | 1,091 | 2.4223% |
| Paying price | 161 | 0.3575% |

All remaining assessed attributes are consistent,
including advertiser, exchange, creative, placement,
geography, publisher domain, bid price, and floor price.

Differences are primarily concentrated in event timing
and user attribution rather than advertising inventory
or campaign characteristics.

Paying price differences require separate consideration
to preserve media cost integrity.

##### Dominant Difference Patterns

| Differing Attributes | Opportunities | Share |
|---|---:|---:|
| Timestamp, user ID, user tags | 19,477 | 43.2438% |
| Timestamp, user ID | 18,802 | 41.7451% |
| Timestamp only | 5,613 | 12.4623% |
| Other patterns | 1,148 | 2.5488% |
| Total | 45,040 | 100.0000% |

The three dominant patterns account for 97.4512%
of remaining repeated impression opportunities.

This concentration supports the development of a
small number of consolidation rules targeting the
most common patterns.

##### Temporal Assessment

| Metric | Value |
|---|---:|
| Opportunities with identical timestamps | 57 |
| Opportunities with different timestamps | 44,983 |
| Median timestamp range | 0.246 seconds |
| 95th percentile timestamp range | 43.005 seconds |
| Maximum timestamp range | 3,515.959 seconds |

Although timestamp differences are widespread,
the median interval is less than one second.

However, substantially longer intervals exist,
indicating that a single temporal interpretation
may not be appropriate for every repeated opportunity.

##### Downstream Temporal Relationships

| Event | Repeated Impression Opportunities | Before First Impression | Between First and Last | At or After Last |
|---|---:|---:|---:|---:|
| Click | 70 | 0 | 8 | 62 |
| Conversion | 5 | 0 | 0 | 5 |

All associated downstream events occur at or after
the earliest impression timestamp.

For eight clicked opportunities, at least one
impression record occurs after the earliest click.

Consequently, impression consolidation must consider
downstream event sequencing where applicable.

##### Contextual Attribute Consistency

| Attribute | All Missing | Partially Missing, Consistent | Fully Populated, Consistent | Conflicting Populated Values |
|---|---:|---:|---:|---:|
| User ID | 0 | 0 | 5,682 | 39,358 |
| User agent | 6 | 111 | 43,943 | 980 |
| User tags | 13,810 | 16,478 | 10,868 | 3,884 |

User identifier differences represent conflicts
between populated values rather than missing information.

In contrast, a substantial proportion of user tag
differences result from missing versus populated values.

Differences between raw user agent or user tag strings
do not necessarily indicate different devices or
audience profiles.

##### Consolidation Considerations

The subsequent assessment and consolidation process
should prioritize:

- Reliable user attribution across repeated records.
- Preservation of consistent contextual attributes.
- Appropriate representative impression timestamps.
- Temporal consistency with downstream events.
- Preservation of reliable paying price information.
- Explicit documentation of unresolved conflicts.

Consolidation should preserve every distinct impression
opportunity without introducing unsupported user
attribution or media cost assumptions.

All validation checks passed.

---

### 8.6 Impression User Attribution Assessment

---

#### Summary and Analytical Implications


##### Conflicting User Identifier Population

| Metric | Records |
|---|---:|
| Affected impression opportunities | 39,358 |
| Associated impression records | 79,056 |
| Distinct user identifiers | 75,073 |

##### User Identifier Structure

| Identifier Structure | Records | Share |
|---|---:|---:|
| Alphanumeric | 61,022 | 77.1883% |
| Alphanumeric with hyphen or underscore | 14,392 | 18.2048% |
| Alphabetic | 3,642 | 4.6069% |

Conflicting user identifiers generally follow similar
structural conventions.

- 74.2949% of affected opportunities contain conflicting
  identifiers with the same character structure.
- 99.9238% contain identifiers of the same length.
- User agent and user tag completeness are comparable
  across identifier structures.

Identifier structure alone does not provide sufficient
evidence for selecting a representative user identifier.

##### Browser Association

| Identifier Structure | Records Associated with the Four Dominant BIDUPlayerBrowser User Agents | Share |
|---|---:|---:|
| Alphanumeric | 57,075 | 93.53% |
| Alphanumeric with hyphen or underscore | 13,484 | 93.69% |
| Alphabetic | 3,343 | 91.79% |
| Total | 73,902 | 93.48% |

The four most frequent BIDUPlayerBrowser user agent
strings account for 93.48% of impression records
associated with conflicting user identifiers.

This concentration is consistent across identifier
structures and indicates a potentially systematic
browser-associated pattern.

Further assessment is required to establish whether
this browser is disproportionately associated with
repeated impression opportunities.

Browser association alone does not establish the
cause of identifier conflicts or identifier validity.

##### Advertiser and Exchange Associations

Identifier structure distributions are broadly
consistent across the represented advertisers
and advertising exchanges.

No clear advertiser-specific or exchange-specific
identifier structure pattern was identified.

##### Cross-Event User Identifier Agreement

| Related Event | Comparable Opportunities | Matching User ID | No Matching User ID | Agreement |
|---|---:|---:|---:|---:|
| Bid | 20,631 | 2,540 | 18,091 | 12.3116% |
| Click | 62 | 59 | 3 | 95.1613% |
| Conversion | 5 | 4 | 1 | 80.0000% |

Bid user identifiers demonstrate substantially lower
agreement with impression user identifiers than
downstream event identifiers within the assessed
population.

Additionally, 18,727 associated bid opportunities
have missing user identifiers.

Click and conversion records may provide supporting
attribution evidence when their identifiers are
unambiguous and temporally consistent.

However, downstream event coverage is limited,
preventing this approach from resolving most
impression user identifier conflicts.

##### Consolidation Considerations

The assessment supports the following conclusions:

- Identifier length and character structure should
  not determine representative record selection.
- Bid user identifiers should not be used as the
  default attribution reference.
- Unambiguous downstream user identifiers may
  provide supporting attribution evidence.
- The dominant BIDUPlayerBrowser association requires
  focused assessment before consolidation.
- Unsupported user attribution should be avoided.

All validation checks passed.

---

### 8.7 Browser-Associated Impression Assessment

---

#### Summary and Analytical Implications


##### Browser Prevalence

| Impression Population | Browser-Associated Records | Browser Share | Relative Prevalence |
|---|---:|---:|---:|
| All impression records | 114,976 | 0.9396% | 1.00x |
| Repeated impression records | 74,508 | 81.1829% | 86.40x |
| Conflicting user ID records | 74,490 | 94.2243% | 100.29x |

BIDUPlayerBrowser is disproportionately represented
among repeated impression records and records associated
with conflicting user identifiers.

Its prevalence among conflicting user ID records is
approximately 100 times greater than its prevalence
across the overall impression population.

This indicates a systematic browser-associated pattern,
although the underlying cause cannot be established
from the available data.

##### Browser Association Within Repeated Opportunities

| Browser Association | Opportunities | Conflicting User ID Opportunities | Share of User ID Conflicts |
|---|---:|---:|---:|
| Exclusive browser association | 37,241 | 37,232 | 94.5983% |
| No observed browser association | 7,778 | 2,105 | 5.3483% |
| Mixed browser association | 21 | 21 | 0.0534% |
| Total | 45,040 | 39,358 | 100.0000% |

The dominant population consists of opportunities
in which every impression record contains the
BIDUPlayerBrowser marker.

This concentration supports a focused consolidation
strategy rather than individual investigation of
all conflicting user identifiers.

##### Contextual and Pricing Consistency

| Browser Association | Conflicting User ID Opportunities | Differing User Agents | Differing Paying Prices |
|---|---:|---:|---:|
| Exclusive browser association | 37,232 | 0 | 0 |
| No observed browser association | 2,105 | 1,001 | 161 |
| Mixed browser association | 21 | 21 | 0 |

All exclusively browser-associated opportunities
with conflicting user identifiers have consistent
user agents and paying prices.

Consequently, user identifier conflicts can be
addressed separately from device classification
and media cost preservation.

All paying price conflicts occur within opportunities
without an observed BIDUPlayerBrowser association.

##### Audience Attribute Consistency

| Audience Tag Status | Exclusive Browser Opportunities | Share |
|---|---:|---:|
| All missing | 12,784 | 34.3361% |
| Partially missing, consistent | 15,609 | 41.9236% |
| Fully populated, consistent | 5,537 | 14.8716% |
| Conflicting populated values | 3,302 | 8.8687% |
| Total | 37,232 | 100.0000% |

Audience tag differences are predominantly associated
with missing versus populated information rather
than conflicting populated tag values.

However, audience tags remain associated with their
original user identifiers. Transferring tags between
conflicting identifiers without supporting evidence
could introduce incorrect audience attribution.

##### Earliest and Latest Audience Completeness

| Audience Completeness Pattern | Opportunities | Share |
|---|---:|---:|
| Both missing | 12,768 | 34.2931% |
| Latest populated only | 11,643 | 31.2715% |
| Both populated | 8,833 | 23.7242% |
| Earliest populated only | 3,941 | 10.5850% |
| Identical timestamps | 47 | 0.1262% |

Latest impression records demonstrate greater
audience tag availability than earliest records.

Nevertheless, attribute completeness alone does
not establish user identifier reliability or
correct impression timing.

##### Analytical Implications

The assessment identifies a dominant browser-associated
population characterized by conflicting user identifiers
but consistent device and pricing information.

The subsequent consolidation methodology should:

- Preserve consistent advertising inventory,
  device, and pricing attributes.
- Distinguish reliable attribution evidence from
  attribute completeness.
- Maintain the association between user identifiers
  and their original audience attributes.
- Avoid unsupported user attribution.
- Assess conflicting paying prices separately.
- Preserve all distinct impression opportunities.

Browser association should not be interpreted as
evidence of fraudulent traffic or invalid user
identifiers.

All validation checks passed.

---

### 8.8 Audience Profile Compatibility Assessment

Compare canonical tag sets in repeated impression opportunities using the current tag reference. Long-term and in-market interests must agree exactly. A missing gender is not a contradiction; conflicting gender is excluded when interests agree. Unknown or unsupported tags prevent partial reconciliation. No similarity score or repeated user-ID assessment is needed.

This is an opportunity-level assessment, not evidence of shared identity. Section 8.10 applies the same rules to records belonging to the resolved identifier; if identity is unresolved, only agreement across at least two populated profiles may be retained, without assigning a user identifier.

---

#### 8.8 Assessment conclusion and audience recovery boundaries

Compare canonical tag sets, rather than raw string order. Separate long-term interest and in-market tags from recognized gender tags. Identical interest sets can support a compatible profile when gender is missing from some records; conflicting gender tags are excluded while compatible interests are retained. Different interest sets and unclassified tags do not support a merged profile. For unresolved identity, require at least two populated profiles with a nonempty shared interest set. Compatibility is evidence about audience attributes, not proof of common identity. The current assessment tables quantify the categories; candidate compatibility is not the same as confirmed recovery during consolidation.

---

### 8.9 Impression Paying Price Assessment

---

#### Summary and Analytical Implications


##### Conflicting Paying Price Population

| Metric | Records |
|---|---:|
| Affected opportunities | 161 |
| Associated impression records | 322 |
| Additional records | 161 |
| Maximum distinct prices per opportunity | 2 |

Every affected opportunity contains exactly two
impression records with different paying prices.

In all cases, one paying price is zero and the
other is positive.

##### Paying Price Differences

| Metric | Value |
|---|---:|
| Minimum price difference | 5.00 |
| Median price difference | 73.00 |
| Mean price difference | 76.42 |
| 95th percentile price difference | 213.00 |
| Maximum price difference | 258.00 |

All prices are expressed in their original source units.

Relative price differences are undefined because
the minimum paying price is zero in every affected
opportunity.

##### Paying Price Boundary Assessment

| Price Relationship | Impression Records | Share |
|---|---:|---:|
| Below floor price | 161 | 50.0000% |
| Within floor and bid boundaries | 160 | 49.6894% |
| Above bid price | 1 | 0.3106% |

All zero paying prices fall below their corresponding
recorded floor prices.

For 160 opportunities, exactly one paying price
satisfies both the floor and bid price boundaries.

For one opportunity, neither recorded paying price
satisfies both boundaries.

##### Temporal Paying Price Relationships

| Relationship | Opportunities | Share |
|---|---:|---:|
| Earliest price higher | 160 | 99.3789% |
| Earliest price lower | 1 | 0.6211% |

Positive paying prices are predominantly associated
with the earliest impression record.

However, temporal ordering alone does not establish
the correct paying price.

Price boundary consistency provides additional
evidence for representative price selection.

##### Aggregate Paying Price Sensitivity

| Metric | Value |
|---|---:|
| Consistent opportunity price total | 953,805,501 |
| Minimum conflicting price total | 0 |
| Maximum conflicting price total | 12,303 |
| Minimum aggregate price scenario | 953,805,501 |
| Maximum aggregate price scenario | 953,817,804 |
| Aggregate price difference | 12,303 |
| Overall price sensitivity | 0.001290% |

The aggregate sensitivity analysis considers one
paying price per impression opportunity.

Reconstructed impressions with unavailable paying
prices are excluded from price aggregation.

Alternative paying price selection scenarios have
a negligible impact on aggregate media costs.

Nevertheless, appropriate price selection remains
important for opportunity-level cost accuracy.

##### Proposed Paying Price Consolidation Rules

| Condition | Proposed Treatment |
|---|---|
| Consistent paying prices | Preserve the recorded price |
| Exactly one price within floor and bid boundaries | Retain the supported price |
| Multiple conflicting prices without sufficient selection evidence | Assign NULL |
| No price within floor and bid boundaries | Assign NULL |
| Reconstructed impression with unavailable price | Preserve NULL |

The proposed methodology supports price selection
for 160 of the 161 conflicting opportunities.

One opportunity remains unresolved and should be
excluded from cost-based calculations while remaining
eligible for applicable delivery and engagement metrics.

Price boundary consistency is used as supporting
selection evidence rather than confirmation of the
actual historical auction clearing price.

The assessment does not establish that zero paying
prices are universally invalid outside the identified
conflicting population.

All validation checks passed.

---

##### Proposed Paying Price Consolidation Rules

| Condition | Proposed Treatment |
|---|---|
| Consistent paying prices | Preserve the recorded price |
| Exactly one price within floor and bid boundaries | Retain the supported price |
| Multiple conflicting prices without sufficient selection evidence | Assign NULL |
| No price within floor and bid boundaries | Assign NULL |
| Reconstructed impression with unavailable price | Preserve NULL |

The proposed methodology supports price selection
for 160 of the 161 conflicting opportunities.

One opportunity remains unresolved and should be
excluded from cost-based calculations while remaining
eligible for applicable delivery and engagement metrics.

Price boundary consistency is used as supporting
selection evidence rather than confirmation of the
actual historical auction clearing price.

The assessment does not establish that zero paying
prices are universally invalid outside the identified
conflicting population.

---

### 8.10 Impression Record Consolidation

---

#### Summary and Analytical Implications


##### Impression Consolidation Results

| Metric | Records |
|---|---:|
| Extended impression records | 12,237,174 |
| Consolidated impression opportunities | 12,190,434 |
| Repeated opportunities | 45,044 |
| Additional records consolidated | 46,740 |
| Maximum original records per opportunity | 24 |
| Reconstructed impression opportunities | 87 |

The impression dataset was successfully consolidated
to one record per advertising opportunity.

All distinct impression opportunities were preserved,
including reconstructed impressions and opportunities
with unresolved contextual attributes.

##### Impression Selection Methodology

| Selection Method | Opportunities | Share |
|---|---:|---:|
| Unique impression record | 12,145,303 | 99.6298% |
| Unresolved user attribution | 39,301 | 0.3224% |
| Earliest consistent impression | 5,682 | 0.0466% |
| Reconstructed impression | 87 | 0.0007% |
| Downstream user attribution | 57 | 0.0005% |
| Exact duplicate resolution | 4 | <0.0001% |

The consolidation methodology preserves original
single-record opportunities and resolves repeated
records using consistent attributes, independent
downstream evidence, price boundaries, and temporal
eligibility.

Selection methods describe the primary consolidation
decision. Separate attribution, pricing, and timestamp
methods preserve additional resolution details.

##### User Attribution

| Attribution Method | Repeated Opportunities | Share |
|---|---:|---:|
| Consistent user ID | 5,686 | 12.6232% |
| Downstream user match | 57 | 0.1265% |
| Unresolved user attribution | 39,301 | 87.2502% |
| Total | 45,044 | 100.0000% |

User attribution was resolved only when supported
by consistent original identifiers or unambiguous,
temporally consistent downstream evidence.

For 39,301 opportunities, conflicting user identifiers
could not be reliably resolved.

User identifiers and associated audience tags were
assigned NULL rather than selecting unsupported values.

These opportunities represent approximately 0.3224%
of the consolidated impression population and remain
available for applicable delivery, engagement,
inventory, and media cost analysis.

##### Paying Price Resolution

| Paying Price Method | Repeated Opportunities | Total Paying Price |
|---|---:|---:|
| Consistent paying price | 44,883 | 4,795,054 |
| Price boundary resolution | 160 | 12,045 |
| Unresolved paying price conflict | 1 | N/A |

Consistent paying prices were preserved without
duplicate cost accumulation.

For 160 opportunities, conflicting paying prices
were resolved using observed floor and bid price
boundaries.

One opportunity remained unresolved and its paying
price was assigned NULL.

Price boundary consistency provides supporting
selection evidence rather than independent
confirmation of historical auction clearing prices.

##### Representative Timestamp Selection

| Timestamp Method | Repeated Opportunities | Share |
|---|---:|---:|
| Earliest eligible timestamp | 44,823 | 99.5094% |
| Price-supported timestamp | 160 | 0.3552% |
| Downstream-supported timestamp | 57 | 0.1265% |
| Original timestamp | 4 | 0.0089% |

Representative timestamps were selected from
original impression records.

Temporal eligibility was prioritized over
price-supported timestamp selection.

Representative timestamps describe analytical
record selection and should not be interpreted
as independently verified impression occurrence times.

##### Downstream Temporal Consistency

| Metric | Click | Conversion |
|---|---:|---:|
| Associated opportunities | 8,838 | 404 |
| Original temporal inconsistencies | 643 | 0 |
| Final temporal inconsistencies | 643 | 0 |
| Newly introduced inconsistencies | 0 | 0 |
| Increased discrepancies | 0 | 0 |
| Inconsistent opportunities (%) | 7.2754% | 0.0000% |

The temporal assessment identified 643 click
opportunities in which the recorded click timestamp
precedes the earliest associated impression timestamp.

These inconsistencies were already present in the
original source records.

Consolidation introduced no new temporal
inconsistencies and did not increase existing
timestamp discrepancies.

##### Temporal Discrepancy Magnitude

| Metric | Seconds |
|---|---:|
| Minimum discrepancy | 0.001 |
| Median discrepancy | 0.216 |
| Mean discrepancy | 1.436 |
| 95th percentile discrepancy | 8.518 |
| Maximum discrepancy | 24.700 |

The majority of temporal discrepancies are relatively
small, although some extend to several seconds.

The underlying cause cannot be established from
the available event records.

Original timestamps were preserved without
unsupported corrections.

Separate click and conversion temporal quality
flags were introduced to support appropriate
latency metric eligibility.

##### Final Attribute Completeness

| Attribute | Missing Opportunities | Completeness |
|---|---:|---:|
| User identifier | 39,301 | 99.6776% |
| User agent | 2,370 | 99.9806% |
| Audience tags | 1,687,134 | 86.1602% |
| Paying price | 88 | 99.9993% |

The consolidated dataset maintains high user
identifier, user agent, and paying price coverage.

Missing contextual attributes are preserved
explicitly rather than replaced with unsupported
values.

Audience tag completeness remains lower than
other analytical attributes and should be
considered in subsequent audience analysis.

##### Final Media Cost Coverage

| Metric | Value |
|---|---:|
| Total impression opportunities | 12,190,434 |
| Priced opportunities | 12,190,346 |
| Unpriced opportunities | 88 |
| Reconstructed unpriced opportunities | 87 |
| Unresolved price opportunities | 1 |
| Total paying price (source units) | 953,817,546 |
| Price coverage | 99.999278% |

The consolidated impression dataset provides
near-complete paying price coverage.

Opportunities with unavailable paying prices
remain eligible for delivery and engagement
metrics but are excluded from cost-based
calculations requiring known prices.

##### Analytical Eligibility

| Analytical Application | Eligibility |
|---|---|
| Impression delivery | All consolidated opportunities |
| Click-through rate | All consolidated opportunities |
| Conversion analysis | Associated conversion opportunities |
| Media cost analysis | Opportunities with available paying prices |
| Cookie-level reach and frequency | Opportunities with available user identifiers |
| Audience analysis | Opportunities with available audience attributes |
| Impression-to-click latency | Observed, temporally consistent impression and click timestamps |
| Impression-to-conversion latency | Observed, temporally consistent impression and conversion timestamps |

Reconstructed impression timestamps must be
excluded from impression-based latency calculations.

Representative timestamps selected during
consolidation should remain distinguishable
from original single-record timestamps.

##### Conclusion

The consolidated impression dataset establishes
a unique advertising opportunity grain while
preserving reliable pricing, contextual, and
downstream event relationships.

Unresolved attribution, unavailable paying prices,
reconstructed impressions, and temporal
inconsistencies remain explicitly identifiable
through missing values and provenance attributes.

The resulting dataset provides a reliable
foundation for subsequent contextual
standardization and analytical modeling.

All validation checks passed.

---

##### Impression Selection Methodology

The consolidation methodology preserves original
single-record opportunities and resolves repeated
records using consistent attributes, independent
downstream evidence, price boundaries, and temporal
eligibility.

Selection methods describe the primary consolidation
decision. Separate attribution, pricing, and timestamp
methods preserve additional resolution details.

---

## 9. Final Data Quality Assessment

---

#### Summary and Analytical Implications


##### Final Event Dataset Structure

| Dataset | Records | Attributes | Unique Opportunities |
|---|---:|---:|---:|
| Bids | 53,289,330 | 21 | 53,289,330 |
| Impressions | 12,190,434 | 33 | 12,190,434 |
| Clicks | 8,838 | 26 | 8,838 |
| Conversions | 404 | 25 | 404 |
| **Total** | **65,489,006** | **105** | — |

The final event datasets cover the observation period
from June 6 to June 12, 2013.

Each dataset contains one record per advertising
opportunity, with no missing or repeated bid identifiers
within the respective dataset.

The total record count represents the combined event
populations rather than globally distinct advertising
opportunities.

Additional attributes preserve reconstruction,
consolidation, attribution, pricing, and temporal
quality information.

##### Data Preparation Outcomes

| Dataset | Source Records | Reconstructed | Additional Records Consolidated | Final Records |
|---|---:|---:|---:|---:|
| Bids | 53,289,330 | 0 | 0 | 53,289,330 |
| Impressions | 12,237,087 | 87 | 46,740 | 12,190,434 |
| Clicks | 9,978 | 0 | 1,140 | 8,838 |
| Conversions | 494 | 0 | 90 | 404 |
| **Total** | **65,536,889** | **87** | **47,970** | **65,489,006** |

Data preparation established a consistent
advertising opportunity grain across all event
datasets.

Missing impressions were reconstructed using
available downstream evidence.

Repeated event records were consolidated without
removing distinct advertising opportunities.

Unresolved attributes remain explicitly represented
as NULL values.

##### Cross-Event Relationship Integrity

| Relationship | Matched Opportunities | Match Rate |
|---|---:|---:|
| Impressions → Bids | 12,190,434 | 100% |
| Clicks → Bids | 8,838 | 100% |
| Conversions → Bids | 404 | 100% |
| Clicks → Impressions | 8,838 | 100% |
| Conversions → Impressions | 404 | 100% |
| Conversions → Clicks | 404 | 100% |

All downstream advertising opportunities have
corresponding upstream event records.

The established relationships support integrated
bidding, delivery, engagement, and conversion
analysis without unmatched downstream opportunities.

Relationship integrity is established at the
advertising opportunity level and does not imply
consistent user identity across event datasets.

##### Final Dataset Completeness

| Dataset | Original Attributes | Fully Populated | Attributes with Missing Values | Overall Completeness |
|---|---:|---:|---:|---:|
| Bids | 21 | 14 | 7 | 86.8259% |
| Impressions | 24 | 17 | 7 | 94.9932% |
| Clicks | 24 | 18 | 6 | 95.0842% |
| Conversions | 24 | 18 | 6 | 95.1011% |

Completeness is calculated across original analytical
attributes, excluding preparation metadata.

The bidding dataset has the lowest overall
completeness, primarily due to unavailable audience
tags, anonymous URL identifiers, and user identifiers.

Overall completeness describes attribute availability
rather than analytical importance or validity.

##### Key Remaining Attribute Limitations

| Attribute | Bids | Impressions | Clicks | Conversions |
|---|---:|---:|---:|---:|
| User identifier | 56.7857% | 99.6776% | 99.9887% | 97.0297% |
| User agent | 99.9767% | 99.9806% | 99.9434% | 97.7723% |
| Audience tags | 0.0000% | 86.1602% | 90.6540% | 95.5446% |
| Domain | 80.2434% | 95.1219% | 94.6255% | 94.5545% |
| URL | 83.2943% | 98.8966% | 96.8092% | 97.5248% |
| Anonymous URL ID | 3.0480% | 0.0000% | 0.0000% | 0.0000% |

User identifier availability remains a significant
limitation within the bidding dataset.

Audience tags are entirely unavailable in bidding
records but remain available for most downstream
opportunities.

Anonymous URL identifiers have limited availability
and require assessment of their analytical relevance.

Missing values are retained for subsequent contextual
assessment rather than automatically imputed.

##### Analytical Eligibility and Coverage

| Analytical Application | Eligible Opportunities | Excluded Opportunities | Coverage |
|---|---:|---:|---:|
| Bidding activity | 53,289,330 | 0 | 100% |
| Auction win rate | 53,289,330 | 0 | 100% |
| Impression delivery | 12,190,434 | 0 | 100% |
| Click-through rate | 12,190,434 | 0 | 100% |
| Post-click conversion rate | 8,838 | 0 | 100% |
| Media cost analysis | 12,190,346 | 88 | 99.9993% |
| Cookie-level reach and frequency | 12,151,133 | 39,301 | 99.6776% |
| Device and browser analysis | 12,188,064 | 2,370 | 99.9806% |
| Audience analysis | 10,503,300 | 1,687,134 | 86.1602% |
| Domain-level analysis | 11,595,770 | 594,664 | 95.1219% |
| Impression-to-click latency | 8,108 | 730 | 91.7402% |
| Impression-to-conversion latency | 391 | 13 | 96.7822% |

Eligibility is assessed independently for each
analytical application.

All prepared opportunities remain eligible for
applicable core bidding, delivery, and engagement
metrics.

Media cost calculations require available
nonnegative paying prices.

Cookie-level reach and frequency calculations
require available user identifiers.

Contextual analytical coverage reflects current
attribute availability and remains subject to
subsequent validity and standardization assessment.

##### Temporal and Reconstruction Limitations

| Quality Limitation | Affected Opportunities | Analytical Treatment |
|---|---:|---|
| Reconstructed impression timestamps | 87 | Exclude from impression-based latency |
| Impression-to-click temporal inconsistencies | 643 | Exclude from impression-to-click latency |
| Impression-to-conversion temporal inconsistencies | 0 | No additional temporal exclusions |

Impression-to-click latency analysis excludes
87 reconstructed impression timestamps and
643 original temporal inconsistencies.

Impression-to-conversion latency analysis excludes
13 reconstructed impression timestamps associated
with conversion opportunities.

Original timestamps are preserved without
unsupported corrections.

These limitations do not require exclusion from
delivery, engagement, or applicable media cost
calculations.

##### Remaining Data Preparation Priorities

The following areas will be addressed in the standardization stage:

- Assessment of supported user identifier recovery.
- User agent recovery and contextual consistency.
- Device and browser attribute standardization.
- Geographic identifier validation and standardization.
- Audience tag interpretation and standardization.
- Analytical attribute selection and enrichment.

Unresolved user attribution and unavailable paying
prices must not be replaced with unsupported values.

##### Conclusion

The final data quality assessment establishes
a consistent and documented foundation for
subsequent contextual standardization and
analytical modeling.

The prepared datasets provide:

- A consistent advertising opportunity grain.
- Complete downstream event relationship coverage.
- Preserved distinct advertising opportunities.
- Near-complete media cost coverage.
- Explicit reconstruction and consolidation provenance.
- Documented analytical eligibility and limitations.

All validation checks passed.

The prepared event datasets are ready for export
and subsequent processing in the standardization stage.

---

### 9. Quality Stage Summary


The completed preparation establishes consistent event grain, supported conflict resolution and traceable event relationships.

### Data Preparation Workflow

```mermaid
flowchart TD
    A[Original Processed Datasets] --> B[Source Registration]
    B --> C[Initial Data Quality Assessment]
    C --> D[Missing-Value and Type Standardization]
    D --> E[Cross-Event Relationship Assessment]
    E --> F[Missing Impression Reconstruction]
    F --> G[Downstream Event Consolidation]
    G --> H[Final Data Quality Assessment]
    H --> I[Temporary Prepared Tables]
    I --> J[Attribute Standardization]
```

### Key Achievements

| Assessment | Final Outcome |
|---|---:|
| Prepared event datasets | 4 |
| Retained reference datasets | 3 |
| Original event records | 65,536,889 |
| Reconstructed impression opportunities | 87 |
| Additional records consolidated | 47,970 |
| Final event records | 65,489,006 |
| Repeated identifiers within event datasets | 0 |
| Missing opportunity identifiers | 0 |
| Cross-event relationship coverage | 100% |
| Paying price coverage | 99.9993% |

The final record count represents the combined
event populations rather than globally distinct
advertising opportunities.

---

##### Key Remaining Attribute Limitations

User identifier availability remains a significant
limitation within the bidding dataset.

Audience tags are entirely unavailable in bidding
records but remain available for most downstream
opportunities.

Anonymous URL identifiers have limited availability
and require assessment of their analytical relevance.

Missing values are retained for subsequent contextual
assessment rather than automatically imputed.



##### Temporal and Reconstruction Limitations

| Quality Limitation | Affected Opportunities | Analytical Treatment |
|---|---:|---|
| Reconstructed impression timestamps | 87 | Exclude from impression-based latency |
| Impression-to-click temporal inconsistencies | 643 | Exclude from impression-to-click latency |
| Impression-to-conversion temporal inconsistencies | 0 | No additional temporal exclusions |

Impression-to-click latency analysis excludes
87 reconstructed impression timestamps and
643 original temporal inconsistencies.

Impression-to-conversion latency analysis excludes
13 reconstructed impression timestamps associated
with conversion opportunities.

Original timestamps are preserved without
unsupported corrections.

These limitations do not require exclusion from
delivery, engagement, or applicable media cost
calculations.

---

## 10. Prepared Dataset Handoff and Structural Assessment

The validated event populations from Section 9 are materialized
as disk-backed DuckDB tables before replacing the original event
views. This avoids circular view dependencies and preserves the
prepared schemas and grain without writing `_prepared.parquet`
files. DuckDB may spill to disk under the configured memory limit.

The prepared datasets are subsequently registered and assessed
to establish their structural characteristics before proceeding
with attribute-level assessment and standardization.

---

### 10.2 Prepared Dataset Registration and Structural Assessment

The prepared event tables are materialized in DuckDB before replacing the original views, avoiding circular dependencies. Structural reconciliation verifies the prepared schema and population before contextual recovery. The disk-backed handoff replaces the earlier intermediate-file approach; final Parquet exports occur in Section 19.

---

### Summary and Analytical Implications


All seven input datasets have been successfully
registered as DuckDB views without materializing
the complete datasets in memory.

#### Input Dataset Overview

| Dataset | Records | Attributes |
|---|---:|---:|
| Bids | 53,289,330 | 21 |
| Impressions | 12,190,434 | 33 |
| Clicks | 8,838 | 26 |
| Conversions | 404 | 25 |
| **Total event datasets** | **65,489,006** | **105** |
| City | 362 | 2 |
| Region | 35 | 2 |
| User profile tags | 44 | 2 |
| **Total reference datasets** | **441** | **6** |
| **Overall total** | **65,489,447** | **111** |

The prepared event populations are temporary DuckDB tables; no intermediate Parquet storage is required.

#### Structural Compatibility

The four event datasets share 21 common attributes,
providing a consistent structural foundation for
cross-event contextual attribute assessment.

| Dataset | Common Attributes | Additional Shared Attributes | Dataset-Specific Attributes |
|---|---:|---:|---:|
| Bids | 21 | 0 | 0 |
| Impressions | 21 | 3 | 9 |
| Clicks | 21 | 3 | 2 |
| Conversions | 21 | 3 | 1 |

The three additional shared attributes available
in downstream event datasets are:

- Event log type (`log_type`).
- Paying price (`paying_price`).
- Landing page identifier (`landing_page_url`).

All common event attributes have consistent
data types across the four event datasets.

#### Analytical Data Types

| Attribute Category | Data Type | Analytical Purpose |
|---|---|---|
| Identifiers and contextual attributes | VARCHAR | Relationships and contextual analysis |
| Event timestamps | TIMESTAMP | Temporal analysis |
| Pricing attributes | DECIMAL(18,6) | Financial precision |
| Placement dimensions | INTEGER | Inventory classification |
| Event record counts | BIGINT | Event multiplicity assessment |
| Quality indicators | BOOLEAN | Analytical eligibility |
| Transformation methods | VARCHAR | Data provenance |

#### Preservation of Data Quality Metadata

The reconstruction and consolidation metadata
introduced in the preparation sections of this notebook remain available.

| Dataset | Metadata Attributes | Purpose |
|---|---:|---|
| Impressions | 9 | Reconstruction, consolidation, attribution, pricing, and temporal quality |
| Clicks | 2 | Record selection and original click multiplicity |
| Conversions | 1 | Attribution resolution |

These attributes will support evidence-based
transformation decisions and prevent unsupported
recovery of previously unresolved information.

#### Analytical Implications

The registered datasets provide a consistent
foundation for subsequent investigations:

- Shared contextual attributes support cross-event
  comparisons and evidence-based recovery assessment.
- Consistent data types eliminate the need for
  additional general type conversion.
- Preserved quality metadata supports informed
  attribute recovery and analytical eligibility.
- Reference datasets support geographic and
  audience attribute standardization.
- DuckDB views enable memory-efficient processing
  without unnecessary dataset duplication.

Structural compatibility does not establish
cross-event attribute agreement or recovery
eligibility. These properties will be assessed
during subsequent investigations.

All structural readiness checks passed successfully.

Execution timing is reported by the preceding cell.

---

## 11. Contextual Attribute Assessment and Recovery

### 11.1 User Identifier Assessment

---

### Summary and Analytical Implications


#### User Identifier Availability

User identifier completeness varies substantially
across the prepared event datasets.

| Dataset | Missing Identifiers | Completeness (%) |
|---|---:|---:|
| Bids | 23,028,624 | 56.7857 |
| Impressions | 39,301 | 99.6776 |
| Clicks | 1 | 99.9887 |
| Conversions | 12 | 97.0297 |

The bidding dataset represents the primary
opportunity for potential identifier recovery.

Downstream event datasets already demonstrate
high identifier completeness.

#### Cross-Event Identifier Reliability

| Event Relationship | Comparable Opportunities | Agreement (%) |
|---|---:|---:|
| Bids → Impressions | 8,712,972 | 81.9869 |
| Bids → Clicks | 5,132 | 75.9938 |
| Bids → Conversions | 212 | 73.1132 |
| Impressions → Clicks | 8,832 | 87.8057 |
| Impressions → Conversions | 391 | 79.7954 |
| Clicks → Conversions | 392 | 100.0000 |

Cross-event comparisons demonstrate that a shared
advertising opportunity identifier does not
necessarily establish a shared user identifier.

Bidding and impression identifiers disagree across
1,569,480 comparable advertising opportunities.

Consequently, identifier availability alone is
insufficient to establish recovery reliability.

Complete agreement between populated click and
conversion identifiers should be interpreted in
the context of the smaller comparable population
and preceding attribution resolution methodology.

#### Previously Unresolved Attribution

All missing downstream identifiers originate
from unresolved attribution established during
the preparation sections of this notebook.

| Dataset | Unresolved Identifiers |
|---|---:|
| Impressions | 39,301 |
| Clicks | 1 |
| Conversions | 12 |
| **Total** | **39,314** |

These identifiers represent unresolved information
rather than ordinary missing source values.

Previously established attribution decisions
will therefore be preserved.

#### Bidding Identifier Recovery Potential

| Reference Evidence | Missing Bidding Identifiers | Share (%) |
|---|---:|---:|
| No available identifier | 19,590,460 | 85.0700 |
| Single reference event | 3,434,461 | 14.9139 |
| Consistent multiple reference events | 2,958 | 0.0128 |
| Conflicting reference identifiers | 745 | 0.0032 |
| **Total** | **23,028,624** | **100.0000** |

Approximately 14.93% of missing bidding identifiers
have at least one available cross-event reference.

Impressions provide the largest potential
reference population, covering 3,438,161 missing
bidding identifiers.

However, the observed disagreement between
bidding and impression identifiers requires
additional assessment before recovery rules
can be established.

#### Analytical Decisions

- Preserve all populated user identifiers.
- Preserve previously unresolved downstream
  user attribution.
- Do not recover identifiers from conflicting
  reference evidence.
- Further assess bidding identifier recovery
  using impression context.
- Distinguish observed and recovered identifiers
  if supported recovery is subsequently applied.
- Preserve NULL values where reliable recovery
  cannot be established.

#### Business Implications

Incomplete or incorrectly recovered user
identifiers may affect cookie-level reach,
exposure frequency, and audience analysis.

Increasing identifier completeness should not
come at the expense of attribution reliability.

The high completeness of impression identifiers
provides a strong foundation for delivery-based
reach and frequency analysis without requiring
unsupported bidding identifier recovery.

All assessment checks passed successfully.

No user identifiers were modified during
this investigation.

---

### 11.2 Bidding User Identifier Recovery Assessment

---

#### Summary and Analytical Findings


##### Exchange-Level Identifier Agreement

| Exchange | Comparable Identifiers | Matching Identifiers | Conflicting Identifiers | Agreement (%) | Potential Recovery Records |
|---|---:|---:|---:|---:|---:|
| 1 | 2,694,181 | 2,254,863 | 439,318 | 83.6938 | 1,113,113 |
| 2 | 2,776,101 | 2,734,354 | 41,747 | 98.4962 | 1,175,373 |
| 3 | 3,242,655 | 2,154,257 | 1,088,398 | 66.4350 | 1,149,623 |

User identifier consistency varies substantially
across advertising exchanges.

Exchange 2 demonstrates the highest observed
agreement and represents a promising candidate
for selective identifier recovery.

##### Exchange-Specific User Agent Characteristics

| Exchange | Dominant UA Relationship | Records | Median Bid UA Length | Median Impression UA Length |
|---|---|---:|---:|---:|
| 1 | Other difference | 3,672,063 | 99 | 99 |
| 2 | Impression UA is shorter prefix | 3,948,950 | 119 | 99 |
| 3 | Exact match | 4,388,902 | 99 | 99 |

The user agent comparison reveals distinct
exchange-specific string representation patterns.

Representative samples provide evidence of
capitalization differences, additional trailing
metadata, potential truncation, and genuinely
different browser information.

##### Observed User Agent Difference Patterns

| Difference Pattern | Observed Example | Analytical Implication |
|---|---|---|
| Capitalization | mozilla vs Mozilla | Potential case normalization |
| Additional trailing metadata | ,gzip(gfe),gzip(gfe) | Potential metadata removal |
| Partial string truncation | Incomplete .NET CLR version | Potential recovery of the longer UA |
| Additional browser information | QIHU 360EE suffix | Preserve potentially meaningful browser information |
| Different browser information | Chrome vs Firefox | Avoid unsupported UA replacement |

For Exchange 1, representative samples demonstrate
that some apparent user agent differences are
associated with capitalization.

For Exchange 2, representative samples reveal
additional trailing metadata in bidding user agents.

The observed suffix contains 20 characters,
corresponding to the median length difference
between bidding and impression user agents.

Further assessment is required to determine
the prevalence of these specific patterns.

##### Contextual Evidence and Recovery Scenarios

| Recovery Scenario | Comparable Identifiers | Conflicting Identifiers | Agreement (%) | Potential Recovery Records |
|---|---:|---:|---:|---:|
| Available observed impression identifier | 8,712,937 | 1,569,463 | 81.9870 | 3,438,109 |
| Matching IP address | 8,712,937 | 1,569,463 | 81.9870 | 3,437,515 |
| Matching IP and exact UA | 3,316,258 | 1,099,107 | 66.8570 | 1,184,166 |
| Matching IP and prefix UA | 2,789,022 | 44,064 | 98.4201 | 1,182,957 |
| Matching IP and exact or prefix UA | 6,105,280 | 1,143,171 | 81.2757 | 2,367,123 |

Accounting for prefix-based user agent agreement
identifies a substantial additional population
of potential recovery records.

However, aggregate agreement rates are influenced
by the exchange composition of each population.

Prefix agreement alone should not be interpreted
as evidence of identical user identity.

##### Exchange-Specific Recovery Potential

The following assessment considers records with
matching IP addresses and exact or prefix-based
user agent agreement.

| Exchange | Comparable Identifiers | Conflicting Identifiers | Agreement (%) | Potential Recovery Records |
|---|---:|---:|---:|---:|
| 1 | 90,113 | 14,443 | 83.9723 | 44,561 |
| 2 | 2,774,684 | 41,705 | 98.4969 | 1,173,677 |
| 3 | 3,240,483 | 1,087,023 | 66.4549 | 1,148,885 |

Exchange 2 provides the strongest observed
identifier consistency across a substantial
comparison population.

##### Potential Identifier Coverage

| Recovery Scenario | Potential Recovery Records | Projected Populated Identifiers | Remaining Missing Identifiers |
|---|---:|---:|---:|
| Available observed impression identifier | 3,438,109 | 33,698,815 | 19,590,515 |
| Matching IP address | 3,437,515 | 33,698,221 | 19,591,109 |
| Matching IP and exact UA | 1,184,166 | 31,444,872 | 21,844,458 |
| Matching IP and prefix UA | 1,182,957 | 31,443,663 | 21,845,667 |
| Matching IP and exact or prefix UA | 2,367,123 | 32,627,829 | 20,661,501 |

The projected identifier counts represent
hypothetical recovery scenarios rather than
confirmed imputation results.

##### Analytical Decisions and Next Steps

- Preserve all existing populated user identifiers.
- Investigate Exchange 2 as the primary candidate
  for selective identifier recovery.
- Assess advertiser-specific and temporal
  consistency of identifier agreement.
- Account for differences between comparable
  and potential recovery populations.
- Investigate capitalization and trailing metadata
  during subsequent user agent standardization.
- Preserve previously unresolved user attribution.

Final recovery decisions will be established
following the exchange-specific assessment.

All assessment checks passed successfully.

No source identifiers were modified.

---

#### Summary and Analytical Findings


Exchange 2 demonstrates consistently high user identifier
agreement across advertisers and observation dates.

Agreement ranges from 98.17% to 99.24% across advertisers
and from 98.34% to 98.67% across observation dates.

Advertiser 3476 demonstrates the highest agreement but
has no missing identifiers eligible for recovery.
The recovery-weighted assessment accounts for this
difference in population composition.

#### Selected Recovery Scenario

| Metric | Result |
|---|---:|
| Comparable Identifiers | 2,774,684 |
| Matching Identifiers | 2,732,979 |
| Conflicting Identifiers | 41,705 |
| Observed Agreement | 98.50% |
| Recovery-Weighted Agreement | 98.26% |
| Potential Recovery Records | 1,173,677 |

#### Projected Identifier Availability

| Identifier Status | Before Recovery | After Recovery |
|---|---:|---:|
| Original Identifiers | 30,260,706 | 30,260,706 |
| Inferred Identifiers | 0 | 1,173,677 |
| Total Populated Identifiers | 30,260,706 | 31,434,383 |
| Missing Identifiers | 23,028,624 | 21,854,947 |
| Total Bidding Records | 53,289,330 | 53,289,330 |

#### Analytical Decision

Selective bidding identifier recovery is supported
for Exchange 2 under the following conditions:

- The bidding user identifier is missing.
- A corresponding observed impression has a populated
  and resolved user identifier.
- IP addresses match.
- User agents match exactly or have an exact prefix
  relationship.

All original identifiers will be preserved.
Recovered identifiers will be explicitly flagged
as inferred.

Missing identifiers that do not satisfy the recovery
conditions will remain NULL.

#### Analytical Limitation

Recovery-weighted agreement is an observational
estimate rather than verified recovery accuracy.

Inferred identifiers should be distinguishable from
original identifiers in subsequent user-level analyses.

All assessment checks passed successfully.
No source identifiers were modified.

---

### 11.3 Exchange-Specific User Identifier Recovery Assessment

#### Objective

Evaluate the reliability of selective bidding user
identifier recovery for the exchange with the highest
observed identifier agreement identified in Section 11.2.

#### Investigation Scope

| Assessment | Purpose |
|---|---|
| Advertiser-level agreement | Assess consistency across advertisers |
| Temporal agreement | Assess stability across observation dates |
| Contextual evidence | Evaluate matching IP and exact or prefix UA conditions |
| Population comparability | Identify differences between comparable and recovery populations |
| Recovery-weighted agreement | Adjust observed agreement for advertiser composition |
| Recovery potential | Quantify eligible records and remaining missing identifiers |

Advertiser-specific agreement rates are weighted by
the number of potential recovery records to account
for differences in advertiser composition.

The assessment will determine whether selective
identifier recovery is analytically justified.

No source identifiers are modified.

---

### 11.4 User Identifier Recovery and Final Treatment

---

#### Summary and Analytical Findings


Selective user identifier recovery was successfully
implemented for the eligible bidding records
identified in Section 11.3.

A total of 1,173,677 missing bidding identifiers
were recovered without modifying existing
populated identifiers or changing event counts.

#### Final User Identifier Availability

| Dataset | Original Identifiers | Inferred Identifiers | Missing Identifiers |
|---|---:|---:|---:|
| Bids | 30,260,706 | 1,173,677 | 21,854,947 |
| Impressions | 12,151,133 | 0 | 39,301 |
| Clicks | 8,837 | 0 | 1 |
| Conversions | 392 | 0 | 12 |

Original identifiers refer to populated identifiers
in the prepared input datasets. Inferred identifiers
refer specifically to recovery performed in this section.

#### Final Treatment

- Preserve all existing populated identifiers.
- Retain recovered bidding identifiers with the
  `user_id_imputed` provenance flag.
- Preserve remaining missing identifiers as NULL.
- Preserve previously unresolved downstream attribution.
- Retain all event records.

#### Analytical Implications

The recovered identifiers expand the population
available for bidding-level audience analysis.

The provenance flag supports separate analysis
of original and inferred identifiers, including
sensitivity assessments for cookie-level reach
and frequency metrics.

Recovered identifiers represent inferred rather
than independently verified user identities.

All validation checks passed successfully.

---

## 12. User Agent Standardization

User agent information supports device, browser,
and operating system classification for subsequent
advertising performance analysis.

Section 11 identified exchange-specific differences
in user agent representation, including capitalization,
additional trailing metadata, and potential truncation.

The objective of this section is to standardize
user agent information while preserving meaningful
device and browser characteristics.

### 12.1 User Agent Profiling and Standardization Assessment

| Assessment | Purpose |
|---|---|
| Availability and distinct values | Assess user agent completeness and diversity |
| Case-insensitive agreement | Identify capitalization-related differences |
| Trailing metadata | Assess the prevalence of additional compression-related suffixes |
| String length and truncation | Identify potentially incomplete user agent strings |
| Cross-event consistency | Assess whether related events provide reliable recovery evidence |

Standardization rules will be established based on
observed patterns rather than assumed string formats.

Meaningful browser and device information will be
preserved, and unsupported user agent replacement
will be avoided.

---

#### Summary and Analytical Findings


User agent availability is high across all event datasets.

| Dataset | Populated User Agents | Missing User Agents | Distinct User Agents |
|---|---:|---:|---:|
| Bids | 53,276,931 | 12,399 | 1,096,316 |
| Impressions | 12,188,064 | 2,370 | 459,596 |
| Clicks | 8,833 | 5 | 2,441 |
| Conversions | 395 | 9 | 195 |

#### User Agent Representation Differences

| Relationship | Records |
|---|---:|
| Original exact match | 4,501,820 |
| Trailing metadata difference | 3,952,952 |
| Case or whitespace difference | 3,108,630 |
| Bidding UA is shorter prefix | 619,146 |
| Impression UA is shorter prefix | 19 |
| Other difference | 5,147 |

Case normalization and removal of trailing
compression-related metadata increase the number
of equivalent bidding and impression user agent
pairs to 11,563,402.

The observed differences are predominantly
exchange-specific.

Exchange 1 demonstrates capitalization differences
and potentially truncated bidding user agents.

Exchange 2 demonstrates systematic inclusion of
trailing compression-related metadata in bidding
user agents, affecting 13,145,856 records.

Exchange 3 demonstrates predominantly exact
user agent agreement.

#### Proposed Standardization Rules

| Rule | Treatment |
|---|---|
| Capitalization | Convert to lowercase |
| Whitespace | Remove leading and trailing whitespace |
| Compression-related metadata | Remove repeated trailing gzip(gfe) suffixes |
| Truncated user agents | Assess systematic length restrictions |
| Conflicting user agents | Preserve event-specific information |
| Missing user agents | Assess available reference evidence |

Original source values will remain unchanged.

Further investigation will focus on potentially
truncated bidding user agents and selective
recovery of missing values.

All assessment checks passed successfully.

---

#### Proposed Standardization Rules

| Rule | Treatment |
|---|---|
| Capitalization | Convert to lowercase |
| Whitespace | Remove leading and trailing whitespace |
| Compression-related metadata | Remove repeated trailing gzip(gfe) suffixes |
| Truncated user agents | Assess systematic length restrictions |
| Conflicting user agents | Preserve event-specific information |
| Missing user agents | Assess available reference evidence |

Original source values will remain unchanged.

Further investigation will focus on potentially
truncated bidding user agents and selective
recovery of missing values.

---

### 12.2 User Agent Truncation and Recovery Assessment

---

#### Summary and Analytical Findings


The user agent length assessment reveals a systematic
truncation pattern in Exchange 1 bidding records.

| Shorter UA Length | Records | Matching IP and User ID |
|---|---:|---:|
| 128 | 540,270 | 283,171 |
| 127 | 78,378 | 42,345 |
| Other | 27 | 17 |
| **Total** | **618,675** | **325,533** |

The concentration of shorter user agents at 127
and 128 characters strongly suggests a systematic
128-character length restriction.

Representative samples demonstrate incomplete
browser and software information, including
partially recorded version numbers.

Exchange 3 exhibits additional browser-specific
information rather than a comparable systematic
length restriction.

#### Selected Recovery Rules

| Treatment | Potential Recovery Records |
|---|---:|
| Extend truncated bidding UAs in Exchange 1 | 325,516 |
| Recover missing bidding UAs | 24 |
| Recover missing impression UAs | 140 |
| Recover missing click UAs | 1 |
| **Total** | **325,681** |

Truncated user agent recovery requires:

- Exchange 1 bidding records.
- Normalized UA length of 127 or 128 characters.
- An exact prefix relationship with the longer
  observed impression user agent.
- Matching IP addresses.
- Matching original user identifiers.

Missing user agent recovery requires an available
reference value, matching IP addresses and matching
original user identifiers.

Inferred bidding user identifiers are not used
as independent recovery evidence.

#### Final Treatment

- Standardize capitalization and whitespace.
- Remove identified trailing compression metadata.
- Extend systematically truncated user agents
  where sufficient contextual evidence exists.
- Recover missing user agents selectively.
- Preserve conflicting event-specific information.
- Flag recovered and extended user agents.
- Preserve unsupported missing values as NULL.

Recovered user agents remain inferred values
rather than independently verified device information.

All assessment checks passed successfully.
No source values were modified.

---

### 12.3 User Agent Standardization and Recovery Implementation

---

#### Summary and Analytical Findings


User agent standardization and selective recovery
were successfully implemented across all four
event datasets.

#### User Agent Normalization

| Metric | Distinct User Agents |
|---|---:|
| Original strings | 1,290,420 |
| Normalized strings | 981,097 |
| Reduction in distinct strings | 309,323 |

Normalization removes representation differences
associated with capitalization, whitespace and
trailing compression-related metadata while
preserving meaningful browser and device information.

#### User Agent Recovery

| Dataset | Extended UAs | Recovered Missing UAs |
|---|---:|---:|
| Bids | 325,516 | 24 |
| Impressions | 0 | 140 |
| Clicks | 0 | 1 |
| Conversions | 0 | 0 |
| **Total** | **325,516** | **165** |

All recovered values are supported by matching
original user identifiers and IP addresses.

#### Final User Agent Availability

| Dataset | Populated User Agents | Remaining Missing | Distinct User Agents |
|---|---:|---:|---:|
| Bids | 53,276,955 | 12,375 | 928,980 |
| Impressions | 12,188,204 | 2,230 | 458,980 |
| Clicks | 8,834 | 4 | 2,441 |
| Conversions | 395 | 9 | 195 |

#### Implementation and Analytical Implications

A shared normalization lookup was created to
process distinct user agent strings rather than
repeatedly transform individual event records.

Standardized event views preserve the original
event grain and previously completed user
identifier recovery.

The user_agent_imputed flag distinguishes inferred
user agents from standard normalization.

Unsupported missing values remain NULL, and
conflicting event-specific information is preserved.

The standardized user agents provide the foundation
for subsequent device, browser and operating system
classification.

All validation checks passed successfully.

---

## 13. IP Address Assessment and Standardization

IP addresses provide supporting contextual evidence
for cross-event consistency assessment and selective
attribute recovery.

The objective of this section is to assess IP address
availability and reliability across event datasets
and determine whether additional standardization
or recovery is justified.

### 13.1 IP Address Profiling and Recovery Assessment

| Assessment | Analytical Purpose |
|---|---|
| Availability | Identify missing IP addresses |
| Format and structure | Assess representation consistency |
| Cross-event agreement | Evaluate IP address reliability across related events |
| Recovery evidence | Identify supported recovery opportunities |

IP addresses will not be treated as unique user
identifiers or included as a reporting dimension.

Original IP addresses will be preserved unless
sufficient evidence supports standardization
or recovery.

---

#### Summary and Analytical Findings


All populated IP addresses follow a consistent masked
format, such as `1.0.147.*`.

| Dataset | Populated IP Addresses | Missing IP Addresses |
|---|---:|---:|
| Bids | 53,287,100 | 2,230 |
| Impressions | 12,190,434 | 0 |
| Clicks | 8,838 | 0 |
| Conversions | 404 | 0 |

All comparable cross-event IP addresses demonstrate
100% agreement, with no observed conflicts.

#### Recovery Assessment

| Recovery Evidence | Bidding Records |
|---|---:|
| Missing IP addresses | 2,230 |
| Available observed impression IP | 594 |
| Matching normalized user agents | 594 |
| Matching original user identifiers | 0 |
| No available reference IP | 1,636 |

Given the complete observed cross-event IP agreement,
matching bid IDs and normalized user agents provide
sufficient contextual evidence for selective recovery.

The original user identifier requirement is therefore
relaxed specifically for IP address recovery.

#### Selected Treatment

- Recover 594 missing bidding IP addresses.
- Retain 1,636 unsupported missing values as NULL.
- Preserve the original masked IP format.
- Flag recovered IP addresses as inferred.
- Exclude IP addresses from reporting dimensions.

Masked IP addresses represent network-level context
rather than unique user identity.

No additional format standardization is required.

All assessment checks passed successfully.

---

### 13.2 IP Address Recovery Implementation

---

#### Summary and Analytical Findings


Missing bidding IP addresses were selectively
recovered using observed impression records with
matching bid IDs and normalized user agents.

| Dataset | Final Populated IPs | Recovered IPs | Remaining Missing |
|---|---:|---:|---:|
| Bids | 53,287,694 | 594 | 1,636 |
| Impressions | 12,190,434 | 0 | 0 |
| Clicks | 8,838 | 0 | 0 |
| Conversions | 404 | 0 | 0 |

The original masked IP address format was preserved.
No additional format standardization was required.

Recovered IP addresses are identified by the
`ip_imputed` flag and represent inferred contextual
information rather than independently verified
network information.

Unsupported missing values remain NULL.

Previously completed user identifier and user agent
standardization is preserved.

All validation checks passed successfully.

---

## 14. Device and Client Technology Classification
Use the V3 hybrid methodology after user-agent recovery. The standard parser handles native recognition; targeted signatures support regional browsers and legacy clients. Normalized keys remain the join contract. Original-case variants are parsed separately and reconciled conservatively. Coverage is not accuracy.

---

### 14.1 Recovered User Agent Population

---

### Population preparation results
Current outputs report event frequencies and original-case candidates. The prior extensive indicator assessment is replaced by the shared population and variant review.

---

### 14.2 Hybrid device, browser and client classification
Parse each distinct cleaned original-case candidate. Apply targeted regional and client rules, correct contradictory Android desktop labels, and recognize embedded iOS signatures. Conflicting known variant labels are left unresolved rather than arbitrarily selected. Retain the existing reporting taxonomy and validate event-weighted coverage.

---

### Classification results
Current outputs report variant disagreements, rule usage, distributions, coverage and validation. The V3 benchmark supported this approach on a sample; full-population accuracy and runtime remain to be evaluated.

---

### 14.3 Final Shared User Agent Lookup

Finalize the shared user agent lookup containing the
derived technology attributes.

| Attribute | Description |
|---|---|
| user_agent | Standardized user agent string |
| device_type | Inferred device category |
| browser_family | Identified browser family |
| client_type | Inferred client category |

The lookup maintains one record per distinct populated
standardized user agent and provides consistent technology
classification across all event datasets.

Missing user agents receive Unknown classifications
when the lookup is applied to event records.

The finalized lookup will support subsequent data
standardization and dimensional modeling.

---

#### Hybrid classification interpretation

The current implementation classifies original-case user-agent variants using the parser and targeted corrections, then resolves classifications at the normalized-key level. Conflicting known variant classifications remain Unknown rather than selecting an unsupported label. Device, browser and client coverage are distinct; Not Applicable is reserved for supported non-browser client types. Coverage and agreement are not independently measured accuracy. The current execution tables quantify classification and reconciliation.

---

#### Summary and Analytical Findings


The shared user agent technology lookup was finalized
and applied consistently across all four event datasets.

| Lookup Characteristic | Count |
|---|---:|
| Distinct Standardized User Agents | 963,716 |
| Device Categories | 5 |
| Browser Categories | 13 |
| Client Categories | 5 |
| Lookup Attributes | 4 |

The shared lookup provides a consistent classification
framework without requiring repeated interpretation
of user agent strings across event datasets.

All original event attributes, recovery flags and
event populations were preserved.

The three derived technology attributes are available
for subsequent dimensional modeling and advertising
performance analysis.

Missing user agents retain Unknown classifications.

All standardization checks passed successfully.

---

## 15. Geography Standardization

Establish consistent geographical reporting attributes
across all event datasets using the available region
and city reference datasets.

The standardization process addresses reference
coverage, geographical consistency, missing identifiers
and differences in geographical granularity.

The resulting shared geography lookup and mapping
will support regional and city-level analysis of
advertising delivery, bidding efficiency, media costs
and audience engagement.

### 15.1 Geography Attribute Assessment

Assess geographical identifiers across all event
datasets and evaluate their relationships with the
available reference datasets.

| Assessment Area | Objective |
|---|---|
| Attribute Completeness | Identify missing region and city identifiers |
| Reference Integrity | Assess reference identifiers and geographical names |
| Reference Coverage | Identify matched and unmatched geographical codes |
| Geographical Hierarchy | Assess region-city relationships and granularity |
| Cross-Event Consistency | Evaluate geographical agreement across related events |

The assessment establishes the evidence required
for geographical recovery, standardization and
hierarchical reporting.

Unmatched city identifiers do not necessarily indicate
invalid geographical information, as they may represent
region-level identification or incomplete reference data.

---

#### Summary and Analytical Findings


Both geographical reference datasets contain unique
identifiers and complete geographical names.

| Reference Dataset | Records |
|---|---:|
| Region | 35 |
| City | 362 |

#### Geographical Combination Assessment

| Geographical Combination | Distinct Combinations | Event Records |
|---|---:|---:|
| Region and city references matched | 333 | 57,017,380 |
| Region and city codes identical | 33 | 8,278,459 |
| Known region, unmatched city | 4 | 190,937 |
| Unresolved geography | 1 | 2,230 |
| **Total** | **371** | **65,489,006** |

Unmatched city identifiers do not necessarily represent
invalid geographical information. Identical region and
city codes may indicate region-level identification
or municipality-level geography.

No matched city identifiers were associated with
multiple known regions.

#### Cross-Event Consistency

Geographical identifiers demonstrated strong consistency
across related event records.

The only discrepancies were identified between bids
and observed impressions, affecting 594 opportunities
for both region and city identifiers.

The unresolved geographical population consists of
2,230 bid records with region and city codes of -1.

#### Analytical Decisions

- Preserve valid geographical information at the
  highest supported level of specificity.
- Assess recovery opportunities for unresolved bid
  geography using related observed impressions.
- Distinguish municipalities and special administrative
  regions from region-only geographical identification.
- Preserve Unknown geography where recovery is unsupported.

All geographical assessment checks passed successfully.

---

### 15.2 Geography Recovery and Standardization

Evaluate supported geographical recovery opportunities
and establish consistent geographical reporting rules.

| Standardization Area | Objective |
|---|---|
| Unresolved Bid Geography | Evaluate recovery using related observed impressions |
| Identical Region and City Codes | Determine appropriate geographical granularity |
| Unmatched City Identifiers | Preserve valid regional information |
| Unknown Geography | Retain unresolved geographical classifications |

Previously established IP address recovery evidence
will be evaluated for applicability to geographical
recovery.

Geographical identifiers will not be inferred beyond
the level supported by available evidence.

Original event populations will be preserved.

---

#### Summary and Analytical Findings


Previously established IP recovery evidence supported
the recovery of geographical information for 590
bid records.

| Geographical Recovery | Records |
|---|---:|
| Originally Unresolved | 2,230 |
| Recovered Geography | 590 |
| Remaining Unresolved | 1,640 |

Recovered geographical identifiers were obtained
from related observed impressions and identified
using the geography_imputed flag.

#### Unmatched City Identifiers

Four city identifiers remain absent from the city
reference dataset despite having valid regional
identification.

| Region | Unmatched City ID | Event Records |
|---|---:|---:|
| Hubei | 397 | 118,479 |
| Xinjiang | 399 | 65,953 |
| Hainan | 398 | 5,332 |
| Henan | 396 | 1,174 |
| **Total** | | **190,938** |

These combinations will retain regional information
without unsupported city-level attribution.

The remaining unresolved geographical records
will be classified as Unknown.

All original event populations were preserved,
and all recovery checks passed successfully.

---

### 15.3 Final Geography Lookup

Construct a shared geographical lookup and mapping
to support consistent geographical reporting across
all event datasets.

| Geographical Level | Definition |
|---|---|
| City | Identified city or city-level administrative area |
| Region Only | Identified region without resolved city information |
| Unknown | Unavailable geographical information |

The final lookup will include standardized region
and city names, consistent capitalization,
geographical identifiers and geographical levels.

A shared mapping will associate each source
region-city combination with its standardized
geographical identifier.

The resulting lookup and mapping will be retained
for subsequent dimensional modeling.

---

### 15.3 Summary — Final Geography Lookup


A shared geographical lookup and mapping were created to support
consistent geographical analysis across all event datasets.

#### Final Geographical Hierarchy

| Geographical Level | Lookup Records | Description |
|---|---:|---|
| City | 339 | Identified cities, municipalities and special administrative regions |
| Region Only | 26 | Known regions without identifiable cities |
| Unknown | 1 | Unavailable or unresolved geographical information |
| **Total** | **366** | **Unique geographical reporting categories** |

The 371 distinct source region-city combinations were mapped
to 366 standardized geographical keys.

#### Geographical Standardization Decisions

- Standardized geographical names using Title Case.
- Classified Beijing, Chongqing, Shanghai and Tianjin
  as city-level municipalities.
- Standardized Xianggang and Aomen as Hong Kong and Macau,
  respectively, and classified both as city-level areas.
- Consolidated unmatched city identifiers into their
  corresponding regional categories.
- Reserved geography_id = 0 for Unknown geography.

| Unmatched City ID | Region | Records |
|---|---|---:|
| 397 | Hubei | 118,479 |
| 399 | Xinjiang | 65,953 |
| 398 | Hainan | 5,332 |
| 396 | Henan | 1,174 |
| **Total** | | **190,938** |

These records retain their supported regional information
without introducing unsupported city-level assignments.

#### Final Geographical Event Populations

| Dataset | Total Records | City | Region Only | Unknown |
|---|---:|---:|---:|---:|
| Bids | 53,289,330 | 51,295,712 | 1,311,523 | 682,095 |
| Impressions | 12,190,434 | 11,555,961 | 424,971 | 209,502 |
| Clicks | 8,838 | 8,280 | 328 | 230 |
| Conversions | 404 | 372 | 22 | 10 |
| **Total** | **65,489,006** | **62,860,325** | **1,737,844** | **891,837** |

#### Final Deliverables

| Object | Purpose |
|---|---|
| geography_lookup | Shared geographical reporting hierarchy |
| geography_key_mapping | Mapping of source region-city combinations to standardized geographical keys |
| geography_final_datasets | Event views enriched with standardized geographical keys |

#### Analytical Implications

The standardized geographical hierarchy supports consistent
regional and city-level analysis of bidding activity,
advertising delivery, media costs and audience engagement.

All event records have been assigned a valid geographical key.
Records with incomplete geographical information remain
available for aggregate analysis under their supported
regional or Unknown categories.

The lookup and mapping will be exported with the finalized
datasets for subsequent dimensional modeling.

All validation checks passed, confirming complete mapping
coverage, unique geographical keys and preservation of
event populations.

---

## 16. Inventory Attribute Assessment and Standardization

Inventory attributes describe the advertising environment in
which bidding and impression delivery occur.

This section assesses their completeness, consistency and
suitability for inventory-level performance analysis.

| Attribute | Analytical Purpose |
|---|---|
| domain | Publisher domain-level performance |
| url | Page-level inventory identification |
| anonymous_url_id | Alternative inventory identification |
| slot_id | Advertising placement identification |
| slot_width, slot_height | Advertising placement dimensions |
| slot_visibility | Placement visibility classification |
| slot_format | Advertising placement format |

### Assessment and Standardization Plan

| Section | Objective |
|---|---|
| 16.1 Inventory Attribute Assessment | Assess completeness, distinct values and cross-event consistency |
| 16.2 Inventory Attribute Standardization | Resolve supported inconsistencies and standardize inventory classifications |
| 16.3 Final Inventory Attributes and Lookups | Prepare standardized attributes and reusable reference mappings for dimensional modeling |

Standardization decisions will be based on observed data
patterns and available supporting evidence.

The resulting inventory attributes will support analysis of
bidding efficiency, advertising delivery, media costs and
engagement across comparable inventory characteristics.

---

### 16.1 Inventory Attribute Assessment

Assess inventory attributes across the four event datasets
to identify missing values, inconsistent representations
and potential standardization requirements.

The assessment focuses on:

- Attribute completeness and distinct value populations.
- Consistency of inventory attributes across related events.
- Availability of alternative inventory identifiers.
- Advertising placement dimensions, visibility and format
  distributions.

The findings will determine which attributes require
standardization, supported recovery or exclusion from
the final analytical model.

---

### 16.1 Summary — Inventory Attribute Assessment


Inventory attributes were assessed for completeness,
distinct values, placement characteristics and consistency
across related events.

#### Inventory Identifier Completeness

| Attribute | Bids | Impressions | Clicks | Conversions |
|---|---:|---:|---:|---:|
| Domain | 80.24% | 95.12% | 94.63% | 94.55% |
| URL | 83.29% | 98.90% | 96.81% | 97.52% |
| Anonymous URL ID | 3.05% | 0.00% | 0.00% | 0.00% |
| Slot ID | 100% | 100% | 100% | 100% |

Domain and URL completeness is substantially higher
in downstream events than in bidding activity.

No direct cross-event recovery candidates were identified
for either domain or URL.

However, some records contain a populated URL despite
having a missing domain.

| Dataset | Missing Domain with Available URL |
|---|---:|
| Bids | 1,625,807 |
| Impressions | 460,154 |
| Clicks | 193 |
| Conversions | 12 |

These records represent potential candidates for domain
recovery through an evidence-based URL-to-domain mapping.

Anonymous URL identifiers are available exclusively in
the bidding dataset and do not provide additional
inventory identification when URL is missing.

#### Advertising Placement Characteristics

| Attribute | Assessment |
|---|---|
| Slot ID | Fully populated |
| Slot Width | 13 distinct values across the event datasets |
| Slot Height | 7 distinct values across the event datasets |
| Placement Size | 14 distinct combinations |
| Slot Visibility | 4 distinct source codes |
| Slot Format | 3 distinct source codes |

All placement dimensions are populated and positive.

The most frequently observed placement sizes include
300 × 250, 1000 × 90, 728 × 90 and 336 × 280 pixels.

No placement dimension recovery or correction is required.

#### Cross-Event Consistency

All comparable populated inventory attributes demonstrated
100% agreement across related events.

This supports consistent inventory-level analysis across
bidding, impression, click and conversion activity.

Anonymous URL identifiers could not be compared because
they are unavailable in downstream datasets.

#### Standardization Requirements

| Attribute | Proposed Action |
|---|---|
| Domain | Assess supported URL-to-domain recovery |
| URL | Preserve original identifiers |
| Anonymous URL ID | Retain in source data; exclude from the proposed reporting model |
| Slot ID | Preserve original identifiers |
| Slot Width and Height | Preserve dimensions and derive readable placement size labels |
| Slot Visibility | Interpret and standardize source codes |
| Slot Format | Interpret and standardize source codes |

The findings support a shared inventory classification
structure for subsequent dimensional modeling.

All validation checks passed.

---

### 16.2 Inventory Attribute Standardization

Standardize inventory attributes to support consistent
inventory-level performance analysis.

| Task | Objective |
|---|---|
| URL-to-domain mapping assessment | Determine whether missing domains can be reliably recovered |
| Placement size standardization | Create readable placement size labels |
| Visibility classification | Translate source codes into supported reporting categories |
| Format classification | Translate source codes into supported reporting categories |

Domain recovery will be performed only where supported
by unambiguous relationships in the observed data.

Original inventory identifiers and placement dimensions
will be preserved. Undocumented classification codes
will not be assigned unsupported meanings.

---

### 16.2 Summary — Inventory Attribute Standardization


#### URL-to-Domain Mapping Assessment

A total of 5,220,686 distinct URLs demonstrated unique
observed domain associations, with no ambiguous mappings.

However, none of the URLs associated with missing domains
had an observed domain mapping.

| Dataset | Missing URL | URL Without Observed Domain | Recovered Domains |
|---|---:|---:|---:|
| Bids | 8,902,368 | 1,625,807 | 0 |
| Impressions | 134,510 | 460,154 | 0 |
| Clicks | 282 | 193 | 0 |
| Conversions | 10 | 12 | 0 |
| **Total** | **9,037,170** | **2,086,166** | **0** |

No domain imputation was performed. Original domain
identifiers and missing values were preserved.

#### Placement Size Standardization

The 14 observed placement sizes were enriched with
readable size labels, geometric classifications and
aspect ratios.

| Placement Shape | Distinct Sizes | Representative Sizes |
|---|---:|---|
| Landscape | 9 | 300 × 250, 728 × 90, 1000 × 90 |
| Square | 3 | 200 × 200, 250 × 250, 300 × 300 |
| Portrait | 2 | 120 × 600, 160 × 600 |
| **Total** | **14** | |

These classifications describe placement geometry,
rather than advertising media type.

#### Placement Visibility and Format

| Attribute | Source Code | Standardized Description |
|---|---:|---|
| Visibility | 0 | Unknown |
| Visibility | 1 | Above the Fold |
| Visibility | 2 | Below the Fold |
| Visibility | 255 | Undocumented (255) |
| Format | 0 | Undocumented (0) |
| Format | 1 | Fixed |
| Format | 5 | Undocumented (5) |

Documented classifications follow the published
iPinYou dataset specification.

Undocumented codes remain separately identifiable
without assigning unsupported business meanings.

Reported placement visibility represents placement
position rather than measured advertisement viewability.

#### Analytical Implications

- Preserve original anonymized domain and URL identifiers.
- Retain missing domains for aggregate inventory analysis
  under an Unknown reporting category.
- Use standardized placement characteristics for
  inventory-level performance comparisons.
- Preserve original visibility and format codes
  alongside their reporting descriptions.

All validation checks passed.

#### Classification Methodology and References

Placement visibility and format classifications are based
on the published iPinYou dataset specifications.

| Attribute | Source Code | Standardized Description | Classification Basis |
|---|---:|---|---|
| Visibility | 0 | Unknown | Liao et al. (2014) |
| Visibility | 1 | Above the Fold | Liao et al. (2014) |
| Visibility | 2 | Below the Fold | Liao et al. (2014) |
| Visibility | 255 | Undocumented (255) | Meaning not established |
| Format | 0 | Undocumented (0) | Meaning not established |
| Format | 1 | Fixed | Liao et al. (2014) |
| Format | 5 | Undocumented (5) | Meaning not established |

The source documentation also defines format code 2 as
Pop-up; however, this code is not observed in the
analyzed event datasets.

Undocumented codes are preserved as separate reporting
categories without assigning unsupported interpretations.

Placement visibility describes the reported position
of an advertising slot rather than measured advertisement
viewability.

Placement shape and aspect ratio are derived analytical
attributes introduced in this project.

| Derived Attribute | Classification Rule |
|---|---|
| Landscape | Width > Height |
| Portrait | Width < Height |
| Square | Width = Height |
| Aspect Ratio | Width / Height |
| Placement Size | Width × Height |

These classifications describe advertising placement
geometry and do not imply creative content or media type.

#### References

1. Liao, H., Peng, L., Liu, Z., & Shen, X. (2014).
   *iPinYou Global RTB Bidding Algorithm Competition Dataset.*
   Proceedings of the Eighth International Workshop on
   Data Mining for Online Advertising (ADKDD).
   Section 9.1 — Bidding Log, page 3.

   [Original publication](https://doi.org/10.1145/2648584.2648590) |
   [Full paper (PDF)](https://contest.ipinyou.com/ipinyou-dataset.pdf#page=3)

2. Zhang, W., Yuan, S., Wang, J., & Shen, X. (2014).
   *Real-Time Bidding Benchmarking with iPinYou Dataset.*
   Section 9.2 — Dataset Description, columns c14–c17.

   [Full paper (arXiv)](https://arxiv.org/abs/1407.7073)

The first reference provides explicit numerical code
definitions. The second provides supporting descriptions
of placement attributes and textual categories but does
not establish additional numerical code mappings.

---

#### Classification Methodology and References

Placement visibility and format classifications are based
on the published iPinYou dataset specifications.

| Attribute | Source Code | Standardized Description | Classification Basis |
|---|---:|---|---|
| Visibility | 0 | Unknown | Liao et al. (2014) |
| Visibility | 1 | Above the Fold | Liao et al. (2014) |
| Visibility | 2 | Below the Fold | Liao et al. (2014) |
| Visibility | 255 | Undocumented (255) | Meaning not established |
| Format | 0 | Undocumented (0) | Meaning not established |
| Format | 1 | Fixed | Liao et al. (2014) |
| Format | 5 | Undocumented (5) | Meaning not established |

The source documentation also defines format code 2 as
Pop-up; however, this code is not observed in the
analyzed event datasets.

Undocumented codes are preserved as separate reporting
categories without assigning unsupported interpretations.

Placement visibility describes the reported position
of an advertising slot rather than measured advertisement
viewability.

Placement shape and aspect ratio are derived analytical
attributes introduced in this project.

| Derived Attribute | Classification Rule |
|---|---|
| Landscape | Width > Height |
| Portrait | Width < Height |
| Square | Width = Height |
| Aspect Ratio | Width / Height |
| Placement Size | Width × Height |

These classifications describe advertising placement
geometry and do not imply creative content or media type.



#### References

1. Liao, H., Peng, L., Liu, Z., & Shen, X. (2014).
   *iPinYou Global RTB Bidding Algorithm Competition Dataset.*
   Proceedings of the Eighth International Workshop on
   Data Mining for Online Advertising (ADKDD).
   Section 9.1 — Bidding Log, page 3.

   [Original publication](https://doi.org/10.1145/2648584.2648590) |
   [Full paper (PDF)](https://contest.ipinyou.com/ipinyou-dataset.pdf#page=3)

2. Zhang, W., Yuan, S., Wang, J., & Shen, X. (2014).
   *Real-Time Bidding Benchmarking with iPinYou Dataset.*
   Section 9.2 — Dataset Description, columns c14–c17.

   [Full paper (arXiv)](https://arxiv.org/abs/1407.7073)

The first reference provides explicit numerical code
definitions. The second provides supporting descriptions
of placement attributes and textual categories but does
not establish additional numerical code mappings.

---

### 16.3 Final Inventory Attributes and Lookups

Prepare standardized inventory reference structures
for subsequent dimensional modeling.

| Reference Structure | Grain | Analytical Purpose |
|---|---|---|
| Domain Lookup | One record per distinct domain, including Unknown | Publisher-level inventory analysis |
| Placement Lookup | One record per observed combination of dimensions, visibility and format | Placement-level performance analysis |

The placement lookup will retain original source codes
alongside standardized descriptions, placement size,
shape and aspect ratio.

Surrogate keys will be assigned to both reference
structures and mapped consistently across all four
event datasets.

Original URL and slot identifiers will be preserved
in the standardized event datasets without creating
additional high-cardinality reporting dimensions.

The resulting structures will support:

- Inventory-level bidding and delivery analysis.
- Media cost and engagement comparisons.
- Cross-exchange inventory performance assessment.
- Consistent inventory filtering across analytical fact tables.

All event populations and original inventory information
will be preserved.

---

### 16.3 Summary — Final Inventory Attributes and Lookups


Two shared inventory reference structures were created
to support subsequent dimensional modeling.

#### Final Inventory Lookups

| Lookup | Records | Attributes | Primary Key |
|---|---:|---:|---|
| domain_lookup | 53,975 | 2 | domain_id |
| placement_lookup | 54 | 10 | placement_id |

The domain lookup contains 53,974 distinct anonymized
domains and one Unknown record represented by key 0.

The placement lookup contains 54 observed combinations
of placement dimensions, visibility and format codes.

Original classification codes are retained alongside
standardized descriptions and derived geometric attributes.

#### Placement Lookup Distribution

| Placement Shape | Distinct Sizes | Placement Configurations |
|---|---:|---:|
| Landscape | 9 | 34 |
| Portrait | 2 | 12 |
| Square | 3 | 8 |
| **Total** | **14** | **54** |

Only observed placement configurations are included
in the lookup, avoiding unnecessary dimensional
combinations.

#### Final Inventory Coverage

| Dataset | Total Records | Known Domain | Unknown Domain | Mapped Placement |
|---|---:|---:|---:|---:|
| Bids | 53,289,330 | 42,761,155 | 10,528,175 | 53,289,330 |
| Impressions | 12,190,434 | 11,595,770 | 594,664 | 12,190,434 |
| Clicks | 8,838 | 8,363 | 475 | 8,838 |
| Conversions | 404 | 382 | 22 | 404 |
| **Total** | **65,489,006** | **54,365,670** | **11,123,336** | **65,489,006** |

All event records were successfully mapped to both
inventory reference structures.

Unknown domains remain explicitly identifiable without
introducing unsupported domain assignments.

#### Final Inventory Modeling Decisions

| Attribute | Selected Approach |
|---|---|
| Domain | Shared domain lookup with Unknown key |
| URL | Preserve original anonymized identifier |
| Anonymous URL ID | Preserve in source data; exclude from reporting dimensions |
| Slot ID | Preserve original identifier |
| Placement Dimensions | Shared placement lookup |
| Placement Size | Derived readable label |
| Placement Shape | Derived geometric classification |
| Aspect Ratio | Derived numerical attribute |
| Visibility and Format | Documented labels with original codes preserved |

The resulting structures support consistent inventory
filtering and performance comparisons across bidding,
delivery, media costs and engagement.

Anonymized domains support comparisons between inventory
sources but do not identify actual publisher names.

Placement configurations describe shared inventory
characteristics rather than individual physical ad slots.

Both lookups will be persisted during the final
standardized data export.

All event populations were preserved, and all
validation checks passed.

---

## 17. Audience Attribute Assessment and Standardization

Audience attributes support the analysis of advertising
delivery, audience composition, engagement and media
cost efficiency across reported user segments.

This section focuses on the user tags available in
the event datasets and their associated reference
descriptions.

User identifiers have already been assessed and
standardized in Section 11.

#### Assessment and Standardization Plan

| Section | Objective |
|---|---|
| 17.1 Audience Attribute Assessment | Assess tag availability, reference coverage and audience profile characteristics |
| 17.2 Audience Attribute Standardization | Standardize tag collections and format audience reference descriptions |
| 17.3 Final Audience Attributes and Lookups | Prepare audience profiles, reference lookups and profile-to-tag mappings |

The original tag identifiers and their documented
meanings will be preserved.

Missing audience information will not be interpreted
as the absence of specific audience characteristics.

The resulting reference structures will support
audience-level performance analysis without
duplicating event records.

---

### 17.1 Audience Attribute Assessment

Assess the availability, structure and analytical
suitability of reported user tags.

| Assessment | Objective |
|---|---|
| Tag Reference | Assess reference descriptions, identifier uniqueness and completeness |
| Event-Level Availability | Identify populated and missing audience information |
| Tag Collections | Assess distinct profiles, tags per profile and repeated tags |
| Reference Coverage | Identify matched and undocumented tag identifiers |
| Cross-Event Consistency | Assess agreement between related events where audience information is available |

The assessment will establish appropriate
standardization rules and determine how audience
information should be represented in the analytical
data model.

Reported audience tags will be treated as source-provided
classifications rather than independently verified
user characteristics.

---

### 17.1 Summary — Audience Attribute Assessment


#### Audience Tag Reference

The source audience reference contains 44 unique tag
identifiers with complete descriptions.

| Reference Characteristic | Count |
|---|---:|
| Reference Tags | 44 |
| Observed Tags | 43 |
| Unobserved Reference Tags | 1 |
| Undocumented Observed Tags | 0 |

All observed audience tags match the source reference.

Tag 16751 (Long-term interest/sex) is defined in the
reference but is not observed in the analyzed events.

The reference descriptions contain three primary
audience categories:

- Long-term Interest
- In-market
- Demographic

Original descriptions require formatting standardization,
including capitalization, punctuation, spacing and
correction of evident spelling errors.

#### Audience Information Availability

| Dataset | Populated Collections | Missing Collections | Completeness (%) |
|---|---:|---:|---:|
| Bids | 0 | 53,289,330 | 0.00 |
| Impressions | 10,503,300 | 1,687,134 | 86.16 |
| Clicks | 8,012 | 826 | 90.65 |
| Conversions | 386 | 18 | 95.54 |

Audience information is unavailable in the bidding
dataset but is extensively populated in downstream
advertising events.

Audience-level analysis will therefore focus on
advertising delivery, engagement and media cost
efficiency rather than audience-specific auction
win rates.

#### Audience Profile Structure

| Characteristic | Count |
|---|---:|
| Original Distinct Collections | 2,641,663 |
| Canonical Distinct Profiles | 537,185 |
| Reduction in Distinct Collections | 2,104,478 |
| Collections with Repeated Tags | 0 |
| Collections with Empty Tokens | 0 |
| Minimum Tags per Profile | 1 |
| Maximum Tags per Profile | 39 |

Consistent ordering of tag identifiers reduces
the number of distinct collections by 79.7%
without removing audience characteristics.

#### Representative Profile Standardization

| Original Collection | Canonical Collection |
|---|---|
| 10063,10006,10110 | 10006,10063,10110 |
| 13866,10111 | 10111,13866 |
| 10063,13866,10111 | 10063,10111,13866 |
| 13866,10063,10111 | 10063,10111,13866 |

Collections containing identical tag identifiers
are treated as equivalent audience profiles,
regardless of their original ordering.

#### Audience Profile Characteristics

| Dataset | Distinct Profiles | Average Tags | Maximum Tags |
|---|---:|---:|---:|
| Impressions | 537,161 | 5.26 | 39 |
| Clicks | 3,467 | 4.86 | 30 |
| Conversions | 220 | 4.15 | 17 |

Average tag counts are calculated across events
with populated audience profiles.

Audience profiles represent combinations of reported
characteristics rather than unique users.

#### Cross-Event Audience Profile Consistency

| Event Relationship | Comparable Profiles | Matching | Different | Agreement (%) |
|---|---:|---:|---:|---:|
| Clicks – Impressions | 7,330 | 7,129 | 201 | 97.26 |
| Conversions – Impressions | 292 | 286 | 6 | 97.95 |
| Conversions – Clicks | 386 | 386 | 0 | 100.00 |

High agreement is observed between related downstream
events. However, differences between impression and
subsequent event profiles indicate that audience
collections are not universally interchangeable.

The observed differences do not independently establish
which event contains the more accurate audience profile.

#### Selected Standardization Approach

| Component | Selected Approach |
|---|---|
| Tag Identifiers | Preserve original identifiers |
| Tag Descriptions | Standardize readable labels |
| Audience Categories | Derive from source description hierarchy |
| Audience Profiles | Sort tag identifiers consistently |
| Missing Collections | Preserve as Unknown |
| Cross-Event Recovery | No automatic transfer |
| Bidding Audience Information | Preserve as unavailable |
| Unobserved Reference Tags | Retain in reference lookup |

Audience profiles will be represented through a shared
profile lookup and a profile-to-tag mapping structure.

This approach supports individual audience segment
analysis without expanding the event-level fact tables.

Audience segments are non-mutually-exclusive.
Consequently, segment-level event counts and media
costs must not be summed across overlapping segments
without appropriate deduplication.

All validation checks passed.

---

### 17.2 Audience Attribute Standardization

Standardize audience tag collections and reference
descriptions to support consistent audience analysis
and interactive reporting in Streamlit.

| Component | Standardization Approach |
|---|---|
| Tag Identifiers | Preserve original source identifiers |
| Tag Descriptions | Correct spelling, capitalization, spacing and punctuation |
| Audience Categories | Extract the source-defined classification hierarchy |
| Audience Labels | Create readable, dashboard-ready descriptions |
| Tag Collections | Apply consistent ordering of distinct identifiers |
| Missing Collections | Preserve as Unknown |

Original reference descriptions will be retained
alongside standardized labels to ensure traceability.

The audience classification hierarchy will support
interactive filtering and grouped visualizations
by category and individual audience segment.

No audience characteristics will be inferred or
transferred between events.

---

### 17.2 Summary — Audience Attribute Standardization


Audience reference descriptions and tag collections
were successfully standardized for subsequent
dimensional modeling and Streamlit reporting.

#### Standardized Audience Classification

| Audience Category | Reference Tags | Observed Tags |
|---|---:|---:|
| Long-Term Interest | 22 | 21 |
| In-Market | 20 | 20 |
| Demographic | 2 | 2 |
| **Total** | **44** | **43** |

The original classification hierarchy was preserved
through separate audience category, subcategory
and segment attributes.

The Gender subcategory is explicitly represented
within the Demographic category. No additional
subcategories were inferred.

#### Representative Description Standardization

| Original Description | Standardized Description |
|---|---|
| Long-term interest/eduation | Long-Term Interest / Education |
| Demographic/gender/famale | Demographic / Gender / Female |
| Long-term interest/motherhood&parenting | Long-Term Interest / Motherhood & Parenting |
| In-market/clothing、shoes&bags | In-Market / Clothing, Shoes & Bags |
| In-market/Beauty& Personal Care | In-Market / Beauty & Personal Care |

Standardization includes spelling corrections,
consistent capitalization, punctuation and spacing.

Ambiguous source terminology, including Divine
and 3C, is retained without unsupported
reinterpretation.

All original tag identifiers and descriptions
are preserved for traceability.

#### Audience Collection Standardization

| Characteristic | Count |
|---|---:|
| Original Distinct Collections | 2,641,663 |
| Modified Collections | 2,636,950 |
| Standardized Distinct Profiles | 537,185 |
| Reduction in Distinct Collections | 2,104,478 |

Consistent tag ordering consolidates equivalent
audience collections, reducing profile cardinality
by 79.7% without changing tag membership.

#### Standardized Audience Coverage

| Dataset | Populated Profiles | Missing Profiles | Distinct Profiles | Standardized Records |
|---|---:|---:|---:|---:|
| Bids | 0 | 53,289,330 | 0 | 0 |
| Impressions | 10,503,300 | 1,687,134 | 537,161 | 7,830,478 |
| Clicks | 8,012 | 826 | 3,467 | 6,715 |
| Conversions | 386 | 18 | 220 | 266 |

A total of 7,837,459 event records have standardized
tag collections.

No audience information was removed, inferred
or transferred between events.

#### Analytical and Reporting Implications

The standardized audience attributes support:

- Hierarchical audience filtering in Streamlit.
- Audience segment delivery and engagement analysis.
- Media cost efficiency comparisons across segments.
- Consistent audience labels across interactive visualizations.
- Compact audience profile and tag mapping structures.

The original event grain is preserved.

Standardized event views and reference structures
are prepared for final audience key assignment
and subsequent data export.

All validation checks passed.

---

### 17.3 Final Audience Attributes and Lookups

Create three reference structures for the analytical
data model.

| Reference Structure | Grain |
|---|---|
| Audience Tag Lookup | One record per source tag identifier |
| Audience Profile Lookup | One record per standardized tag collection |
| Audience Profile-to-Tag Bridge | One record per profile and tag combination |

Assign audience profile keys across event datasets,
using key 0 for missing audience information.

Prepare the resulting structures for final data export.

---

### Results and Conclusions


Three audience reference structures were successfully
created.

| Reference Structure | Records |
|---|---:|
| Audience Tag Lookup | 44 |
| Audience Profile Lookup | 537,186 |
| Audience Profile-to-Tag Bridge | 5,779,774 |

The profile lookup contains 537,185 known audience
profiles and one Unknown profile.

Audience profile keys were assigned across all
65,489,006 event records without changing event grain.

| Dataset | Known Profiles (Records) | Unknown Profiles (Records) |
|---|---:|---:|
| Bids | 0 | 53,289,330 |
| Impressions | 10,503,300 | 1,687,134 |
| Clicks | 8,012 | 826 |
| Conversions | 386 | 18 |
| **Total** | **10,511,698** | **54,977,308** |

The resulting structures support hierarchical audience
filtering and overlapping segment analysis without
duplicating event records, provided that segment
filters are applied at the profile level.

Audience-based bidding win rates remain unavailable
because audience information is not populated in
the bidding dataset.

All validation checks passed.

---

## 18. Final Attribute Selection

Review the standardized event schemas and determine
which attributes should be retained for subsequent
dimensional modeling.

### 18.1 Attribute Assessment

Assess the available attributes according to their
analytical purpose.

| Attribute Category | Purpose |
|---|---|
| Event Identifiers | Event relationships and attribution |
| Temporal Attributes | Time-based performance analysis |
| Dimension Keys | Relationships with reference structures |
| Measures | Bidding, delivery and cost analysis |
| Quality Indicators | Data reliability and analytical eligibility |
| Supporting Attributes | Intermediate processing and traceability |

Identify redundant and intermediate attributes that
are no longer required in the standardized event
datasets.

---

### Results and Conclusions


The standardized event datasets contain 54 distinct
attributes, including 18 introduced during
standardization.

| Dataset | Original Attributes | Standardized Attributes |
|---|---:|---:|
| Bids | 21 | 39 |
| Impressions | 33 | 49 |
| Clicks | 26 | 42 |
| Conversions | 25 | 41 |

All original attributes were preserved, and no
data type inconsistencies were identified.

The standardized schemas provide a consistent
foundation for final attribute selection.

All validation checks passed.

---

### 18.2 Final Attribute Selection

Select the attributes required for dimensional
modeling and performance analysis while eliminating
redundant information and intermediate processing
attributes.

#### Attribute Retention

| Attribute Group | Retained Attributes |
|---|---|
| Event Identification | Bid ID, user ID, timestamp |
| Advertising Context | Advertiser, exchange, creative, landing page URL |
| Dimension Keys | Geography, domain, placement, audience profile |
| Technology | Device type, browser family, client type |
| Financial Measures | Bid price, slot price, paying price |
| Event Quality | Imputation flags, attribution methods, reconstruction indicators, original event counts |

#### Attribute Exclusion

Attributes available through reference structures
will be excluded from the event datasets.

| Reference Structure | Redundant Event Attributes |
|---|---|
| Geography Lookup | Region, city |
| Domain Lookup | Domain |
| Placement Lookup | Slot width, height, size, shape, aspect ratio, visibility and format codes and labels |
| Audience Profile Lookup | Standardized user tags |

The following supporting attributes will also be
excluded:

- IP address and user agent.
- Publisher URL and anonymous URL identifier.
- Slot identifier.
- Original user tags.
- Log type.

These attributes were used during data preparation
and standardization but are not required for the
defined analytical scope.

#### Final Dataset Requirements

The resulting event datasets must preserve:

- Original event grain and record populations.
- Relationships between event datasets.
- Analytical measures and dimension keys.
- Relevant data quality and attribution indicators.

The selected attributes will form the input for
Notebook 03 — Data Modeling.

The original prepared datasets will remain unchanged,
allowing excluded source attributes to be retrieved
if required for future investigations.

---

### Results and Conclusions


Final attribute selection was successfully completed
across all four event datasets.

| Dataset | Records | Before Selection | Final Attributes | Removed |
|---|---:|---:|---:|---:|
| Bids | 53,289,330 | 39 | 20 | 19 |
| Impressions | 12,190,434 | 49 | 29 | 20 |
| Clicks | 8,838 | 42 | 22 | 20 |
| Conversions | 404 | 41 | 21 | 20 |
| **Total** | **65,489,006** | **171** | **92** | **79** |

The combined attribute count across event schemas
was reduced by 46.2%, with all event records preserved.

#### Removed Attributes and Selection Rationale

A total of 20 distinct attributes were excluded
from the final standardized event schemas.

**1. Attributes Available Through Reference Structures**

These attributes remain available through the
corresponding lookup tables and can be retrieved
using the retained dimension keys.

| Removed Attribute | Description | Reason for Removal |
|---|---|---|
| `region` | Geographic region identifier | Available through `geography_id` |
| `city` | Geographic city identifier | Available through `geography_id` |
| `domain` | Hashed publisher domain | Available through `domain_id` |
| `slot_width` | Advertising slot width in pixels | Available through `placement_id` |
| `slot_height` | Advertising slot height in pixels | Available through `placement_id` |
| `slot_size` | Combined slot width and height | Available through `placement_id` |
| `slot_shape` | Landscape, portrait or square classification | Available through `placement_id` |
| `aspect_ratio` | Ratio of slot width to height | Available through `placement_id` |
| `slot_visibility` | Original slot visibility code | Available through `placement_id` |
| `slot_visibility_label` | Standardized slot visibility description | Available through `placement_id` |
| `slot_format` | Original advertising slot format code | Available through `placement_id` |
| `slot_format_label` | Standardized slot format description | Available through `placement_id` |
| `standardized_user_tags` | Canonical collection of audience tag identifiers | Available through `audience_profile_id` |

Removing these 13 attributes eliminates redundant
storage of descriptive information across event
records while preserving the corresponding
analytical characteristics.

**2. Supporting and Intermediate Attributes**

These attributes supported data preparation,
attribute recovery or standardization but are not
required for the defined analytical scope.

| Removed Attribute | Description | Reason for Removal |
|---|---|---|
| `ip` | Masked IP address | Used for attribute recovery and cross-event consistency assessment. Geographic analysis is supported through `geography_id`. |
| `user_agent` | Standardized user agent string | Relevant technology characteristics are retained in `device_type`, `browser_family` and `client_type`. |
| `url` | Hashed publisher page URL | Page-level analysis is outside the defined scope. Publisher inventory analysis is supported through `domain_id`. |
| `anonymous_url_id` | Alternative anonymous publisher URL identifier | Does not provide additional information required for the selected inventory analysis. |
| `slot_id` | Identifier of an individual advertising slot | Individual slot-level analysis is outside the defined scope. Placement analysis uses standardized placement characteristics. |
| `user_tags` | Original collection of audience tag identifiers | Replaced analytically by `audience_profile_id`, with standardized tag membership preserved through the profile lookup and bridge. |
| `log_type` | Source event type code | Redundant because bids, impressions, clicks and conversions are maintained as separate event datasets. |

The `log_type` attribute was present only in the
impression, click and conversion datasets.
Consequently, 19 attributes were removed from bids
and 20 from each downstream event dataset.

#### Retained Analytical Attributes

| Attribute Group | Retained Attributes | Analytical Purpose |
|---|---|---|
| Event Identification | `bid_id`, `ipinyou_id` | Event relationships, attribution, cookie-level reach and frequency |
| Temporal | `timestamp` | Time-based performance and event latency analysis |
| Advertising Context | `advertiser`, `adexchange`, `creative`, `landing_page_url` | Advertiser, exchange, creative and destination-level analysis |
| Dimension Keys | `geography_id`, `domain_id`, `placement_id`, `audience_profile_id` | Relationships with standardized reference structures |
| Technology | `device_type`, `browser_family`, `client_type` | Technology-based performance segmentation |
| Financial Measures | `bid_price`, `slot_price`, `paying_price` | Bidding efficiency and media cost analysis |
| Event Counts | `impression_record_count`, `click_record_count` | Original record multiplicity and event consolidation assessment |
| Data Quality and Attribution | Imputation flags, selection methods, attribution methods and timestamp quality indicators | Analytical eligibility, data provenance and reliability assessment |

Quality indicators were retained even where the
corresponding supporting attributes were removed.
For example, `user_agent_imputed` and `ip_imputed`
preserve information about attribute recovery and
the provenance of derived characteristics.

#### Final Modeling Considerations

The selected event datasets provide a compact
foundation for subsequent dimensional modeling.

Descriptive attributes available through lookup
tables do not need to be duplicated in fact tables.

Supporting attributes excluded from the analytical
datasets remain accessible in the original prepared
datasets. However, reproducing their standardized
or imputed values may require rerunning the
corresponding transformations.

All event populations, unique event identifiers,
analytical measures and dimension keys were
preserved.

All validation checks passed.

---

## 19. Final Data Assessment and Export

Consolidate the results of data preparation,
imputation and standardization, and prepare the
final deliverables for dimensional modeling.

| Section | Objective |
|---|---|
| 19.1 Final Data Assessment | Consolidate attribute coverage, recovery results and analytical readiness |
| 19.2 Data Export | Export final event datasets and reference structures in Parquet format |
| 19.3 Final Summary | Document deliverables, analytical limitations and modeling considerations |

### 19.1 Final Data Assessment

Evaluate the final data quality and analytical
coverage using the results established throughout
this notebook.

#### Assessment Scope

| Attribute Group | Assessment |
|---|---|
| User Identification | Original and final identifier completeness |
| User Agent and IP Address | Attribute recovery and remaining missing values |
| Technology | Device, browser and client classification coverage |
| Geography | City-level, region-level and unknown geographic resolution |
| Inventory | Domain availability and placement mapping coverage |
| Audience | Known audience profiles and segment availability |

Distinguish between three types of data improvement:

- **Imputation:** Recovery of missing or incomplete
  attribute values using supporting evidence.
- **Standardization:** Consistent representation
  of existing attribute values.
- **Derivation:** Creation of analytical classifications
  and dimension keys from available information.

#### Analytical Readiness

Assess whether the final datasets support the
defined analytical objectives, including bidding
efficiency, advertising delivery, media costs,
inventory performance, audience engagement and
exposure frequency.

Document remaining limitations that must be
considered when constructing analytical measures
in Notebook 03 and the dashboard.

The assessment will consolidate previously
established results without repeating completed
investigations or rescanning event datasets.

---

### Results and Conclusions


The final assessment confirmed the preservation
of all 65,489,006 event records and the successful
creation of six analytical reference structures.

#### Attribute Recovery

| Attribute | Recovered Values |
|---|---:|
| User ID | 1,173,677 |
| User Agent | 325,681 |
| IP Address | 594 |
| Geography | 590 |
| Domain | 0 |
| **Total** | **1,500,542** |

Recovery counts represent individual attribute
values rather than distinct event records.

User agent recovery includes both missing-value
imputation and extension of truncated strings.

No domain values were recovered because sufficient
supporting evidence was unavailable.

#### Final Data Quality and Analytical Coverage

| Attribute | Key Outcome | Analytical Implication |
|---|---|---|
| User ID | 58.99% completeness in bids and 99.68% in impressions | Impression-level cookie reach and frequency analysis is well supported; bidding-level user analysis remains limited |
| User Agent | Over 97% completeness across all event datasets | Strong foundation for technology classification |
| IP Address | Only 1,636 missing values remain | Supported attribute recovery and consistency assessment |
| Device Type | Over 97% classification coverage | Broad device-level performance analysis |
| Browser Family | Coverage ranges from 93.56% to 98.34% among eligible records | Browser-level performance segmentation |
| Client Type | Coverage ranges from 94.80% to 99.16% | Browser, application and other client classification |
| Geography | Over 97% known geographic coverage | Regional and city-level performance analysis |
| Domain | 80.24% coverage in bids and 95.12% in impressions | Publisher domain analysis with explicit Unknown classification |
| Placement | All event records successfully mapped | Consistent placement-level performance analysis |
| Audience | Coverage ranges from 86.16% to 95.54% across downstream events | Audience delivery and engagement analysis |

Classification coverage represents the availability
of derived characteristics rather than independently
verified classification accuracy.

#### Geographic Resolution

| Geographic Level | Records |
|---|---:|
| City | 62,860,325 |
| Region Only | 1,736,844 |
| Unknown | 891,837 |
| **Total** | **65,489,006** |

Region-level information is retained where city-level
resolution is unavailable, avoiding unnecessary
loss of geographic information.

#### Final Reference Structures

The six reusable reference structures are listed with their record counts and schemas in Section 19.2 (export results).

#### Analytical Readiness and Limitations

| Analytical Area | Modeling Consideration |
|---|---|
| Bidding Efficiency | Calculate win rates using consistent bidding-context populations |
| Advertising Delivery | Preserve the distinction between observed and reconstructed impressions |
| Media Cost Analysis | Include only eligible impression paying prices in cost calculations |
| Inventory Performance | Compare observed inventory characteristics without assuming auction interchangeability |
| Technology Performance | Interpret technology attributes as user-agent-derived classifications |
| Geographic Performance | Preserve city-level, region-level and unknown geographic resolution |
| Audience Engagement | Prevent double-counting across overlapping audience segments; audience-specific bidding win rates are unavailable |
| Exposure Frequency | Interpret reach and frequency at the cookie level rather than the individual person level |
| Event Latency | Exclude reconstructed or inconsistent timestamps where they invalidate the measurement |

All nine analytical areas are structurally supported
by the retained datasets.

Metric definitions, eligibility conditions and
aggregation rules will be implemented during
dimensional modeling and analytical development.

The standardized datasets and reference structures
are ready for final export.

All validation checks passed.

---

#### Analytical Readiness and Limitations

| Analytical Area | Modeling Consideration |
|---|---|
| Bidding Efficiency | Calculate win rates using consistent bidding-context populations |
| Advertising Delivery | Preserve the distinction between observed and reconstructed impressions |
| Media Cost Analysis | Include only eligible impression paying prices in cost calculations |
| Inventory Performance | Compare observed inventory characteristics without assuming auction interchangeability |
| Technology Performance | Interpret technology attributes as user-agent-derived classifications |
| Geographic Performance | Preserve city-level, region-level and unknown geographic resolution |
| Audience Engagement | Prevent double-counting across overlapping audience segments; audience-specific bidding win rates are unavailable |
| Exposure Frequency | Interpret reach and frequency at the cookie level rather than the individual person level |
| Event Latency | Exclude reconstructed or inconsistent timestamps where they invalidate the measurement |

All nine analytical areas are structurally supported
by the retained datasets.

Metric definitions, eligibility conditions and
aggregation rules will be implemented during
dimensional modeling and analytical development.

The standardized datasets and reference structures
are ready for final export.

---

### 19.2 Data Export

Export the final standardized event datasets and
reference structures in Parquet format using
Snappy compression.

#### Event Datasets

| Output File | Description |
|---|---|
| `bids_standardized.parquet` | Standardized bidding opportunities |
| `impressions_standardized.parquet` | Standardized advertising impressions |
| `clicks_standardized.parquet` | Standardized click events |
| `conversions_standardized.parquet` | Standardized conversion events |

#### Reference Structures

| Output File | Description |
|---|---|
| `geography_lookup.parquet` | Geographic identifiers and hierarchy |
| `domain_lookup.parquet` | Publisher domain identifiers |
| `placement_lookup.parquet` | Standardized advertising placement characteristics |
| `audience_tag_lookup.parquet` | Audience tag descriptions and hierarchy |
| `audience_profile_lookup.parquet` | Standardized audience profiles |
| `audience_profile_tag_bridge.parquet` | Relationships between audience profiles and individual tags |

#### Export Requirements

- Export directly from DuckDB without loading
  complete datasets into Pandas.
- Preserve attribute names, data types and
  record populations.
- Verify exported files against the final
  standardized schemas.
- Report individual file sizes and total
  storage requirements.

All files will be stored in the existing
`processed_data` directory and will serve as
inputs for Notebook 03 — Data Modeling.

The original prepared datasets and source
reference files will remain unchanged.

---

### Results and Conclusions


All final standardized event datasets and reference
structures were successfully exported in Parquet
format using Snappy compression.

#### Exported Event Datasets

| File | Records | Attributes | Storage (MiB) |
|---|---:|---:|---:|
| `bids_standardized.parquet` | 53,289,330 | 20 | 2,487.2200 |
| `impressions_standardized.parquet` | 12,190,434 | 29 | 699.3704 |
| `clicks_standardized.parquet` | 8,838 | 22 | 0.5656 |
| `conversions_standardized.parquet` | 404 | 21 | 0.0312 |
| **Total** | **65,489,006** | **92** | **3,187.1872** |

#### Exported Reference Structures

| File | Records | Attributes | Storage (MiB) |
|---|---:|---:|---:|
| `geography_lookup.parquet` | 366 | 6 | 0.0072 |
| `domain_lookup.parquet` | 53,975 | 2 | 0.9828 |
| `placement_lookup.parquet` | 54 | 10 | 0.0027 |
| `audience_tag_lookup.parquet` | 44 | 7 | 0.0034 |
| `audience_profile_lookup.parquet` | 537,186 | 3 | 6.5735 |
| `audience_profile_tag_bridge.parquet` | 5,779,774 | 2 | 7.2478 |
| **Total** | **6,371,399** | **30** | **14.8175** |

#### Final Storage Footprint

| Category | Files | Storage (MiB) | Storage (GiB) |
|---|---:|---:|---:|
| Event Datasets | 4 | 3,187.1872 | 3.1125 |
| Reference Structures | 6 | 14.8175 | 0.0145 |
| **Total** | **10** | **3,202.0047** | **3.1270** |

#### Key Outcomes

- All event populations and selected attribute
  schemas were preserved.
- All six reference structures were successfully
  exported as independent analytical inputs.
- Attribute names, order and data types were
  preserved across all exported files.
- Snappy compression was confirmed for all files.
- Original prepared datasets and source reference
  files remain available.
- All exported files are available in the
  `processed_data` directory.

The complete standardized analytical input layer
occupies approximately 3.13 GiB.

Separating event datasets from descriptive reference
structures provides a compact and reusable foundation
for dimensional modeling.

Notebook 03 can consume the exported Parquet files
directly without rerunning the imputation and
standardization procedures.

All validation checks passed.

---

### 19.3 Final Summary


The standardized outputs preserve event grain and data quality indicators while improving attribute availability and reducing redundant storage.

#### Data Standardization Workflow

```mermaid
flowchart TD
    A["Sections 2–10 — Prepared Data"]

    A --> B["Attribute Assessment and Recovery"]

    B --> B1["User Identification"]
    B --> B2["User Agent"]
    B --> B3["IP Address"]

    B1 --> C["Analytical Standardization"]
    B2 --> C
    B3 --> C

    C --> C1["Technology Classification"]
    C --> C2["Geographic Resolution"]
    C --> C3["Inventory Standardization"]
    C --> C4["Audience Standardization"]

    C1 --> D["Final Attribute Selection"]
    C2 --> D
    C3 --> D
    C4 --> D

    D --> E["Final Data Assessment"]

    E --> F1["4 Standardized Event Datasets"]
    E --> F2["6 Reference Structures"]

    F1 --> G["Parquet Export"]
    F2 --> G

    G --> H["Notebook 03 — Data Modeling"]

    classDef source fill:#e2e8f0,stroke:#94a3b8,color:#334155
    classDef recovery fill:#dbeafe,stroke:#93b4df,color:#1e40af
    classDef standardization fill:#f3e8ff,stroke:#bca4dc,color:#6b21a8
    classDef assessment fill:#fef3c7,stroke:#d6b56e,color:#854d0e
    classDef output fill:#dcfce7,stroke:#86b99b,color:#166534

    class A source
    class B,B1,B2,B3 recovery
    class C,C1,C2,C3,C4 standardization
    class D,E assessment
    class F1,F2,G,H output
```

#### Major Transformations and Outcomes

| Analytical Area | Transformation | Key Outcome |
|---|---|---|
| User Identification | Evidence-based recovery of missing cookie identifiers | 1,173,677 identifiers recovered |
| User Agent | String normalization, truncated-string extension and missing-value recovery | 325,681 values recovered or extended |
| IP Address | Evidence-based recovery of missing masked IP addresses | 594 values recovered |
| Technology | Derivation of device, browser and client classifications | Three standardized analytical attributes |
| Geography | Attribute recovery, reference reconciliation and geographic hierarchy creation | 590 values recovered and 366 geographic entries established |
| Inventory | Domain assessment and placement standardization | 53,975 domain entries and 54 placement configurations |
| Audience | Tag description standardization and canonical profile creation | 537,186 audience profile entries and 5,779,774 profile-to-tag relationships |
| Attribute Selection | Removal of redundant and supporting attributes | 79 column occurrences removed across four event schemas |

#### Final Deliverables

| Category | Files | Records | Attributes |
|---|---:|---:|---:|
| Standardized Event Datasets | 4 | 65,489,006 | 92 |
| Reference Structures | 6 | 6,371,399 | 30 |
| **Total** | **10** | **71,860,405** | **122** |

Reference records include lookup entries and
audience profile-to-tag relationships and do not
represent additional advertising events.

All deliverables were exported in Parquet format
using Snappy compression, with a combined storage
footprint of approximately 3.13 GiB.

#### Remaining Analytical Limitations

| Limitation | Modeling Requirement |
|---|---|
| Incomplete bidding-level user identification | Restrict user-level analysis to eligible records |
| Cookie-based user identification | Interpret reach as identified cookies rather than individual people |
| Inferred attribute values | Preserve recovery indicators and distinguish inferred from observed information |
| Reconstructed impressions | Apply appropriate cost and timestamp eligibility conditions |
| User-agent-derived technology attributes | Treat classifications as inferred characteristics |
| Incomplete publisher domain information | Preserve Unknown classifications |
| Partial geographic resolution | Retain region-level information where city-level resolution is unavailable |
| Audience information unavailable in bids | Restrict audience analysis to downstream advertising events |
| Overlapping audience segments | Prevent event duplication during audience aggregation |

#### Transition to Notebook 03 — Data Modeling

Notebook 03 will consume the exported Parquet files directly, define fact grains and relationships, establish KPI eligibility, reuse reference structures, integrate click and conversion outcomes, and prepare the model for DuckDB and Streamlit. No repeat of the imputation and standardization procedures is required.

All final validation checks passed.

**Notebook Status: Complete**

---

#### Remaining Analytical Limitations

| Limitation | Modeling Requirement |
|---|---|
| Incomplete bidding-level user identification | Restrict user-level analysis to eligible records |
| Cookie-based user identification | Interpret reach as identified cookies rather than individual people |
| Inferred attribute values | Preserve recovery indicators and distinguish inferred from observed information |
| Reconstructed impressions | Apply appropriate cost and timestamp eligibility conditions |
| User-agent-derived technology attributes | Treat classifications as inferred characteristics |
| Incomplete publisher domain information | Preserve Unknown classifications |
| Partial geographic resolution | Retain region-level information where city-level resolution is unavailable |
| Audience information unavailable in bids | Restrict audience analysis to downstream advertising events |
| Overlapping audience segments | Prevent event duplication during audience aggregation |



#### Transition to Notebook 03 — Data Modeling

Notebook 03 will consume the exported Parquet files directly, define fact grains and relationships, establish KPI eligibility, reuse reference structures, integrate click and conversion outcomes, and prepare the model for DuckDB and Streamlit. No repeat of the imputation and standardization procedures is required.

All final validation checks passed.

**Notebook Status: Complete**

---

## 20. Resource Cleanup

---

## Final Execution Summary
