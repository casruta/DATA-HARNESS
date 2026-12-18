# Research JSON

Use this optional format to carry the [research design](../../RESEARCH_DESIGN.md) through the [report](../research-report.md). The three starter files contain a **fictional library example**. Replace its dates, questions, sources and answers before using it for a study. Keep the project data in your project.

## Start with a plan

From the harness root, install the optional dependency in your project environment. Copy the files into a new research folder. In an adopted project, prefix tools and templates with the path to the harness, usually `docs/`.

```sh
python -m pip install -r tools/research-requirements.txt
mkdir -p my-study/research
cp templates/research/design.json my-study/research/
python -B tools/check_research.py my-study/research --plan-only
```

Write [design.json](design.json) before examining outcomes. Identify prior knowledge, inclusion and exclusion rules, units, missing records, methods and the sensitivity and independent checks to run. Give each proposed test an ID, a plausible alternative, distinguishing evidence and a rule for withholding the answer. Use dated amendments for changes and keep the earlier version. The [design schema](../../schemas/design.schema.json) lists the permitted purposes.

## Connect evidence and findings

```sh
cp templates/research/evidence.json templates/research/findings.json my-study/research/
python -B tools/check_research.py my-study/research
```

Use the same `study_id` in all three files. Keep IDs stable across revisions. The checker writes a JSON summary with the links from tests to findings to evidence. It exits with a failure on a broken link.

| File | What to enter |
| --- | --- |
| [evidence.json](evidence.json) · [schema](../../schemas/evidence.schema.json) | One ID per cited passage or table row. Give the publisher, title, public HTTPS URL, retrieval date, exact location and excerpt. Use distinct IDs for different passages of one document. Optionally include the original file’s SHA-256 and an event with actor, action, decision maker, decision and observed effect. |
| [findings.json](findings.json) · [schema](../../schemas/findings.schema.json) | One decision per planned test. Link evidence for and against, explain your assessment, confidence and remaining uncertainty. Use supported, qualified or withheld. A withheld statement records the proposition you declined to publish. |

For a claim of causal effect, describe the counterfactual and use a causal inference design. Record why an intervention contributed to an intermediate decision separately from what caused the final outcome. A later event alone cannot establish either. For a forecast, use a forecasting design. Explain searches that found no contrary evidence in the assessment. The checker cannot judge the quality of a search.

## Write and review

Use the question as the title. Draw **Introduction** from the uncertainty in the design, **Key Findings** from the ordered `key_findings` IDs, **Data** from the scope, methods and records, and **Results** from the findings and competing explanations. Use the `conclusion` IDs to resolve the opening question. Neither list can include withheld findings. Empty lists are valid during investigation. The full report still needs the [structure check](../../tools/check_structure.py).

For [endpoint comparisons](../claims.md), add `claim_ids` to the relevant findings and pass `--claims my-study/claims.json`. This checks IDs only. The existing release checker independently reconstructs the comparisons.

For a file-based release, use `RELEASE_DIR/research/` and add all three JSON paths to `reviewed_files` in `review.json` after review. The release checker detects any of these files, checks the links against the reconstructed claims and verifies the existing reviewed hashes. Projects without these files keep their existing workflow. Standalone studies can run the research checker without creating a numerical register.

A pass establishes structural consistency for the supplied records. It cannot verify quotation accuracy, whether the study found all relevant evidence, whether a label fits the wording or whether the article follows the approved text. Run the [source check](../../PUBLIC_RECORDS.md) for applicable records and ask a [reviewer](../../CRITICAL_REVIEW.md) to test the strongest inference and compare the actual report against the decisions. Never renew hashes automatically.
