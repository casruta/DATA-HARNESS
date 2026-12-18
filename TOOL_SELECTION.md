# Research tool selection

Apply this workflow at the start of research and whenever a source, method or tool fails an acceptance check. Consult the relevant entries in [the registry](tools/registry.yml). Record decisions in the adopting project's research notes.

## Research brief

Use the [research design](RESEARCH_DESIGN.md) in the project notes as the brief. State the question, intended audience, population, geography, period, measures and output. Identify the analytical purpose, such as description, association, causal inference or forecasting. Define source inclusion criteria, required coverage and what evidence would answer the question. Record uncertainty, missing evidence and known comparability limits.

Agree on a practical time or compute budget when the task requires one. Use the user's stated constraints. Ordinary selection and validation within an authorized task can proceed autonomously.

## Selection

Inventory the project's existing scripts and dependencies before adding a tool. Match the required capability to the registry. Read the documentation for the selected capability and verify current compatibility before installation. Prefer a tested existing workflow that meets the acceptance criteria. Weigh setup time, accuracy, review effort, reproducibility and operating cost together.

Record the selected tool, needed capability, reason, expected benefit, verification method and stopping condition. Add another tool when a documented evidence gap, failed check or consequential uncertainty justifies the extra work. Avoid arbitrary limits on repository count.

| Input or need | Starting workflow | Escalation condition |
| --- | --- | --- |
| Known official table | Native CSV/XLSX or official API | Missing metadata or coverage |
| Dataset discovery | Official catalogue search/API | Search coverage is insufficient |
| Digital PDF | Existing tested extractor | Unreconciled totals or ambiguous columns |
| Scanned PDF | Tested OCR and extraction | Unresolved digits, signs or layout |
| Tabular validation | Existing checks | Repeated constraints need a reusable schema |
| Statistical analysis | Method justified by the question and data | Assumptions fail or sensitivity needs investigation |

## Verification and escalation

For retrieval, retain the official URL, dataset identifier, retrieval date, release metadata and file hash. Keep revised downloads as candidate snapshots until review accepts them.

For extraction, retain page and bounding box or sheet and cell, original text, units, column headers, tool version and settings. Reconcile selected cells and totals against reviewed originals. Compare a second method when extraction ambiguity or the importance of a headline warrants independent checking. Agreement between tools still requires source verification.

For validation, check observation keys, periods, units, coverage, status and missing values. Report failures explicitly. Correct data only with source-backed reasons and retain the original observations.

For analysis, document assumptions, denominator alignment, uncertainty and sensitivity to reasonable alternative specifications. Causal questions require an identification strategy. Treat unusual values as review flags. Record any exclusion, correction or transformation and its effect on findings.

Stop tool exploration when acceptance criteria are met and material gaps are resolved or disclosed. Stop an unsuccessful escalation when further work exceeds authorized scope or resources, then report the remaining evidence needed. Follow the harness's bounded correction loop.

## Reuse across tasks

Keep a project research record containing the brief, search terms and sources screened, inclusion decisions, source versions and hashes, extraction settings, accepted schemas, methods, limitations and validation results. Reuse results when the source, scope and assumptions still match. Revalidate when any of those conditions or a relevant dependency changes.

Each handoff records the chosen tools and reasons, unresolved gaps, checks performed and reusable outputs. A tool becomes a local default only after a representative benchmark demonstrates useful performance. Record the tested version and environment. Reconsider defaults after relevant upgrades or failures.

## Registry status

`candidate` means documentation has been reviewed. `validated` requires a linked benchmark result for the stated scope and version. `deferred` means adoption depends on a demonstrated need. An empty tested version means compatibility has yet to be established. Repository documentation is evidence of capabilities; benchmark results establish fitness for a project.

## Next steps

Run the [pilot plan](benchmarks/README.md), record measured results and promote successful candidates for the tested scopes. Keep the selection guide usable while pilots are pending by following the adopting project's existing verified workflows.
