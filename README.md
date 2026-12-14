# Data Analysis Harness

A reusable workflow for turning official government data into reproducible findings, clear charts and readable reports.

The harness covers evidence review, presentation choices, analysis, editorial style and publication checks. Its sourcing rules focus on Government of Canada and Government of Alberta data.

[Read the complete harness](data-analysis-harness.md) · [Data visualization style](DATA_VISUALIZATION_STYLE.md) · [GitHub README reports](data-analysis-harness.md#github-readme-report) · [Writing and editorial rules](data-analysis-harness.md#writing-and-editorial-style) · [Adoption instructions](#use-in-a-project)

[Public records guide](PUBLIC_RECORDS.md) · [Source register](tools/sources.csv) · [Snapshot checker](tools/check_sources.py)

## Workflow

| Stage | What the harness asks you to do |
| --- | --- |
| Question and evidence | Define the question and audience. Record official sources, periods, units, coverage and data status. |
| Presentation | Choose a format suited to the comparison and apply the shared [Velocity visualization style](DATA_VISUALIZATION_STYLE.md). Obtain approval when required. |
| Analysis and output | Publish the complete GitHub report in the project README, with all final visuals, their data, and the methods and limitations needed to assess the findings. |
| Writing | State findings directly, preserve qualifications and follow the full Velocity editorial rules. |
| Review | Check sources, calculations, rendered outputs and unresolved limitations before handoff. |

## Use in a project

1. Copy `STATISTICAL_REPORTING.md`, `data-analysis-harness.md`, `DATA_VISUALIZATION_STYLE.md`, `styles/velocity.mplstyle`, `TOOL_SELECTION.md`, `tools/registry.yml`, `PUBLIC_RECORDS.md`, `tools/sources.csv`, `tools/check_sources.py`, and `benchmarks/README.md` into your project’s `docs/` directory, preserving their relative paths.
2. Add the following instruction to the project's root `AGENTS.md`.
3. Record the project's source paths, approved scope, build commands and review requirements in its local instructions.

```markdown
## Data analysis

Follow [the data analysis harness](docs/data-analysis-harness.md) for evidence,
presentation, writing and review. Apply the [public records guide](docs/PUBLIC_RECORDS.md). Before research, follow
[tool selection](docs/TOOL_SELECTION.md). Use the project-specific scope, source paths,
build commands and review requirements documented in this repository.
Use the root README as the report for analyses published on GitHub. Apply the
[data visualization style guide](docs/DATA_VISUALIZATION_STYLE.md) to final charts.
```

The adoption bundle includes the workflow, visualization style guide and preset, tool-selection guide, candidate registry, and pilot plan. The editorial rules and upstream license notice are embedded in the harness. Review updates to this repository before replacing a project's copy.

## Editorial guide

The harness includes eleven sections from the Government of Alberta's Velocity White Papers Volume Two style guide. The sections cover purpose, paper structure, voice rules, author voice, forbidden patterns, figures, tables, source fidelity, narration, cross-links and the agent checklist.

The source attribution, pinned revision and MIT notice appear alongside the copied sections. References to the original author, team and source material apply to the corresponding people and sources in the adopting project. The paper structure applies to white papers.

[Editorial rules](data-analysis-harness.md#writing-and-editorial-style) · [Original Velocity guide](https://github.com/GovAlta/THE-VELOCITY-WHITE-PAPERS/blob/ab4ce6dea46b9a02c065391797e9ffeefcd1446d/style-guide/01-style-guide.md)

## Files

| File | Purpose |
| --- | --- |
| [data-analysis-harness.md](data-analysis-harness.md) | Complete portable workflow, GitHub report requirements, and Velocity editorial rules |
| [DATA_VISUALIZATION_STYLE.md](DATA_VISUALIZATION_STYLE.md) | Main visual style reference for chart fonts, colours, layout, tables, and exports |
| [styles/velocity.mplstyle](styles/velocity.mplstyle) | Default Matplotlib settings for the Velocity chart style |
| [styles/github-dark.mplstyle](styles/github-dark.mplstyle) | Legacy Matplotlib preset for existing GitHub Dark reports |
| [AGENTS.md](AGENTS.md) | Instructions for maintaining this repository |

## Origin

The workflow was developed in the Alberta population and education spending project. This repository provides a standalone home for copying and maintaining the approved harness.

[Original harness](https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/80af25e1787bae633ebf8d694a1fbd580e400ff1/docs/data-analysis-harness.md)

## Research tools

[Selection guide](TOOL_SELECTION.md) · [Candidate registry](tools/registry.yml) · [Pilot plan and next steps](benchmarks/README.md)

Agents select tools for the question and source format, record acceptance criteria, and escalate after observed gaps. Registry candidates require project benchmarks before becoming validated defaults.
