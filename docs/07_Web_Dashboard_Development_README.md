# Programmatic Advertising Analytics & Optimization
## 07 — Web Dashboard Development and Validation

### 1. Objective

Develop and independently validate a standalone interactive HTML dashboard from the validated reporting datamart, suitable for static hosting and local browser access without a database or analytical backend.

### 2. Architecture

```text
Notebook 05 — Validated reporting datamart
    → Purpose-specific aggregate extraction and reconciliation
    → Dictionary-encoded JSON and lossless gzip compression
    → HTML / CSS / JavaScript and local Plotly assets
    → Interactive browser dashboard
    → Independent source reconciliation and browser validation
    → QA evidence and consolidated summary
```

Notebook 06 (Streamlit) is a separate delivery implementation. Independent quality assurance is integrated into Notebook 07 as a separate read-only phase; neither notebook is a runtime dependency.

### 3. Analytical pages and dependencies

| Page | Analytical tables |
|---|---|
| Executive Overview | bid_hour, imp_hour, report_reach, report_frequency, report_exposure |
| Bidding Efficiency | bid_hour, bid_price |
| Media Cost Efficiency | imp_hour |
| Inventory & Commercial Performance | inventory_placement, inventory_domain |
| Targeting Performance | technology, geography |
| Reach & Frequency | report_reach, report_frequency, report_exposure |
| Optimization Simulator | report_exposure, report_bid_scenario, report_inventory_scenario |

The dashboard uses page-specific analytical populations and filters. Executive Overview displays total media cost rounded to whole USD; detailed pages and calculations retain their existing precision.

### 4. Release structure

```text
web_dashboard/
    index.html
    assets/
        ansim.png
        dashboard.css
        dashboard.js
        plotly.min.js
    data/
        index.json
        [12 compressed analytical files]
```

The branding image is copied from `images/Ansim Analytics Orbit Logo.png`. The manifest describes the analytical exports and their delivery configuration. No intermediate uncompressed JSON directory is retained.

### 5. Execution options

**[Launch Interactive Web Dashboard](https://ansim-lab.github.io/programmatic-advertising-analytics/web_dashboard/)**

The standalone web dashboard is published on GitHub Pages and can be accessed directly in a browser without local installation, source data downloads, or notebook execution.

**Run the prebuilt dashboard locally:** Download the complete `web_dashboard/` folder. From the project root, run:

```bash
cd web_dashboard
python -m http.server 8000 --bind 127.0.0.1
```

Open <http://localhost:8000>. Keep the terminal running; press Ctrl+C to stop it. No analytical packages, reporting datamart or notebook execution are required. Use a modern browser rather than opening the HTML directly through a file URL.

**Rebuild:** Ensure Notebook 05 has produced `reporting_datamart/` including `reporting_validation_manifest.json`, and that the logo is available. Use a Python kernel with DuckDB, pandas, NumPy, Plotly and IPython. Open Notebook 07 inside the project, restart the kernel and run all cells. Set `REBUILD_DATA = True` for a fresh build or `False` for visual-only regeneration using existing validated exports. Reuse mode still requires the upstream manifest and logo. `OPEN_BROWSER` controls automatic preview opening. Keep the kernel running for the notebook-hosted preview. Install PyArrow and Playwright for independent validation, including Chromium:

```bash
python -m pip install pyarrow playwright
python -m playwright install chromium
```

Node.js is optional for standalone JavaScript syntax checking. When unavailable, the syntax check is explicitly skipped; browser-based JavaScript validation is included when `RUN_VALIDATION=True`.

| REBUILD_DATA | RUN_VALIDATION | Purpose |
|---|---|---|
| True | True | Default: full rebuild and independent validation |
| False | True | Reuse exports and independently validate |
| False | False | Rapid presentation-only development |
| True | False | Regenerate exports without independent validation |

Skipped independent validation is not release acceptance. `OPEN_BROWSER=True` is the interactive default. The saved production notebook uses all three flags set to `True`; the final orchestrated execution used a full rebuild with validation enabled and automatic browser opening disabled. Notebook 00 does not keep the preview server running after its child kernel exits. Use the local HTTP commands above after orchestration.

### 6. Integrated independent validation

Sections 1–8 build and summarize the release. Sections 9–28 independently validate the generated release against Notebook 05, without importing production calculations as the expected-result oracle. DuckDB reconstructs reference populations and compares exported records at their declared grain, including multiplicity. Playwright launches Chromium against a local HTTP server and checks rendered KPIs, representative filter combinations, selected chart traces, simulator results and SVG text geometry. Undefined ratios remain unavailable rather than zero. The test registry retains identifiers, descriptions, expected and actual results, severity, status, diagnostics and elapsed time.

### 7. Recorded execution results — December 20, 2026

**Final full pipeline run (Notebook 00, stage 07)**

| Metric | Result |
|---|---:|
| Aggregate reconciliation | 36/36 |
| Lossless compression | 12/12 |
| Independent validation | 74/74 |
| Reconciled analytical records | 3,726,093 |
| Release files / size | 18 / 26.04 MiB |
| Compressed data and manifest | 20.3462 MiB |
| Build time | 240.30 sec |
| Independent validation time | 360.15 sec |
| Combined execution | 600.11 sec |
| Stage wall time | 10.06 min |
| QA screenshots | 32 |

All independent checks passed. Component timing scopes differ slightly from the combined measurement.

**Earlier standalone development benchmarks**

| Metric | Full rebuild (v96) | Reuse and validation (final v97) |
|---|---:|---:|
| Aggregate reconciliation | 36/36 passed | Prior 36/36; not rerun |
| Lossless compression | 12/12 passed | Not rerun |
| Independent checks | 74/74 passed | 74/74 passed |
| Unsuccessful independent checks | 0 | 0 |
| Reconciled analytical records | 3,726,093 | 3,726,093 |
| Release files | 18 | 18 |
| Release size | 26.04 MiB | 26.04 MiB |
| Reported build time before build summary (sec) | 183.25 | 1.73 |
| Independent validation including summary (sec) | 303.45 | 301.90 |
| Reported combined execution (sec) | 486.39 | 304.37 |
| Reported combined execution (min) | 8.11 | 5.07 |

The full build recorded 20.343 MiB of compressed data and manifest. These are saved notebook results, not a new execution or hosted benchmark. Timing labels reflect the notebook's different timing scopes; rounded component values need not sum to the combined figure. Reconciled records are analytical export rows, not unique users or raw auctions. Quick development mode was also tested in v96 with independent validation explicitly skipped.

| Code | Validation category | Passed (final run) |
|---|---|---:|
| APP | Application initialization | 1 |
| ENV | Browser environment | 1 |
| EXP | Release and exported data integrity | 13 |
| FLT | Filter and navigation validation | 4 |
| KPI | Analytical reference and population checks | 5 |
| P01 | Executive Overview | 2 |
| P02 | Bidding Efficiency | 3 |
| P03 | Media Cost Efficiency | 3 |
| P04 | Inventory & Commercial Performance | 2 |
| P05 | Targeting Performance | 2 |
| P06 | Reach & Frequency | 2 |
| P07 | Optimization Simulator | 5 |
| REC | Independent data reconciliation | 12 |
| SEC | Public release safety inventory | 1 |
| SRC | Source datamart contract | 10 |
| VIS | Responsive layout and performance | 2 |
| XPG | Cross-page and cross-table consistency | 6 |
| | **Total** | **74** |

### 8. Screenshot evidence

The final orchestrated validation run retained 32 screenshots under `images/web_dashboard_qa/run_*/`: 21 default page screenshots across 1366 × 768, 1920 × 1080 and 2560 × 1440 CSS pixels, ten filtered page screenshots and one inventory-conversion scenario screenshot. Each run has a separate folder outside the release. Keep automated QA screenshots separate from curated portfolio screenshots in `images/web_dashboard/`; excluding QA folders from Git is recommended. Earlier supplied screenshots were reviewed for desktop presentation; the final run screenshots have not been manually reviewed. Minor label crowding was accepted without redesign.

### 9. Interpretation and publication limitations

The 74 passing checks establish agreement within the implemented scope, not exhaustive filter, chart, browser, device or geometry coverage. The unified standards describe broader acceptance requirements; full compliance is not established by this run. The inventory simulator has independent advertiser controls; verify the selected scenario population when reviewing screenshots with different global sidebar selections. Node.js was unavailable and its optional syntax check was skipped. Chromium validation passed. The public release inventory check screens for specified direct identifiers and unintended files; it does not establish complete anonymity. Browser-delivered aggregates remain downloadable. The standalone web dashboard has been successfully published on GitHub Pages. Manual post-deployment functionality checks passed across all seven analytical pages, including chart rendering, interactive filters, reset functionality, navigation, and the Optimization Simulator. Optimization scenarios are historical sensitivity analyses, not causal estimates or guaranteed savings; operational changes require controlled testing.

This independent, non-commercial portfolio project uses the publicly available [iPinYou Global RTB Bidding Algorithm Competition Dataset](https://contest.ipinyou.com/). The original dataset is not redistributed. The dashboard presents derived analytical aggregates, visualizations and historical optimization scenarios. All rights to the original dataset remain with their respective owners.

See [Development Standards](DEVELOPMENT_STANDARDS.md) and [Web Dashboard Development and Validation Standards](WEB_DASHBOARD_DEVELOPMENT_STANDARDS.md).

### 10. Development and AI Collaboration

Developed in collaboration with ChatGPT, combining human-led analytical design and business decision-making with AI-assisted implementation, optimization, testing and documentation.
