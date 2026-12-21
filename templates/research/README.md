# Research JSON

Use one research directory per study. The eight blank templates carry the [research design](../../RESEARCH_DESIGN.md) through independent review and into the [report](../research-report.md). Keep the shared [writing guidance](writing.json) in the harness. Set the motivation, question, audience and scope in each study.

**Upgrading a three-file study** — Use `--draft` to check existing links while you migrate. For release, add discovery, provenance, challenge, robustness and review records, then complete the source and confidence assessments. Preserve the original plan if available. If it is missing, document what you already know and start a dated reassessment. Never backdate a plan or invent a review. Projects outside the research JSON workflow can continue using the existing release adapter.

## Start with a plan

Run these commands from the harness root with Python 3.11. In an adopting repository, prefix `tools/` and `templates/` with the harness path, usually `docs/`. Use a new directory for the initial copy.

```sh
python -m pip install -r tools/research-requirements.txt
study=my-study/research
mkdir -p "$study"
cp templates/research/design.json "$study/"
```

Complete [design.json](design.json) before examining outcomes. Describe the motivation in the project’s own terms. Understanding a body of data is a valid goal. Choose the analytical purpose independently using the [design schema](../../schemas/design.schema.json). For exploration, a proposition can be an open question about coverage or patterns.

State prior knowledge, inclusion rules, missing data, methods, sensitivity checks and the independent check. Give each test a stable ID, an alternative explanation, distinguishing evidence and a reason to withhold the answer. Check and preserve the plan once before collection.

```sh
python -B tools/check_research.py "$study" --plan-only
cp "$study/design.json" "$study/original.json"
sha256sum "$study/original.json"
cp templates/research/discovery.json templates/research/evidence.json templates/research/provenance.json "$study/"
```

Keep the original in version control or another dated archive. Use one `study_id` throughout. Record design changes in chronological `amendments` with `date`, `reason`, `change` and `effect`. Retain original test IDs and mark abandoned propositions withheld.

## Collect and assess source material

| Record | What to enter |
| --- | --- |
| [discovery.json](discovery.json) · [schema](../../schemas/discovery.schema.json) | Record each search ID, date, resource, query, result and included evidence IDs. For exclusions, supply `record` and `reason`. Include searches that found nothing. Explain remaining gaps and why you stopped. |
| [evidence.json](evidence.json) · [schema](../../schemas/evidence.schema.json) | Give each passage its own ID, publisher, title, HTTPS URL, retrieval date, locator, exact excerpt and snapshot SHA-256. Assess primary or secondary status, interests, method quality, edition and revision status. Give documents that rely on the same underlying record a shared `origin_id`. |
| [provenance.json](provenance.json) · [schema](../../schemas/provenance.schema.json) | Save the `original_plan` reference. For each distinct document hash, supply a `snapshot`, a UTF-8 `transcript` and an explanation of `extraction`. A plain text source can serve both roles. Describe transformations and the computing environment. List scripts, data, outputs and notes in `artifacts` with `role` and `file`. |

Each file reference contains a relative `path` inside the study and the lowercase `sha256` of the saved bytes. Keep restricted files in an authorized workspace. The checker reads local files, verifies hashes and matches excerpts after normalizing whitespace. It reports passages, documents and declared origins separately. Compare transcripts and locators with the originals yourself.

## Arrange independent reproduction

Prepare the verifier’s materials before revealing the analyst’s findings.

```sh
python -B tools/check_research.py "$study" --replication-packet > my-study/packet.json
```

The packet lists the question, scope, method and source references. Provide it with the corresponding original files. Inspect names and descriptions for clues to the expected answer. Have the verifier record the independent result before comparing it with the analyst’s work. The command neither copies the files nor performs the independent review.

## Challenge each finding

```sh
cp templates/research/findings.json templates/research/challenge.json templates/research/robustness.json "$study/"
```

- In [findings.json](findings.json) ([schema](../../schemas/findings.schema.json)), give every test one decision. Link supporting and contrary evidence. Explain the uncertainty and rate confidence as `high`, `moderate`, `low` or `insufficient`. Assess quality, coverage, consistency, directness, robustness and causality in `basis`. Withhold findings with insufficient evidence. Qualify or withhold findings supported solely by superseded or unverified editions.
- In [challenge.json](challenge.json) ([schema](../../schemas/challenge.schema.json)), state the strongest alternative, the search IDs for contrary evidence, the assessment, what could change the conclusion and its scope limit. Include each `source_id` with its `supporting` or `contrary` role and a reason. Explain any unsuccessful search.
- In [robustness.json](robustness.json) ([schema](../../schemas/robustness.schema.json)), run at least one variation for each finding, including withheld ones. Record the primary result, alternative result, impact and resolution. For causal inference and forecasting, run at least two distinct variations per finding you intend to publish. Qualify or withhold reversed or inconclusive results. For comparable numerical estimates include `estimates` with `primary`, `alternative`, `unit` and a positive `material_change` threshold in the same unit.

For a contribution or causal effect, explain the `mechanism` with its `path`, supporting `evidence_ids` and `limit`. Separate an intermediate decision from the final outcome. A causal effect also requires a causal design and a counterfactual. A forecast requires a forecasting design.

For [endpoint comparisons](../claims.md), link every published comparison to a supported or qualified finding through `claim_ids`. Add `--claims my-study/claims.json` to the draft, review, final and writing commands. Standalone qualitative studies can omit the register.

## Verify the findings

```sh
python -B tools/check_research.py "$study" --draft
python -B tools/check_research.py "$study" --review-inputs
cp templates/research/review.json "$study/"
```

The draft checks only design, evidence, findings and their links. The second command checks all seven inputs, reports `awaiting review` and prints `inputs_sha256`. Inspect the underlying work before recording that digest in [review.json](review.json) ([schema](../../schemas/review.schema.json)). Never refresh it automatically.

Record the researcher, verifier, critic and verification date. Both reviewers must be independent of the researcher. The verifier can also act as critic except for causal inference and forecasting. For each finding, record the independent method and result, decision (`confirmed`, `resolved` or `withheld`) and resolution. For each linked claim enter `claim_id`, `start` and `end` under `comparisons`. Resolve disagreements or withhold the finding. Repeat affected checks after changes.

## Prepare a writing brief

```sh
python -B tools/check_research.py "$study"
python -B tools/check_research.py "$study" --writing-brief
```

The [writing guide](../../WRITING_GUIDE.md) and [writing schema](../../schemas/writing.schema.json) describe the shared instructions. The final brief includes the study context, supported and qualified findings, challenges, sensitivity results and limitations. Withheld findings retain their IDs, assessments, contrary evidence and uncertainty. Keep them out of `key_findings` and `conclusion`. Use `--plan-only --writing-brief` for planning or `--draft --writing-brief` during investigation. An older design without a motivation yields `null`.

Use the question as the title. Introduce the uncertainty, present the key findings, describe data and methods, then give the results and competing explanations. Return to the opening question in the conclusion. Run the [structure check](../../tools/check_structure.py) for a full report.

Run `python -B tools/check_research.py tools/fixtures/research --writing-brief` to exercise the workflow on the synthetic test records. These records do not certify a real study.

Every brief includes the shared [writing workflow](writing_workflow.json). Draft [by section](../../WRITING_GUIDE.md#draft-by-section), then use the [composition record](COMPOSITION.md) to check the actual text against a separate set of four composition records. Keep them in a sibling `composition/` directory. A research JSON release with `README.md` or `article.md` requires these records and the reviewed manuscript in `reviewed_files`.

## Release and refresh

For file-based releases, place the study in `RELEASE_DIR/research/`. Add the eight study JSON files to `reviewed_files` in the outer `RELEASE_DIR/review.json` after editorial review. Keep that publication review separate from `research/review.json`. Run `python -B tools/check_release.py RELEASE_DIR` to reconstruct numerical comparisons and check the reviewed files.

For updates, pass `--previous-study PATH_TO_PRIOR_RESEARCH` to the review, final and release commands. Use a trusted prior copy. Preserve its original plan, tests, amendments and history. When findings change, save the prior findings file inside the current study and append its `previous_findings` reference, `reason` and `effect` to provenance history. Use `--previous OLD_CLAIMS.json` separately for numerical comparisons in the release checker.

A pass establishes consistency among the supplied records. A [reviewer](../../CRITICAL_REVIEW.md) must still assess search coverage, source independence, meaning in context, reviewer independence and the final wording. Use the [public records checks](../../PUBLIC_RECORDS.md) where applicable.
