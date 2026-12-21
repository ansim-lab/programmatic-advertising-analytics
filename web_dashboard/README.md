# Programmatic Advertising Analytics & Optimization — Web Dashboard

An interactive, browser-based dashboard for exploring historical programmatic advertising performance and evaluating optimization scenarios.

## 1. View the dashboard

**[Launch Interactive Web Dashboard](https://ansim-lab.github.io/programmatic-advertising-analytics/web_dashboard/)**

The standalone web dashboard is published on GitHub Pages. Explore all seven interactive analytical pages, filters, and historical optimization scenarios directly in your browser.

No installation, source dataset, database, or notebook execution is required.

## 2. Run locally

Download or clone the repository and retain the complete `web_dashboard/` directory. With Python 3 installed, open a terminal in the repository root and run:

```bash
cd web_dashboard
python -m http.server 8000 --bind 127.0.0.1
```

Open <http://localhost:8000/> in a modern browser supporting JavaScript and the `DecompressionStream` API (for example, a current Chrome, Edge or Firefox release). Keep the terminal running while using the dashboard. Press `Ctrl+C` to stop the server.

No additional Python packages are required. Do not open `index.html` directly from the filesystem: browser restrictions may prevent loading the analytical data. If port 8000 is occupied, choose another port and update the browser URL accordingly.

## 3. Dashboard pages

| Page | Analytical focus |
|---|---|
| Executive Overview | Overall performance and trends |
| Bidding Efficiency | Auction participation, win rates and bid pricing |
| Media Cost Efficiency | Media costs and cost efficiency |
| Inventory & Commercial Performance | Placement and domain performance |
| Targeting Performance | Technology and geographic performance |
| Reach & Frequency | Audience reach and exposure distribution |
| Optimization Simulator | Bid, exposure and inventory scenarios |

Use the available filters and page-specific controls to explore performance. Filter availability varies with the analytical grain of each page.

## 4. Standalone architecture

```text
web_dashboard/
├── index.html
├── assets/
│   ├── ansim.png
│   ├── dashboard.css
│   ├── dashboard.js
│   └── plotly.min.js
├── data/
│   ├── index.json
│   └── compressed analytical exports
└── README.md
```

HTML, CSS, JavaScript and local Plotly assets provide the interface. Dictionary-encoded, gzip-compressed analytical exports supply the data. Filtering, chart rendering and scenario calculations take place in the browser. Keep all files and relative directory relationships intact.

## 5. Rebuild and validation (optional)

The prebuilt dashboard does not require the original iPinYou dataset, reporting datamart, Jupyter, Streamlit or any project notebook.

| Activity | Required inputs or stage |
|---|---|
| View or run the prebuilt dashboard | Complete `web_dashboard/` directory |
| Rebuild the dashboard | Validated Notebook 05 reporting datamart, branding asset and Notebook 07 |
| Independently validate a generated dashboard | Reporting datamart, generated dashboard, branding asset and Notebook 07 (`REBUILD_DATA=False`, `RUN_VALIDATION=True`) |

Notebook 06 (Streamlit) is a separate delivery option. Independent validation is integrated into Notebook 07 and is not a runtime dependency. Notebook 00 generates the dashboard without keeping a preview server running; follow Section 2 to launch it after execution. See the [main project README](../README.md) for full pipeline instructions and stage documentation.

## 6. Interpretation and limitations

The dashboard describes historical advertising performance. Optimization scenarios are sensitivity analyses, not causal estimates or guaranteed future savings. User identifiers serve as reach proxies. Browser-delivered analytical exports are accessible to visitors; the original event-level dataset is not redistributed. This independent, non-commercial portfolio uses derived aggregates from the [iPinYou competition dataset](https://contest.ipinyou.com/). All rights to the original dataset remain with their respective owners.

## 7. Development and AI Collaboration

This project was developed in collaboration with ChatGPT, combining human-led analytical design, business expertise, and decision-making with AI-assisted code development, optimization, testing, and documentation.

The project demonstrates how human expertise and generative AI can work together to develop a comprehensive, reproducible analytical solution.
