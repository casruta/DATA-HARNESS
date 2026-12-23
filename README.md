# Data Analysis Harness

Data Analysis Harness helps analysts who work with AI agents turn official Canadian and Alberta government data into findings that other people can check. It is a set of instructions your agent follows, with small Python tools that fetch data and check the work.

[Start in five minutes](#start-in-five-minutes) · [Use it in your project](#use-in-a-project) · [Read the complete harness](data-analysis-harness.md)

## What it does

Ask your agent for one step or the whole analysis:

- **Get the data.** [Search, download, clean and explain](DATA_STEPS.md) datasets from Statistics Canada, Open Alberta and Open Government Canada. The original file stays untouched, and a log records every change.
- **Test the question.** [Plan the research](RESEARCH_DESIGN.md), look for evidence on both sides and [check whether the result holds up](ROBUSTNESS.md).
- **Show the result.** Make charts in Python with a [shared visual style](DATA_VISUALIZATION_STYLE.md), then write a direct answer, a [full report](templates/research-report.md) or a [news analysis](NARRATIVE_STYLE.md#choose-the-output).
- **Check before release.** Recalculate the registered claims and [stop the release](#release-checks) if one is wrong or a reviewed file has changed.

For large tasks, the harness tells your agent when to [use subagents](SUBAGENTS.md) and how to check what they return.

## What it doesn't do

- It isn't an app. You need an AI agent that can read files and run commands, or you can run the tools yourself.
- The data tools read CSV, TSV, Excel and zip files. They don't extract tables from PDFs.
- Its checks can't prove that a sentence is true or explain why a number changed. A person still compares the writing with the evidence and decides what to publish.

## Start in five minutes

You need Git, Python 3.11 or newer and an internet connection. This example finds out how much Alberta's population grew from 2015 to 2025.

1. Get the harness and install what it needs. On Windows, activate with `.venv\Scripts\activate` instead.

    ```sh
    git clone https://github.com/casruta/data-harness.git
    cd data-harness
    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r tools/test-requirements.txt
    ```

2. Download the population table from Statistics Canada. The command prints where it saved the file.

    ```sh
    python tools/dataset.py download 17-10-0005-01
    ```

3. Keep the Alberta totals for those years. If your shell doesn't expand the `*`, use the path from step 2.

    ```sh
    python tools/dataset.py clean evidence/raw/*/17100005-eng.zip \
      --output data/population --where GEO=Alberta --where "Gender=Total - gender" \
      --where "Age group=All ages" --between REF_DATE 2015 2025 --key REF_DATE
    ```

4. Ask what the data says.

    ```sh
    python tools/dataset.py explain data/population --value value --period ref_date --group geo
    ```

The findings begin with the comparison below. Statistics Canada revises its estimates, so your figures may differ slightly.

> **Alberta:** 4,150,147 Persons in 2015 and 5,024,631 Persons in 2025, an increase of 874,484 Persons (21.1%).

To have your agent do the work, open the `data-harness` folder in it and ask a question of your own:

> Follow DATA_STEPS.md. Find official data on average rent in Alberta, download and clean it, and explain what it shows and what it can't show.

When you're ready to use the harness in your own work, [add it to your project](#use-in-a-project).

## Find a guide

- **Research:** [research design](RESEARCH_DESIGN.md), [public records](PUBLIC_RECORDS.md), [source register](tools/sources.csv) and [snapshot checker](tools/check_sources.py)
- **Charts and reports:** [visual style](DATA_VISUALIZATION_STYLE.md), [report template](templates/research-report.md) and [GitHub README reports](data-analysis-harness.md#github-readme-report)
- **Writing:** [plain language](PLAIN_LANGUAGE.md) and [editorial rules](data-analysis-harness.md#writing-and-editorial-style)

The rest of this page covers each part in more detail.

## Research answer and optional publication formats

The research serves the person asking the question. Default to a direct answer to their hypothesis: the finding, the strongest evidence on both sides, and what remains unresolved. Do not require a publication brief or publish the answer by default.

On request, present the same reviewed findings as an **Academic Paper** (the existing full report format) or **News Analysis** (subject-first headline, result first, reporting with inline sources and caveats). A style change does not change the evidence or the conclusion's strength. See [how to choose the output](NARRATIVE_STYLE.md#choose-the-output).

## Narrative articles

For a standalone essay, use the [narrative standard](NARRATIVE_STYLE.md), [citation guide](CITATION_STYLE.md) and [coherence review](COHERENCE.md). This format permits a personal opening, question headings, an evidence-led conclusion and a shorter article. Retain source and calculation checks in the adopting project. Use the data report structure for complete reports and their direct mirrors.

## Data report standard

Use the [research question as the title](PLAIN_LANGUAGE.md#data-report-structure), followed by **Introduction**, **Key Findings**, **Data**, **Results** and **Conclusion**. The [report template](templates/research-report.md) combines sources and methods in Data. Each result sits beside its evidence. The conclusion answers the question raised in the introduction. Keep disclosures in a short note after the answer.

Check the English outline with `python -B docs/tools/check_structure.py README.md` in the adopting project. Ask a [reader](templates/comprehension-review.md#data-report-review) to explain how the ending resolves the opening question. The harness README and technical documentation keep their own layouts.

## Workflow

| Stage | What the harness asks you to do |
| --- | --- |
| Article question | [Confirm the question](RESEARCH_DESIGN.md#confirm-the-article-question) before work begins. Invite the user to suggest a focus, purpose and claim to test. Use their answers directly. |
| Answer or report | [Signal whether the question needs a short answer or a full report](RESEARCH_DESIGN.md#signal-a-short-answer-or-a-full-report), with a one-sentence reason. Continue without waiting for approval. |
| Research design | [Plan the investigation](RESEARCH_DESIGN.md) before choosing tools or inspecting results. Define the question, scope, competing explanations and evidence that would change the answer. |
| Data, if asked | [Find, download, clean or explain](DATA_STEPS.md) a dataset. Keep the original file and a log of every change. |
| Large tasks | [Give long reading and separate datasets to subagents](SUBAGENTS.md). Do small tasks directly. |
| Evidence | Record sources, periods, units, coverage, exclusions and data status. Seek evidence for and against each explanation. |
| Presentation | Create figures in Python using the [Velocity White Papers style](DATA_VISUALIZATION_STYLE.md) for every analysis, including exploration. |
| Analysis and output | Keep the full report, visuals, data and methods together. Link the supporting records from a narrative article. |
| Writing | Use [complete sentences](PLAIN_LANGUAGE.md) and preserve the comparisons and qualifications readers need. |
| Review | Use the [independent review workflow](AGENT_WORKFLOW.md) to test reader understanding and verify source calculations. |

## Point-first writing

Use [first-person singular](PLAIN_LANGUAGE.md#author-voice-and-attribution) for a single author’s methods. Name the institution behind each decision and describe the outcome. [Name individuals](PLAIN_LANGUAGE.md#when-to-name-a-person) only when they help the reader. Check the wording against the scope of the question, especially when several parties share a result.

For full reports, use [compact headings](PLAIN_LANGUAGE.md#compact-headings) to name the subject. Open each section with its main point. Follow the [paragraph layout](PLAIN_LANGUAGE.md#paragraph-layout) for Markdown and web articles. Start every paragraph with the point the reader should remember. Run `python -B tools/check_openings.py path/to/README.md` to read the openings in sequence. Follow the [writing standard](PLAIN_LANGUAGE.md#write-the-point-first) and [review instructions](templates/comprehension-review.md#review-the-first-sentences). Projects upgrading an existing README release must add the reviewed outline to `reviewed_files` and complete `editorial.point_first` in `review.json` before the next release check.

## Trends and revisions

Follow the [time series and geography checks](ROBUSTNESS.md#review-annual-trends-and-changing-samples) for trend intervals, year-to-year counts, multiple comparisons, fixed geographical weights and changes to earlier findings. The adoption command includes the functions and their regression tests.

The optional [research JSON templates](templates/research/README.md) connect each planned question to source files, competing explanations, sensitivity checks and independent review. Set the motivation and audience in each project. Preserve the plan before collecting evidence. Use the [writing guide](WRITING_GUIDE.md) and shared [editorial guidance](templates/research/writing.json) to prepare a brief. Older three-file studies can use `--draft` while migrating to the eight records required for release.

Draft research articles [one section at a time](WRITING_GUIDE.md#draft-by-section). Write and revise the whole section before entering its sentences in the [composition record](templates/research/COMPOSITION.md). Introduce unfamiliar names with their role and relevance. Review each paragraph, section and manuscript, then obtain a fresh reading. For research JSON releases with a report or article, include the four composition records and the reviewed manuscript.

## Use in a project

1. Copy the files and directories in the following shell command from a reviewed commit. Run it from the harness root with the target docs directory as DEST. Compare existing project files first and preserve local source registers and project-specific material.

    ```sh
    mkdir -p "${DEST:?Set DEST to the target docs directory}"
    cp -R data-analysis-harness.md DATA_STEPS.md SUBAGENTS.md RESEARCH_DESIGN.md WRITING_GUIDE.md NARRATIVE_STYLE.md COHERENCE.md CITATION_STYLE.md LEXICON.md SEMANTIC_REVIEW.md DATA_VISUALIZATION_STYLE.md TOOL_SELECTION.md PUBLIC_RECORDS.md STATISTICAL_REPORTING.md PLAIN_LANGUAGE.md AGENT_WORKFLOW.md CRITICAL_REVIEW.md ROBUSTNESS.md styles tools benchmarks templates schemas "$DEST/"
    python -m pip install -r "$DEST/tools/test-requirements.txt"
    python -B "$DEST/tools/check_release.py"
    cp LICENSE "$DEST/DATA-HARNESS-LICENSE"
    ```

2. Add the following instruction to the project's root `AGENTS.md`.
3. If your AI tool supports subagents, [copy the agent files](SUBAGENTS.md#set-up-the-agents).
4. Record the project's source paths, approved scope, build commands and review requirements in its local instructions.

```markdown
## Data analysis

Follow [the data analysis harness](docs/data-analysis-harness.md) for evidence,
presentation, writing and review.
Before starting an article, follow [question confirmation](docs/RESEARCH_DESIGN.md#confirm-the-article-question). Wait for explicit confirmation of the question alone. Apply the user's answers directly without summarizing them or asking for approval of a brief.
Before starting research, [signal whether the question needs a short answer or a full report](docs/RESEARCH_DESIGN.md#signal-a-short-answer-or-a-full-report). Give the reason in one sentence and continue without waiting for approval.
Start research with [research design](docs/RESEARCH_DESIGN.md).
Use the [writing guide](docs/WRITING_GUIDE.md) with this project’s question, motivation and audience.
[Find the point](docs/WRITING_GUIDE.md#find-the-point) before drafting an article and start from the author's rough draft when there is one.
Draft and revise [one section at a time](docs/WRITING_GUIDE.md#draft-by-section), then record it with the [composition workflow](docs/templates/research/COMPOSITION.md). Introduce unfamiliar names at first use.
Record the plan in the project's research notes before [tool selection](docs/TOOL_SELECTION.md).
When asked to find, get, tidy or explain data, follow [the data steps](docs/DATA_STEPS.md).
Before opening a long record, or working on two or more datasets, follow [the subagent guide](docs/SUBAGENTS.md).
Apply the [public records guide](docs/PUBLIC_RECORDS.md). Use the project-specific scope, source paths,
build commands and review requirements documented in this repository.
Create figures in Python by default, including during exploration. Use the Velocity White Papers theme for every graphic. Align bar values below categories or in a right-hand column.
Keep validated chart inputs in a dedicated folder separate from raw sources.
Default to a direct research answer for the person asking. If they request
Academic Paper or News Analysis, apply [the chosen format](docs/NARRATIVE_STYLE.md#choose-the-output)
to the same reviewed evidence; do not publish without authorization.
For narrative articles, use [the essay format](docs/NARRATIVE_STYLE.md) and the
[coherence review](docs/COHERENCE.md). For complete GitHub data reports, use the root README. Follow the
[data report standard](docs/PLAIN_LANGUAGE.md#data-report-structure) and run
`python -B docs/tools/check_structure.py README.md` before publishing.
Run `python -B docs/tools/check_readability.py --check-attribution README.md`
on drafts and [resolve attribution questions](docs/templates/comprehension-review.md#review-attribution) before sign-off. Apply the
[data visualization style guide](docs/DATA_VISUALIZATION_STYLE.md) to final charts.
```

The adoption bundle includes the research design guide, report template, review tools, visualization style guide and preset, tool-selection guide, candidate registry and pilot plan. The editorial rules and upstream license notice are embedded in the harness. Review updates to this repository before replacing a project's copy.

When upgrading, migrate the full report and its translations together. Move the abstract’s answer into Key Findings, combine sources and methods under Data, and write a conclusion that revisits the introduction. Move disclosures to the closing note. Replace calls that pass `include_abstract` with `validate(text)` and repeat the review before adopting the new checker. Keep historical releases pinned to their reviewed harness.

## Release checks

Use [statistical reporting](STATISTICAL_REPORTING.md), [robustness tests](ROBUSTNESS.md) and [critical review](CRITICAL_REVIEW.md). Follow the [adapter guide](templates/claims.md) to connect project data. Run `python -B tools/check_release.py` for the harness test suite. Install `tools/test-requirements.txt` first. The command fails if missing packages cause it to skip tests. The suite tests the software only. Run the adapter on each project release in CI.

The release directory adapter treats a README as a full report. For standalone articles, connect the [coherence review](COHERENCE.md) and [semantic review](SEMANTIC_REVIEW.md) to the article build and keep the underlying data checks.

For a file-based report adapter, place observations.json (a list of objects with key, a, b and optional small_base), claims.json, headlines.txt and review.json in a release directory. Run `python -B docs/tools/check_release.py RELEASE_DIR --previous OLD_CLAIMS.json` from the project. Omit the previous file on first use. Alternatively call check(root, expected) from Python with fresh records built from the data. Keep reviewed_files in review.json as a map from relative publication paths to reviewed SHA-256 hashes. Include headlines.txt and every Markdown file in the release directory. The check stops if one is missing. To leave out a file that is not part of the publication, add its name and a reason to `excluded_files` in review.json. You cannot exclude headlines.txt, README.md or article.md. The check does not scan subfolders, so list any narrative files you keep there. Map decisions by claim ID and exact flag to a written resolution. Inspect the diff before changing hashes. Never refresh them as part of routine builds.

The check warns about numbers in reviewed Markdown files, and in extra lines of headlines.txt, that match no checked claim or move the wrong way. For example, it questions “Spending fell 90%” when the claim shows a 12.5% rise. A warning does not block the release. Compare each one with its source, then correct the article or record the evidence in the review. Run `python -B docs/tools/check_numbers.py article.md claims.json` to see the same warnings while drafting. The check skips dates, years, block quotes, single digits without a unit and a plain 0% that marks a baseline. It does not read numbers written as words or tell whether a matching number describes the right measure, place or period.

If a file is missing, the command names it and says what it should contain.

A checksum detects edits after review. It cannot establish that prose is true. Record the evidence for other numerical statements and perform a separate [reader review](templates/review.md). Keep the source checker, independent project audits and rendered output checks in the release workflow.

## Check the writing

Before approving a draft, run `python -B docs/tools/check_readability.py --check-attribution README.md`. The command asks “A group of who, or a group of what?” for unnamed groups and “Who made the decision?” when the author’s wording obscures a decision. Either prompt returns exit status 1. It recognizes common English and French phrases. Follow the [attribution review](templates/comprehension-review.md#review-attribution) to resolve each question. The regular editorial check also prints these questions. A reviewer decides whether the evidence supports the attribution.

Build a [source lexicon](LEXICON.md) before drafting. Connect the [semantic review](SEMANTIC_REVIEW.md) to the project adapter to check terminology, paragraph logic and independent readings.

Use [active voice](PLAIN_LANGUAGE.md#active-voice) whenever possible. Run `python -B docs/tools/check_readability.py --check-active-voice README.md` to inspect possible passive sentences in English or French. You can combine this option with `--check-attribution`. Voice prompts are advisory.

## AI writing review

Use the [style checks](templates/ai-writing-review.md#reading-the-style-report) to review sentence rhythm, repeated constructions, transitions and evidence. Compare with a [personal profile](templates/ai-writing-review.md#personal-writing-profile) only when independent samples are available. The optional [Pangram importer](templates/ai-writing-review.md#optional-pangram-comparison) reads local files.

Run `python -B tools/check_ai_writing.py --language en draft.md` to find stray assistant replies, citation placeholders and repetitive prose. See the [review instructions and optional local detectors](templates/ai-writing-review.md) for English and French. No classifier sets a publication label or decides whether a draft can ship.

Run `python -B docs/tools/check_readability.py README.md` from the adopting project. The JSON output lists possible fragments, unclear comparisons, unfamiliar abbreviations and long sentences. Estimated Flesch scores use English vowel groups and treat numbers as one syllable. Review the flagged passages in context. Scores and flags alone never block publication.

**Migration for existing reports.** Before the next release check, follow the [reader review template](templates/comprehension-review.md). Projects with README.md in the checked directory must include the editorial decision, verified interpretations and hashes for the report, charts, data and review notes. The release check rejects missing evidence, incomplete chart reviews and changed text. Use a project adapter for other formats. The [caption examples](benchmarks/captions.md) illustrate the difference between a fixed reference year and a year-over-year change.

## Editorial guide

The harness includes eleven sections from the Government of Alberta's Velocity White Papers Volume Two style guide. The sections cover purpose, paper structure, voice rules, author voice, forbidden patterns, figures, tables, source fidelity, narration, cross-links and the agent checklist.

The source attribution, pinned revision and MIT notice appear alongside the copied sections. References to the original author, team and source material apply to the corresponding people and sources in the adopting project. The paper structure applies to white papers.

[Editorial rules](data-analysis-harness.md#writing-and-editorial-style) · [Original Velocity guide](https://github.com/GovAlta/THE-VELOCITY-WHITE-PAPERS/blob/ab4ce6dea46b9a02c065391797e9ffeefcd1446d/style-guide/01-style-guide.md)

## Files

| File | Purpose |
| --- | --- |
| [data-analysis-harness.md](data-analysis-harness.md) | Complete portable workflow, GitHub report requirements, and Velocity editorial rules |
| [DATA_STEPS.md](DATA_STEPS.md) | Find, download, clean, explain and register a dataset with [tools/dataset.py](tools/dataset.py) |
| [SUBAGENTS.md](SUBAGENTS.md) | Decide when to use subagents, what to give them and how to [check their handoffs](tools/check_handoff.py) |
| [examples/alberta-rent](examples/alberta-rent/README.md) | See a finished report, with its original data, chart, agent handoffs and [review notes](examples/alberta-rent/review/reading.md) |
| [RESEARCH_DESIGN.md](RESEARCH_DESIGN.md) | Plan the investigation, test alternative explanations and record confidence in each claim |
| [templates/research-report.md](templates/research-report.md) | Draft a complete report from the opening question through the conclusion |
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

## Licence

You can use, change and share the harness under the [MIT licence](LICENSE). Keep the copyright and permission notice with any copy. The adoption command saves it as `DATA-HARNESS-LICENSE`, so it doesn't replace your project's own licence.

The copied Velocity editorial sections belong to the Government of Alberta and keep [their own MIT notice](data-analysis-harness.md#writing-and-editorial-style). Government data isn't covered by the harness licence. Follow the terms of the publisher that released it.
