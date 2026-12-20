# Analytical & Data Engineering Development Standards

Reusable standards for analytical and data engineering portfolio projects.

Revision: December 19, 2026.

## 1. Core development principles

Prioritize, in order: analytical correctness, reproducibility, reliability, performance, readability and maintainability. Favor practical simplicity; justify additional complexity through analytical value, reliability or measurable technical improvement.

## 2. Project architecture and reproducibility

- Assign each notebook a clearly defined responsibility and allow independent execution when required inputs exist.
- Use a master notebook to execute required stages sequentially.
- Use portable paths, automatically create output directories and preserve original source datasets.
- Do not display full absolute or machine-specific paths in notebook outputs, including execution messages, tables, diagnostics and summaries. Use project-relative paths or filenames; retain absolute paths internally for processing. Review saved outputs and unexpected error traces before publication.
- Explicitly define and validate input/output dependencies, schemas, data types and analytical grain.
- Derive results from current inputs rather than historical counts or assessments.
- Avoid unnecessary external configuration and architectural complexity.
- Operational notebooks must build their deliverables from declared upstream inputs in a fresh kernel, without requiring artifacts from earlier experiments. Default to a complete build; keep optional reuse explicitly configurable.
- Keep compression benchmarks and alternative implementation experiments in separate reference notebooks, not in the operational dashboard build.

## 3. Analytical methodology

- Connect assessments to business questions, transformation decisions or validation requirements.
- Base recovery and standardization on observable evidence; avoid unsupported attribution, identities, classifications or relationships.
- Retain unknown values when reliable recovery is not possible.
- Define eligible populations, exclusions and metric denominators.
- Preserve relevant quality and recovery indicators.
- Distinguish observed relationships from causal conclusions.
- Support different compatible datasets without relying on historical findings.

## 4. Data assessment principles

Each assessment should determine a transformation methodology, validate quality or integrity, identify unexpected characteristics, discover meaningful patterns, or evaluate alternative solutions. Avoid repetitive assessments, unnecessary samples and calculations that do not influence decisions or provide insights. Keep business performance analysis separate from preparation and modeling.

## 5. Technical solution selection

- Evaluate established libraries and methodologies before developing custom implementations.
- Compare alternatives using representative data and consistent conditions.
- Consider coverage, correctness, performance, resource consumption and maintainability.
- Introduce targeted custom rules where established solutions cannot meet project-specific requirements.
- Distinguish component-level benchmarks from end-to-end performance.
- Do not equate classification coverage or agreement with verified accuracy.

## 6. Performance optimization

- Avoid unnecessarily large in-memory datasets; use memory-aware processing.
- Materialize intermediate results selectively and reuse expensive analytical results.
- Avoid repeated scans, joins and aggregations that provide no additional value.
- Configure appropriate memory and thread limits.
- Record meaningful subsection, section, notebook and pipeline execution times.
- Verify that optimization preserves analytical correctness.
- Retain historical benchmarks in dedicated technical case studies.

## 7. Resource management

- Use clearly identified, notebook-specific temporary resources; remove only resources owned by the current process.
- Close database connections and clean up unnecessary intermediate tables, temporary databases and spill files.
- Retain required analytical deliverables and useful monitoring information without unnecessary persistent log files.
- Prevent dependent stages from executing after a failure.

## 8. Pipeline orchestration and execution monitoring

| Component | Requirement |
|---|---|
| Current notebook and section | Identify the active notebook and processing section or cell. |
| Live output | Display execution messages as they become available. |
| Heartbeat | Provide periodic waiting and elapsed-time updates; do not imply measured completion percentage. |
| Stage completion | Report completion and validation status accurately. |
| Runtime | Report individual stage and total pipeline execution times. |
| Errors | Identify failures and stop dependent stages. |
| Output preservation | Retain completed notebook outputs and available diagnostics. |
| Final summary | Provide a separate, easily accessible execution summary. |

## 9. Code organization and formatting

Code should be compact without sacrificing readability.

Main section separator:

```python
# ============================================================
# 1. PIPELINE CONFIGURATION
# ============================================================
```

Subsection separator:

```python
# ------------------------------------------------------------
# 1.1 Validate source datasets
# ------------------------------------------------------------
```

- Use consistent hierarchical numbering and descriptive variable, function and table names.
- Keep code concise and readable across Python, SQL, HTML, CSS and JavaScript. Group related statements together and avoid unnecessary vertical expansion.
- Never use consecutive blank lines. Use at most one blank line between logical blocks where it improves readability; avoid unnecessary blank lines between SQL clauses.
- Remove unnecessary whitespace inside function calls. Target 80–100 characters per line, including indentation and comments; keep lines at or below 100 characters wherever technically feasible. Break complex expressions at logical boundaries while keeping simple statements compact. Preserve literal strings and semantics when wrapping code.
- Apply line-length, indentation, operator-spacing and logical-grouping conventions across Python, SQL, HTML, CSS and JavaScript, including embedded source strings. Avoid horizontal scrolling in implementation cells under normal notebook viewing conditions. Resolve excessive line lengths in the source rather than hiding scrollbars. Document justified exceptions.
- Use consistent indentation and centralize shared configuration and reusable functions.
- Preserve readable SQL clause structure and logical grouping.
- Explain purpose, reasoning and important decisions in comments rather than restating code.
- Organize imports consistently and preserve implementation logic during formatting changes.

### Functional comments and learning-oriented readability

- Introduce each major functional block with a concise comment explaining what it does and how it contributes to the implementation. Use additional comments for non-obvious methodology, assumptions and technical or analytical decisions.
- Organize comments to help readers unfamiliar with a language understand the implementation and modify it independently. Avoid line-by-line narration, obvious assignments and redundant explanations.
- Treat descriptive subsection headings as functional comments. Do not repeat a heading in an immediately following comment; consolidate overlapping descriptions into one concise, informative heading.
- Preserve additional comments only when they provide distinct context, explain non-obvious logic, assumptions, methodology or implementation decisions, or clarify analytical safeguards.
- Apply these rules consistently across Python, SQL, HTML, CSS and JavaScript, including embedded source strings. Review comments during each revision and remove duplicated, obsolete or self-evident explanations without changing executable logic.
- In Python and SQL, identify data extraction, transformations, aggregations, validation, compression, export and resource management blocks as applicable.
- In HTML, identify structural blocks such as navigation, filters, main content, chart containers and external dependencies.
- In CSS, identify shared typography and colors, layout, navigation, cards, chart spacing and responsive behavior.
- In JavaScript, identify data loading and decompression, state management, filtering, KPI calculations, chart construction, event handling and optimization logic. Explain important analytical safeguards, such as counting overlapping costs only once.
- Group related chart configuration properties and nested expressions logically. Keep comments concise, accurate and consistent with the current implementation.

### Integrated implementation and revisions

- Incorporate approved changes directly into the responsible implementation sections and original source definitions. Do not append separate correction cells, temporary patches, duplicate definitions or post-generation modifications to compensate for earlier implementation decisions.
- Maintain a single authoritative implementation for each component, including shared HTML, CSS and JavaScript definitions. Use intentional, centralized styling rather than accumulating corrective overrides.
- Develop related layout elements together, including titles, legends, filters, charts and spacing. Preserve approved reference designs and analytical behavior; verify alignment, readability and absence of overlap in the rendered dashboard.
- Ensure the operational notebook generates the complete revised deliverable in one execution from a fresh kernel using declared upstream inputs, without requiring manual corrections or previous generated dashboard files.
- Apply this approach consistently across all dashboard pages and future notebook revisions. Validate affected components and check for regressions before considering changes complete.

## 10. Notebook documentation

| Level | Content |
|---|---|
| Notebook introduction | Objectives, scope, inputs, methodology, architecture, expected deliverables and Quick Execution Instructions (prerequisites, configuration, execution order and output locations). |
| Main section introduction | Analytical rationale, assessment methodology, technical decisions and transformation rules. |
| Implementation subsections | Numbered titles and concise objectives in opening code comments, readable code and generated results. No separate introductory Markdown heading or objective cell. Retain additional explanations for complex logic where necessary. |
| Section summary | Consolidated, dynamic analytical findings and implications where warranted. |
| Final notebook summary | Separate code cell at the end, after validation and cleanup, reporting current results, validation, deliverables and execution time. |

- Keep methodology, analytical rationale, transformation rules, workflow and schema diagrams, and references in static Markdown. Preserve headings for substantive documentation sections, but do not duplicate implementation section numbers or titles in separate Markdown cells before code.
- Keep descriptive Markdown concise, informative and non-repetitive. Avoid lengthy introductions, redundant explanations and extensive bullet lists in sections and subsections. Prefer short paragraphs and compact tables where they improve readability.
- Apply conciseness to descriptive narrative only. Preserve meaningful architecture, workflow and data model diagrams, visualizations, analytical results, summary tables, validation results, business findings, insights and recommendations. Retain the methodology and assumptions needed for reproducibility; do not reduce analytical completeness or useful visual documentation.
- Start each notebook’s internal section numbering at 1, independently of its pipeline stage number.
- Measure actual elapsed time using a monotonic timer such as `time.perf_counter()`. At the end of every implementation section, print its section number, full descriptive title and elapsed time in seconds to two decimal places. Apply the same convention to separately executed implementation subsections.
- Record total notebook execution time in the final summary. Preserve completed timings so rerunning the summary does not repeat processing or inflate the recorded build time.

Example timing and formatting convention:

```python
# 1. Environment Setup and Configuration
# Objective: Initialize dependencies and project configuration.
import time
from pathlib import Path

section_start = time.perf_counter()
OUTPUT_DIR = Path.cwd() / "dashboard"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("1. Environment Setup and Configuration — "
      f"Execution time: {time.perf_counter() - section_start:.2f} sec")
```
- Generate numerical results and data-dependent conclusions from current execution variables; reuse existing results rather than repeat expensive queries.
- Display result tables once; avoid duplicating generated tables in static Markdown.
- Disable fixed-height output scrolling for notebook code cells and save the notebook with outputs expanded. Ensure implementation cells do not require horizontal scrolling under normal viewing conditions; verify this in the intended notebook environment. Display complete analytical summary tables without requiring readers to scroll within individual output areas.
- Avoid Pandas row truncation for intended summary tables; use bounded samples or aggregated summaries for large raw datasets rather than displaying entire event populations.
- Consolidate subsection summaries at the main section level without losing important analytical findings.
- Preserve useful numerical diagrams dynamically where appropriate.
- Avoid historical disclaimers and outdated numerical findings throughout operational notebooks; keep relevant historical benchmarks in dedicated case studies.
- Make summary cells independently rerunnable after successful execution without repeating data processing. Do not report success if validation or cleanup failed.

**Documentation explains why; code implements how; outputs demonstrate what was found; analytical conclusions explain what it means.**

- For generated applications, include explicit launch and shutdown instructions in a final Markdown cell after the execution summary and in relevant READMEs. Distinguish generation from persistent server startup and specify runtime dependencies and whether regeneration is necessary.

## 11. Validation and quality assurance

| Area | Requirement |
|---|---|
| Inputs | Verify required files, schemas and structures. |
| Record reconciliation | Confirm expected population preservation. |
| Integrity | Validate uniqueness, relationships and referential integrity. |
| Transformations | Verify recovery, consolidation and standardization outcomes. |
| Metrics | Reconcile measures against eligible source populations. |
| Exports | Verify physical output files, schemas and record counts. |
| Dependencies | Ensure functions, variables and SQL structures exist before use. |
| Edge cases | Support empty results and unexpected compatible distributions. |
| Independent execution | Validate execution from a fresh kernel. |
| Documentation | Ensure explanations accurately reflect implementation. |
| End-to-end validation | Confirm successful execution of the complete pipeline. |

Before release, audit every implementation cell across all embedded languages for line length, indentation, consecutive blank lines, logical grouping and meaningful functional comments, including duplicated subsection headings and redundant explanations. Programmatically identify lines exceeding 100 characters and resolve avoidable exceptions. Inspect rendered notebook cells for horizontal scrolling and expanded outputs. For formatting-only revisions, compare parsed code or equivalent semantic representations where practical, validate syntax, and perform regression checks to preserve calculations, approved designs and interactive behavior. Report remaining exceptions and untested conditions explicitly.

Static code validation is not equivalent to successful runtime validation. Clearly disclose untested changes and validation limitations.

## 12. GitHub documentation and presentation

Provide a main `README.md` with project objectives, business relevance, architecture, execution instructions, technologies, key findings, limitations and links to detailed stage documentation and this `DEVELOPMENT_STANDARDS.md` file.

Include reproducible implementation and detailed stage READMEs describing analytical discoveries, technical decisions, validation results and deliverables. Use relative links for repository navigation.

Example repository structure (programmatic advertising project):

```text
README.md
DEVELOPMENT_STANDARDS.md
00_Run_Pipeline.ipynb
01_Data_Preprocessing_and_Load.ipynb
02_Data_Quality_and_Standardization.ipynb
03_Data_Modeling.ipynb
01_Data_Preprocessing_and_Load_README.md
02_Data_Quality_and_Standardization_README.md
03_Data_Modeling_README.md
```

## 13. Continuous improvement

Evolve these standards through practical project experience. Support technical improvements with evidence, document them appropriately and incorporate them into future projects when applicable.
