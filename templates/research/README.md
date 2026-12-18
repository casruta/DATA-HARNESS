# Research JSON

Use this optional format to carry the [research design](../../RESEARCH_DESIGN.md) through the [report](../research-report.md). The three study templates start blank. Complete them in the adopting repository. The fourth file, [writing.json](writing.json), contains shared editorial guidance. Leave it in the harness. Use a separate research directory for each study.

## Start with a plan

From the harness root, install the optional dependency in your project environment. Copy the plan into a new research folder. Empty fields intentionally fail validation until you fill them in. In an adopted project, prefix tools and templates with the path to the harness, usually `docs/`.

```sh
python -m pip install -r tools/research-requirements.txt
mkdir -p my-study/research
cp templates/research/design.json my-study/research/
```

Complete [design.json](design.json) before examining outcomes. State the question, what motivates this investigation and who wants to understand the answer. The motivation can be as simple as understanding the body of data. Choose an analytical purpose independently. For `exploration`, a test's `proposition` can be an open question about coverage, definitions or patterns. Describe a possible data issue in `alternative` and state how to check it.

Identify prior knowledge, inclusion and exclusion rules, units, missing records, methods and the sensitivity and independent checks to run. Give each proposed test an ID, a plausible alternative, distinguishing evidence and a rule for withholding the answer. Use dated amendments for changes and keep the earlier version. The [design schema](../../schemas/design.schema.json) lists the permitted purposes.

Check the completed plan before collecting evidence.

```sh
python -B tools/check_research.py my-study/research --plan-only
```

## Connect evidence and findings

```sh
cp templates/research/evidence.json templates/research/findings.json my-study/research/
```

Fill the blank entries, adding one row for each new record or decision. Use the same `study_id` in all three files. Keep IDs stable across revisions. The checker writes a JSON summary with the links from tests to findings to evidence. It exits with a failure on a broken link.

| File | What to enter |
| --- | --- |
| [evidence.json](evidence.json) · [schema](../../schemas/evidence.schema.json) | One ID per cited passage or table row. Give the publisher, title, public HTTPS URL, retrieval date, exact location and excerpt. Use distinct IDs for different passages of one document. Optionally include the original file’s SHA-256 and an event with actor, action, decision maker, decision and observed effect. |
| [findings.json](findings.json) · [schema](../../schemas/findings.schema.json) | One decision per planned test. Link evidence for and against, explain your assessment, confidence and remaining uncertainty. Use supported, qualified or withheld. A withheld statement records the proposition you declined to publish. |

For a claim of causal effect, describe the counterfactual and use a causal inference design. Record why an intervention contributed to an intermediate decision separately from what caused the final outcome. A later event alone cannot establish either. For a forecast, use a forecasting design. Explain searches that found no contrary evidence in the assessment. The checker cannot judge the quality of a search.

## Prepare a writing brief

After filling the study files, run the checker. The second command prints a brief for this project to standard output.

```sh
python -B tools/check_research.py my-study/research
python -B tools/check_research.py my-study/research --writing-brief
```

The [writing guide](../../WRITING_GUIDE.md) and [writing schema](../../schemas/writing.schema.json) describe the shared instructions. The brief brings in the project's question, motivation, audience, scope and method. It includes supported and qualified findings with their evidence IDs, preserves limits and lists withheld IDs separately. Read the corresponding evidence before drafting. Use `--plan-only --writing-brief` for a brief without results. If an older design omits `motivation`, the brief shows `null`. Never infer a preferred answer from a missing motivation.

For a runnable demonstration, use `python -B tools/check_research.py tools/fixtures/research --writing-brief`. The fictional test records stay separate from the templates.

## Write and review

Use the question as the title. Draw **Introduction** from the uncertainty in the design, **Key Findings** from the ordered `key_findings` IDs, **Data** from the scope, methods and records, and **Results** from the findings and competing explanations. Use the `conclusion` IDs to resolve the opening question. Neither list can include withheld findings. Empty lists are valid during investigation. The full report still needs the [structure check](../../tools/check_structure.py).

For [endpoint comparisons](../claims.md), add `claim_ids` to the relevant findings and pass `--claims my-study/claims.json`. This checks IDs only. The existing release checker independently reconstructs the comparisons.

For a file-based release, use `RELEASE_DIR/research/` and add all three JSON paths to `reviewed_files` in `review.json` after review. The release checker detects any of these files, checks the links against the reconstructed claims and verifies the existing reviewed hashes. Projects without these files keep their existing workflow. Standalone studies can run the research checker without creating a numerical register.

A pass establishes structural consistency for the supplied records. It cannot verify quotation accuracy, whether the study found all relevant evidence, whether a label fits the wording or whether the article follows the approved text. Run the [source check](../../PUBLIC_RECORDS.md) for applicable records and ask a [reviewer](../../CRITICAL_REVIEW.md) to test the strongest inference and compare the actual report against the decisions. Never renew hashes automatically.
