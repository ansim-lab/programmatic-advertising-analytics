# Web Dashboard Development and Validation Standards

## Purpose and scope

Reusable standards for professional interactive HTML, CSS, JavaScript and Plotly analytical dashboards. Apply alongside [Development Standards](DEVELOPMENT_STANDARDS.md), the KPI dictionary and business analysis standards. Use **Web Dashboard** as the official terminology. Validate all seven pages, twelve analytical exports, shared assets and supported interactions. Build checks are prerequisites, not independent acceptance evidence. Notebook 07 now contains both phases.

## 1. General design

-   Use a clean white background, consistent typography, colors and visual hierarchy.
-   Prioritize analytical clarity, readability and efficient use of screen space.
-   Preserve successful layouts when refining individual charts.
-   Avoid unnecessary decoration and redundant information.

## 2. Layout and alignment

-   Align chart titles and actual plotting areas within comparable chart rows, not merely outer containers.
-   Place subtitles, legends and controls close to their associated chart titles.
-   Avoid excessive whitespace between titles, legends, controls, plots and footnotes.
-   Allocate widths according to content; do not force equal-width columns where unequal widths improve readability.
-   Use shared defaults with chart-specific margins, heights, legend positions and axis settings.
-   Reserve space for long labels, colorbars, annotations and outside bar labels.
-   Avoid broad layout overrides that break previously successful charts.

## 3. Responsive design

-   Adapt chart dimensions to available container width and browser resizing.
-   Test multiple monitor resolutions and zoom levels; include 1366 × 768, 1920 × 1080 and 2560 × 1440 where practical.
-   Prevent clipping and collisions among titles, legends, axis labels, ticks, annotations and colorbars.
-   Wrap long category names onto two lines where useful; rotate ticks only when necessary.
-   Increase usable plotting width before reducing font sizes.
-   Confirm charts remain visible after navigation, filtering and resizing.

## 4. Axes and numerical formatting

| Metric | Compact axis example | Tooltip example |
| --- | --- | --- |
| Counts | 1M | 1,000,000 |
| Media cost | \$1.5k | \$1,555.24 |
| CPM / CPC | \$0.12 | \$0.1276 |
| CTR | 0.1% | 0.0820% |
| Win rate | 20% | 22.88% |
| Frequency | 1, 2, 3 | 3 |

-   Use thousands separators for full count values; compact ticks are acceptable when space is limited.
-   Avoid unnecessary trailing zeros on axes; retain meaningful metric precision in tooltips.
-   Maintain adequate separation between axis titles and tick labels.
-   Use meaningful nonnegative scales for nonnegative metrics; handle all-zero and undefined series explicitly.
-   Use dual axes only when justified, with clear metric titles and independently appropriate ranges.
-   Label logarithmic scales explicitly; handle zero values without inventing positive observations.
-   Keep zero-value markers visible at the baseline without changing the underlying values.

## 5. Data labels and annotations

-   Adapt label positions to filtered data, marker size and available space.
-   Keep bubble labels close to marker edges (approximately 6--10 pixels where practical); allow diagonal positions.
-   Avoid overlaps with markers, other labels and axes. Benchmark lines may be crossed when this improves readability.
-   Reserve room for benchmark text, extending the axis range when appropriate; omit redundant benchmark numbers if the tooltip or axis conveys them.
-   Avoid duplicate labels. Hide labels that cannot fit legibly while preserving the information in tooltips.
-   Use readable contrasting text on colored marks and cells.

## 6. Chart-specific standards

| Chart | Requirements |
| --- | --- |
| Line | Visible markers, appropriate scales, gaps for undefined values. |
| Bar | Readable categories, adequate outside-label space, reasonable thickness for sparse selections. |
| Stacked bar | Legible segment values and totals; suppress duplicate labels for single-category selections. |
| Diverging bar | Clearly explained independent scales, visible categories, vertical metric tooltips. |
| Bubble | Adaptive nearby labels, consistent size encoding, visible zero markers, readable benchmarks. |
| Heatmap | Legible cell values, contrasting text, compact colorbars, wrapped category names; distinguish missing from zero. |
| Donut | Category names in legend, percentages inside slices where legible, full details on hover. |
| Treemap | Minimum readable label size; tooltip-only details for small rectangles. |
| Dual axis | Clearly identified metrics and sensible scales, including zero-only cases. |
| Scenario | Visible retained/removed percentages where space permits, thresholds and explanatory annotations. |

## 7. Tooltips

-   Use a consistent vertical structure: named category or time period followed by one named metric per line.
-   Format counts with thousands separators, monetary values with currency symbols and rates with percentages.
-   Preserve meaningful precision independent of compact axis formatting.
-   Remove unexplained numbers, duplicate information and default trace names.
-   Include underlying volumes for rates, particularly sparse populations.
-   Retain complete information when on-chart labels are suppressed.
-   Distinguish undefined metrics from valid zero values.

Example:

``` text
Exposure Number: 2
CTR: 0.0552%
Impressions: 867,637
Clicks: 479
Clicked impressions: 426
Converted impressions: 20
```

## 8. Filters and interactivity

-   Maintain consistent global filters across applicable pages and distinguish chart-specific controls.
-   Preserve independent analytical populations where required; clearly explain filter scope.
-   Recalculate KPIs, charts, benchmarks, legends, labels and tooltips after filtering.
-   Support single and multiple selections, combined filters, reset and empty results.
-   Preserve category colors across selections and pages.
-   Handle sparse populations gracefully and prevent stale data or annotations after navigation.
-   Reset restores the original dashboard state.

## 9. Analytical integrity

-   Compute rates from aggregated numerators and denominators, not averages of precomputed rates.
-   Use matched eligible populations for cost metrics.
-   Preserve nonadditive measures, particularly distinct reach; never sum overlapping populations as unique counts.
-   Keep measurement coverage visible and KPI definitions concise but complete.
-   Distinguish observed associations from causal effects and explain historical scenario assumptions.
-   Keep calculations separate from presentation formatting and preserve internal numerical precision.

## 10. Technical architecture

-   Separate HTML structure, CSS styling, JavaScript logic and analytical data.
-   Generate the application reproducibly from the development notebook.
-   Use shared rendering and formatting functions with explicit chart-specific overrides.
-   Integrate corrections into relevant sections rather than accumulating temporary patches.
-   Support application-only rebuilds when validated analytical exports are unchanged.
-   Use compressed analytical exports to minimize transfer size.
-   Do not expose credentials, private source data or local filesystem paths.
-   Treat all browser-delivered data as retrievable by visitors; compression is not access control. Respect applicable dataset usage terms and attribution; exclude private source data and direct identifiers from public exports.

- Document local HTTP launch and shutdown commands, browser requirements and hosted access. Explain that orchestrated builds need not keep a preview server running and that viewing the prebuilt release does not require regeneration.

## 11. Reference hierarchy and independence

- Use Notebook 05's validated `reporting_datamart/` and `reporting_validation_manifest.json` as the primary reporting reference. Check upstream validation and independently verify the relevant source populations.
- Use the project KPI dictionary and business analysis standards to establish metric definitions, eligibility, units and expected behavior. Resolve contradictions explicitly before acceptance.
- Use Notebook 06 as a secondary parity reference; matching two implementations does not prove correctness. Document intentional differences.
- Use the development phase of Notebook 07 and the generated `web_dashboard/` as the system under test. Do not import production calculation or filtering functions into the independent expected-result implementation.
- Validate read-only. Write reports, temporary data and screenshots outside the source and release directories. Do not rebuild or repair the application during the validation phase, including after notebook consolidation. Development and independent validation must remain separate execution phases.

## 12. Environment and reproducibility

Record notebook version, release fingerprint (SHA-256 of every delivered file), source manifest fingerprint, relevant source file fingerprints, execution date, package versions, browser versions, OS, memory and configuration. Use deterministic test cases and random seeds. Execute from a fresh kernel; use numbered sections, concise comments, consistent indentation, section timing and diagnostic summaries. Follow existing development standards, including the 80–100 character line-length target. Use DuckDB with bounded memory and threads; process exports individually and avoid retaining all decoded tables. Record unavailable mandatory dependencies as BLOCKED, not PASS. Optional Node.js syntax checks may be SKIPPED with justification. Use Playwright for actual browser interactions and Node.js for standalone JavaScript syntax checks where available. Close validation connections, browser contexts and temporary HTTP servers even after failures; the explicitly requested notebook preview may remain active.

## 13. Release contract and delivery integrity

Validate `index.html`, `assets/`, `data/index.json` and all referenced assets and compressed exports. Independently check manifest keys, page order, dependencies, row counts, byte sizes, filenames, gzip integrity and JSON decoding. Require exactly one compressed file per analytical table under the current release contract. Detect missing, duplicate, orphaned and stale files, unsafe paths, broken relative URLs and unintended external dependencies. Verify all required files return successful HTTP responses and expected content under a static server and a nested repository path. Confirm source and release fingerprints remain unchanged after validation.

| Page | Required exports |
|---|---|
| Executive Overview | bid_hour, imp_hour, report_reach, report_frequency, report_exposure |
| Bidding Efficiency | bid_hour, bid_price |
| Media Cost Efficiency | imp_hour |
| Inventory & Commercial Performance | inventory_placement, inventory_domain |
| Targeting Performance | technology, geography |
| Reach & Frequency | report_reach, report_frequency, report_exposure |
| Optimization Simulator | report_exposure, report_bid_scenario, report_inventory_scenario |

## 14. Source and exported data quality

Verify contract version, upstream validation flags, physical Parquet files, schemas, row counts, expected grains, dimension domains, missing values and duplicate keys. Validate monetary conventions from the manifest. Independently decode dictionary-encoded columns; check index bounds, null representation, dictionary uniqueness, column lengths, declared types, row counts and numeric precision, including JavaScript safe-integer limits. Reject invalid nonfinite numbers. Distinguish legitimate unknown categories and missing prices from defects. Check expected dates, hours, dayparts and advertiser coverage.

## 15. Independent reconciliation

Recalculate all four bidding measures and twelve impression measures directly from the reporting datamart using independent SQL. Compare all seven purpose-specific analytical exports at their complete declared grain using full outer joins or equivalent keyed comparisons. Detect missing and extra keys, duplicate grains and per-measure mismatches; report counts and representative differences. Reconcile totals, marginal dimensions and representative intersections. Independently compare the five specialized reporting exports to their source projections, including multiplicity and nulls. Do not sum non-additive reach or frequency statistics across incompatible populations. Preserve and rerun the existing 36 aggregate and 12 compression checks as regression evidence, not substitutes for keyed reconciliation.

## 16. KPI and numerical correctness

Inventory every displayed KPI, chart series, table column, tooltip and derived insight. For each, document source, grain, population, numerator, denominator, units, formatting, applicable filters and expected calculation. Validate ratio-of-sums, weighted averages, distributions, distinct populations and zero-denominator behavior. Check CTR, CPM, CPC, CPA, conversion and win rates where displayed. Verify eligible cost populations use non-null nonnegative paying prices, correct source-price divisor and CPM multiplier; distinguish missing from zero prices. Validate event counts versus clicked/converted impression counts according to each metric definition. Compare raw numeric values separately from formatted display values.

### 16.1 Numerical acceptance

- Integer counts, keys, categorical values and integer source-price totals: exact equality.
- Floating-point derived values: proposed default `abs(actual-expected) <= max(1e-9, 1e-9*abs(expected))`; define metric-specific exceptions before running tests. Never use tolerance to conceal material discrepancies.
- Displayed values: independently apply documented rounding and unit conversion; compare at displayed precision. Validate percentage points versus percentages.
- Null, zero, unavailable and undefined values are distinct. Test each explicitly. No NaN or Infinity should appear as a user-facing metric unless explicitly specified.

## 17. Filter and dimensional validation

Validate date, daypart, advertiser, exchange, creative, device_type, gender and interest_type wherever supported. Confirm manifest filter domains against source populations. Derive daypart independently: hours 0–5 Overnight, 6–11 Morning, 12–17 Afternoon, 18–23 Evening. Validate page-specific eligibility and unsupported filters; do not assume impression-only dimensions apply to bidding. Test defaults, each individual option, all/none, multiselect, date boundaries, dependent options, every supported filter pair using representative values, deterministic multi-filter intersections, empty combinations, selection-order invariance, apply/reset and navigation state. Include rare categories, high-volume categories and missing/unknown values where present. Validate every affected output and unchanged outputs where appropriate. Exhaustively test single options where feasible; document sampled combinations, coverage and exclusions rather than claiming exhaustive Cartesian coverage.

## 18. Page-level analytical acceptance

Create a traceable inventory from the current dashboard implementation before coding tests. Each visual and KPI requires default and applicable filtered checks; compare browser-rendered values and chart data to independent expectations. Validate axis units, ordering, labels, legends, hover values and explanatory text.

| Page | Required focus |
|---|---|
| Executive Overview | KPI totals, trends, coordinated trend toolbar, shared reach/frequency metrics |
| Bidding Efficiency | Bid and win populations, price distributions, bidding-compatible filters, fixed 24-hour axis |
| Media Cost Efficiency | Eligible monetary populations, cost metrics, distributions and time trends |
| Inventory & Commercial Performance | Domain and placement grains, rankings, aggregation and displayed category labels |
| Targeting Performance | Geography, technology and supported audience filters; avoid double-counting |
| Reach & Frequency | Distinct reach, frequency distributions, exposure, consistent 1–10 and 11+ buckets for frequency and exposure charts, non-additivity |
| Optimization Simulator | Independent scenario calculations, assumptions, boundaries and interpretation |

## 19. Optimization simulator

Inventory all controls, defaults, scenario tables and formulas. Independently validate bid-price, inventory and ad-exposure scenarios against their reporting inputs and documented assumptions. Check baseline reconciliation, minimum/maximum and intermediate controls, thresholds and boundary inclusivity, eligible populations, retained/excluded activity, savings, costs, denominators and rounding. Test zero and sparse populations, missing prices and ties. Verify logical bounds and monotonicity only where mathematically required. Clearly distinguish observed historical results from simulated estimates; verify illustrative values and small-sample warnings. Do not interpret simulated savings as realized savings or causal effects. Check all charts, tooltips, dual axes and scenario reset behavior.

## 20. Browser runtime and functionality

Use a local static HTTP server and Playwright with fresh browser contexts. Capture uncaught exceptions, console errors, failed requests and unexpected HTTP responses. Verify page initialization, navigation, lazy loading, loading indicators, filter controls, apply/reset, repeated navigation, refresh, rapid interactions and final-state correctness. Wait for explicit rendering completion rather than fixed sleeps where possible. Validate actual DOM values and rendered Plotly traces; do not use production helpers as the expected-value oracle. Test missing/corrupt data in an isolated temporary copy, never the release. Confirm clear failure behavior rather than silently showing stale or misleading metrics. Run JavaScript syntax validation and record browser compatibility (Chromium, Firefox and Edge where installed).

## 21. Cross-page consistency and visual acceptance

Reconcile shared metrics across pages for identical supported populations and filter contexts. Document intentional differences. Inspect full-page screenshots at desktop resolutions (proposed 1920×1080 and 1366×768), browser zoom 100% and a narrower viewport. Check responsive layout, overflow, clipping, chart labels, full advertiser names, colors, typography, contrast, keyboard access, focus visibility, legends, hover details and explanatory notes. Verify charts and controls remain usable. Record manual evidence and reviewer decisions; automated screenshots alone are not visual approval.

### 21.1 Mandatory shared visualization architecture

Design layout before constructing or rendering charts. Apply the same architecture to every page and simulator view. Do not use post-render DOM adjustments, chart-specific alignment patches, repeated Plotly relayout calls or arbitrary spacer elements to compensate for incorrect initial geometry.

- Use a shared CSS Grid row structure for paired charts, with coordinated title, subtitle, control, legend, plotting and axis-label regions.
- Keep chart titles in consistent HTML headers outside Plotly. Preserve the existing section-heading hierarchy, including Advertiser Performance Comparison; section headings are not chart titles.
- Determine header space per row from actual content. Reserve legend, subtitle and selector space only where needed. Avoid a globally oversized top margin.
- Construct paired charts with common plot heights and explicit vertical margins, accounting for tick labels, axis titles, colorbars and secondary axes. Equal container heights alone are insufficient.
- Configure Plotly domains, legend positions, axis ranges and margin behavior before rendering. Prevent automatic margin expansion from independently shifting paired plot boundaries; provide sufficient space for long labels without clipping.
- Use responsive layout profiles defined before chart construction. Reconstruct from the same layout contract when filters, metrics or viewport profiles change; do not repair geometry after rendering.
- Preserve chart types, colors, analytical calculations and supported interactions unless a separately documented change is approved.

### 21.2 Layout profiles

| Chart configuration | Required construction rule |
|---|---|
| Standard paired charts | Compact shared header and identical vertical plot geometry |
| Legend-bearing charts | Coordinated legend region with no title overlap |
| Subtitle-bearing charts | Shared subtitle region, compact spacing |
| Charts with selectors | Coordinated control region before the plots |
| Heatmap and scatter | Identical upper and lower plotting boundaries; adequate colorbar and label space |
| Dual-axis charts | Explicit space for both axes and their titles |
| Full-width charts | Independent compact profile, without unnecessary reserved header space |
| Narrow stacked charts | Consistent individual spacing; side-by-side alignment tests not applicable |

Maintain a registry of every chart and its row, layout profile, expected geometry and applicable controls. Define compact title-to-plot spacing budgets per profile before implementation. A profile must not reserve unused header space except where necessary to align a paired chart with actual header content.

### 21.3 Rendered geometry acceptance

Use Playwright to measure actual HTML and Plotly geometry in CSS pixels after rendering completes and fonts are ready. Measure title and header bounding boxes, actual plot rectangles (not outer containers), axis titles, legends, annotations and visible text. Plotly resolved layout geometry may supplement DOM measurements. Do not modify the rendered application to make a test pass.

| Requirement | Acceptance criterion |
|---|---|
| Adjacent chart titles | Top positions differ by no more than 2 CSS px |
| Upper plot boundaries | Differ by no more than 2 CSS px |
| Lower plot boundaries | Differ by no more than 2 CSS px |
| Plot heights | Differ by no more than 2 CSS px |
| Title-to-plot distance | Difference no more than 2 CSS px for paired titles; within the approved row profile budget |
| Axis title alignment | Comparable axis-title positions within 2 CSS px where applicable |
| Header whitespace | No unexplained gaps; comply with declared compact spacing budgets |
| Text and legend overlap | No unintended overlap or clipping |
| Axis labels | No duplicate rounded tick labels, missing required categories or clipped endpoints |
| Filter and metric changes | All applicable geometry criteria remain satisfied |
| Responsive layout | All applicable criteria satisfied at supported viewport sizes |

The 2 CSS px tolerance is a proposed engineering threshold adopted for the next implementation; verify its practicality across supported browsers. Define exact spacing budgets before testing, not after observing failures. Where zero baselines are semantically appropriate, align them with the plot boundary; do not force zero-based ranges for metrics where this would misrepresent the data. Use explicit axis padding and readable tick precision. Retain undefined metrics as unavailable, not zero.

### 21.4 Visual regression coverage

Test every chart on all seven pages and all three simulator views. Include default, single-advertiser, multiple-advertiser, narrow date, device-only, sparse and empty selections where applicable, all local metric selectors, reset and navigation. Use representative combined filters and supported viewport profiles; document coverage and exclusions. Include the previously observed regressions: excessive title-to-plot gaps, inconsistent paired plot boundaries, overlapping legends and subtitles, scatter-label collisions, missing hour-axis endpoint 24 (axis endpoint only, not a new observation), frequency categories 1–10 and 11+, and redundant decimal zeros for exact 100% shares.

Capture screenshots and measured geometry with stable chart and scenario identifiers. Report expected and actual coordinates, differences, failed requirements and screenshot references. Detect unintended overlaps using visible text bounds where feasible; review complex scatter annotations, heatmaps and overall aesthetics manually. Automated geometry checks and screenshots do not establish visual approval by themselves. A chart with correct data but failed mandatory layout checks must not be marked visually accepted.

## 22. Performance and publication readiness

Measure cold and warm initialization, page navigation, filter-to-render latency, network bytes, release size and browser memory where supported. Record hardware, browser, cache state and network conditions. Use repeated runs and report median and maximum (or p95 with sufficient repetitions). Establish explicit performance budgets after measuring the baseline; do not claim a pass against an undefined budget. Test nested GitHub Pages paths, case-sensitive filenames, static hosting, direct entry, refresh and incognito access. Publish only the accepted release directory. Review browser-delivered aggregates for sensitive fields and unintended disclosure; browser-delivered data is publicly accessible. Respect applicable source usage terms and attribution. Perform post-deployment smoke tests against the actual public URL and verify release fingerprints where practical.

## 23. Test registry and evidence

Assign stable IDs by category (ENV, SRC, REL, EXP, REC, KPI, FLT, P01–P07, SIM, CROSS, UI, VIS, PERF, DEP). Record test ID, requirement, page/table, scenario and filter state, severity, method, expected result, actual result, tolerance, status, duration, diagnostics and evidence path. Maintain coverage mapping from every inventory item to tests. Statuses: PASS, FAIL, BLOCKED, SKIPPED, NOT_RUN, NOT_APPLICABLE (with justification). Severity: Critical (incorrect or unsafe release), Major (material functionality or analytical defect), Minor (non-material usability defect). Unexpected exceptions must be recorded, not suppressed. Critical prerequisite failures block dependent tests; continue independent tests where safe. Report all status counts and denominators, not only pass rate.

## 24. Acceptance gates and regression

Pre-publication requires all mandatory data, reconciliation, KPI, filter, simulator, runtime, functional and rendered geometry tests to pass; no unresolved critical or major defects; no missing files or unhandled JavaScript errors; all seven pages reviewed; and documented visual review and appropriate performance and public-data checks for the project scope. Mandatory blocked, skipped or unexecuted tests prevent acceptance. Minor defects require documented disposition. Repeat affected tests after each fix and run the full mandatory suite on the final frozen release. Post-deployment acceptance requires public smoke tests; do not claim those passed before publication. Record the exact accepted fingerprint, reviewer, date and limitations.

## 25. Development and revision workflow

-   Preserve the last stable notebook version and make localized, reversible changes.
-   Do not alter working analytical logic during presentation-only refinements.
-   Regression-test previously corrected charts after changes to shared functions.
-   Maintain numbered notebook sections, concise functional comments and section execution timings.
-   Keep the notebook reproducible from a fresh kernel and avoid reliance on temporary execution state.
-   Maintain independent validation logic even if development and validation are consolidated into one notebook.
-   Record validation limitations and complete applicable local checks before publication; verify hosted functionality after deployment.
- Support independent validation with `RUN_VALIDATION`, data regeneration with `REBUILD_DATA`, and preview control with `OPEN_BROWSER`. Default to full rebuild and validation. Skipped validation is not release acceptance.
- Execute build, freeze/fingerprint, read-only independent validation and final summary as distinct phases. Fix defects in the original definitions and rebuild; never repair the release during validation.
- Syntax checks alone do not establish rendering or visual quality. Inspect rendered elements, actual plot boundaries, labels, legends, tooltips and edge cases, and complement automated checks with manual visual acceptance.

## 26. Deliverables and evidence policy

- `07_Web_Dashboard_Development.ipynb` — integrated development and independent validation.
- `07_Web_Dashboard_Development_README.md` — methodology, coverage, results and limitations.
- `WEB_DASHBOARD_DEVELOPMENT_STANDARDS.md` — this unified standard.
- `web_dashboard/` — generated static release.
- `images/web_dashboard_qa/run_*/` — retained automated screenshots, outside the release; keep local unless explicitly approved for publication.
- `images/web_dashboard/` — curated portfolio screenshots.
- Retain test registry, summary, diagnostics, browser logs, fingerprints and acceptance decision as evidence; machine-readable evidence export remains a proposed enhancement where not implemented.

The separate validation notebook and its documentation are superseded. The requirements in this standard are acceptance targets, not a claim of complete implementation. Exact spacing and performance budgets, broader browser/zoom coverage, exhaustive visual inventory and hosted verification require explicit confirmation.
