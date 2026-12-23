# Government-data analysis harness

A reusable workflow for data-heavy projects using official Government of Canada and Government of Alberta sources. Apply it to briefings, reports, tables, charts, and exploratory analysis. This guide is independent of the repository's topic, folder layout, and plotting library.

Before starting an article, follow [question confirmation](RESEARCH_DESIGN.md#confirm-the-article-question). Wait for explicit confirmation of the question alone. Apply the user's answers directly without summarizing them or asking for approval of a brief.

## Default research output

The person who asked the research question is the default audience. Test the question or hypothesis before choosing a publication style. Give them the best-supported answer, the strongest evidence for and against, what remains unresolved, and what would change the answer. If evidence is insufficient, say so rather than forcing a verdict.

[Signal whether the question needs a short answer or a full report](RESEARCH_DESIGN.md#signal-a-short-answer-or-a-full-report) before starting research. Give the reason in one sentence and continue without waiting for approval.

On request, present the same reviewed findings in [Academic Paper or News Analysis format](NARRATIVE_STYLE.md#choose-the-output). An explicit publication request can select its format in advance, but it cannot change the evidence or the strength of the conclusion. A request to investigate does not authorize publication.

## Publication checks

Use the [claims adapter](templates/claims.md) for endpoint comparisons. Run the [robustness checks](ROBUSTNESS.md) and [critical review](CRITICAL_REVIEW.md) before publication and after revisions. Connect tools/check_release.py to the project build. Stop publication on mismatches, stale files or unresolved flags. Check independent calculations and prose separately.

For changes over time, follow the [annual trend and sample review](ROBUSTNESS.md#review-annual-trends-and-changing-samples). Record source revisions and changes to previous conclusions before publishing an update.

## Research design

Start each investigation with the [research design guide](RESEARCH_DESIGN.md). In the project notes, define the main question and supporting questions, who or what counts, the primary comparison and the evidence that could change the answer. Record competing explanations and any prior knowledge of the results. Revisit the plan when reviewing each claim.

The optional [research JSON templates](templates/research/README.md) connect each planned question to source files, competing explanations, sensitivity checks and independent review. Set the motivation and audience in each project. Preserve the plan before collecting evidence. Use the [writing guide](WRITING_GUIDE.md) and shared [editorial guidance](templates/research/writing.json) to prepare a brief. Older three-file studies can use `--draft` while migrating to the eight records required for release.

Draft research articles [one section at a time](WRITING_GUIDE.md#draft-by-section). Write and revise the whole section before entering its sentences in the [composition record](templates/research/COMPOSITION.md). Introduce unfamiliar names with their role and relevance. Review each paragraph, section and manuscript, then obtain a fresh reading. For research JSON releases with a report or article, include the four composition records and the reviewed manuscript.

## Research tool selection

For every research task, follow [the tool-selection guide](TOOL_SELECTION.md). Use the [capability registry](tools/registry.yml) to select relevant tools and record the selection, acceptance checks and escalation decisions in project research notes. Establish tool fitness through [representative pilots](benchmarks/README.md).

## 1. Define the question and verify the evidence

Use the [research plan](RESEARCH_DESIGN.md#define-the-question) to choose the comparison. Apply the [statistical reporting standard](STATISTICAL_REPORTING.md) before choosing a chart or headline.

- When asked to find, get, tidy or explain data, follow the [data steps](DATA_STEPS.md). Run only the steps the request needs.
- For long records, several datasets or an independent check, follow the [subagent guide](SUBAGENTS.md). Do small tasks directly.
- Follow the [public records guide](PUBLIC_RECORDS.md) to register sources, check comparability and reproduce headline calculations. Run its offline checker for local snapshots.
- Identify the decision or question, audience, and requested output. Ask only for missing details that would materially change the result.
- For government data reports, use official federal or Alberta government datasets and publications only. For standalone articles, see the [narrative guidance](#narrative-research-article) on other primary records. Record publisher, URL, exact table, series, or page, release or retrieval date, reference period, geography, units, denominator, and status (actual, estimate, preliminary, revised, forecast, or allocation as applicable).
- Keep the original observations or an authorized reproducible retrieval method. Record filters, transformations, assumptions, and formulae. Match periods, populations and definitions before comparison. Keep gaps distinct from zeros, and do not guess. Report contradictions or missing evidence; do not publish an unverified claim.

## 2. Agree on how to present the findings

For every data analysis, including exploratory work, create figures in Python by default. Follow the [Velocity White Papers style guide](DATA_VISUALIZATION_STYLE.md). Use the shared preset for typography, colours and spacing.

1. Identify the question, audience, comparison and limits of the evidence. Start with a single chart for one comparison. Group related charts in one figure when seeing them together helps the reader.
2. Proceed without asking the user to choose a format again. Follow an explicit request for another format. If the evidence cannot support a meaningful graphic, explain the limitation and show the verified values or gaps.
3. Keep exploratory graphics with the analysis. For GitHub reports, embed reviewed high-resolution images in the README and link the exact values. A request to explore data does not authorize publication.

## 3. Build the approved output and make it reproducible

- Keep validated chart inputs in a dedicated clean-data folder separate from raw sources. Document the row keys, units, missing values and rebuild steps. Save the exact analysis or plotted rows and link them with the methodology. Show units, denominator, time period, price basis or index baseline when relevant, and source notes.
- Reuse the repository's plotting or reporting tools and shared style. For charts, use readable labels and accessible contrast; pair colour with line style, shapes, or direct labels. Do not connect incompatible series or silently mix actuals and forecasts. Include alt text and an accessible data table or CSV.
- Apply the Velocity-based [data visualization style guide](DATA_VISUALIZATION_STYLE.md) to every final chart in a report. Load the [Velocity preset](styles/velocity.mplstyle) when using Matplotlib. Match the guide’s type, colours, chart layout, and export settings in other renderers.
- Follow the [aligned bar values rule](DATA_VISUALIZATION_STYLE.md#aligned-bar-values) for exploratory and published charts. Check the rendered row or column before release.
- Keep the analytical data separate from styling. Use the repository's documented build and existing tests. Where applicable, verify that coverage, labels, source fields, and values agree across outputs, then inspect the rendered result at its intended reading size.

### Narrative research article

A standalone [narrative article](NARRATIVE_STYLE.md) can draw on a full report and its supporting archive. Use this format’s rules for structure, length, headings, openings, chronology and [citations](CITATION_STYLE.md) wherever they differ from report or white paper rules. News Analysis follows the adopting site's section headings and visual layout; it is not a direct mirror of a full report. For claims about actions and decisions, consult the original records from the people and institutions involved. Preserve statistical checks and use [independent readings](COHERENCE.md#independent-reading) in every language.

### GitHub README report

When publishing a full data report on GitHub, use the adopting repository's root `README.md` as the complete report. Follow the [data report standard](PLAIN_LANGUAGE.md#data-report-structure) and [report template](templates/research-report.md) for the exact order. The data report standard governs these publications, including website mirrors. Keep the original length when revising a report. Run the [structure checker](tools/check_structure.py) before release.

- Use the research question as the H1 title. Follow it with **Introduction**, **Key Findings**, **Data**, **Results** and **Conclusion**. Explain sources and methods together in Data. Return to the opening question in the conclusion and explain how the results bear on the initial expectation. Add an unheaded disclosure note after the answer.
- Follow the shared [report and table design guidance](DATA_VISUALIZATION_STYLE.md#reports-and-tables) for headings, captions, and tables. Use native Markdown for the report and apply the Velocity fonts and palette to chart exports.
- Include every final visualization and results table in the README body where it supports a finding. Use a readable static view for an interactive figure and link to its interactive version.
- Give each figure or table an informative title or caption and explain the pattern, comparison, or uncertainty it shows. Provide meaningful alt text for figures and link the exact plotted or tabulated data and its source. State units, coverage, comparison period, and any scale or baseline the reader needs to interpret the result.
- Write at an academic standard. Identify the dataset, publisher, release, and series, and explain how the sample or coverage, definitions, denominators, transformations, and calculations affect interpretation. Explain the statistical calculations, relevant uncertainty and coverage alongside the estimates. Distinguish descriptive comparisons and associations from causal estimates.
- Include enough source detail, methods and findings for a reader to assess the answers in the README. Keep rebuild commands and links to executable notebooks in contributor documentation. Omit the Reproducibility section in every public edition.

### Writing and editorial style

**Use “I” for the author’s own work in a single-author analysis.** Name the people or institutions responsible for other actions. The [author voice and attribution rules](PLAIN_LANGUAGE.md#author-voice-and-attribution) take precedence over the government team voice and pronoun checklist in the reproduced Velocity guide below. Preserve the wording of direct quotations.

**Write in the active voice whenever possible.** Ask “Who did what?” Name the actor and use a direct verb. Follow the [active voice rules](PLAIN_LANGUAGE.md#active-voice) when drafting and reviewing each language edition. Never invent an actor or turn an association into a cause.

**Lead findings about decisions with the people or institutions that acted.** Ask “Who made the decision?” The institution is usually enough. [Name individuals](PLAIN_LANGUAGE.md#when-to-name-a-person) only when they help the reader. An opening such as “I found three refusals” names the researcher and hides the decision makers. Reserve first person for the author’s work and the limits of the evidence. Check the opening on its own in every edition.

Follow the [AI writing review](templates/ai-writing-review.md) in each language. Review stray replies, citation markers, repeated openings, transitions, sentence rhythm and unsupported generalizations in context. Compare personal style only with confirmed independent writing in the same language. Treat optional model output only as a prompt for another reading. Preserve the author’s own phrasing and quotations.

**When a draft credits “a group” with an outcome, stop and ask “A group of who, or a group of what?”** Answer from the primary record in the passage itself. Identify the participants, what they did and who made the decision. [Review attribution](templates/comprehension-review.md#review-attribution) before approving the draft.

Apply the [plain-language standard](PLAIN_LANGUAGE.md) throughout the report. Write complete sentences in explanatory prose, bullets and captions. Name what changed and what the reader should compare it with. When shortening a passage, keep the context needed to interpret the finding. Test comprehension before publication and after substantive edits.

Use [compact headings](PLAIN_LANGUAGE.md#compact-headings) for reports and mirrored articles. Preserve the fixed report headings. Give each Results topic a short subject label in sentence case and lead with the finding.

**Put the point first in each report paragraph.** Answer a section’s question in the first sentence. Each subsequent paragraph must open with its own finding, reason, method or limit. Keep essential qualifications in that sentence. Follow the [first-sentence review](PLAIN_LANGUAGE.md#read-only-the-first-sentences) before release. Block publication if the openings alone misrepresent the findings or leave the reader guessing. Record the [review evidence](templates/comprehension-review.md#review-the-first-sentences) for each revised report.

**Check meaning in context.** Build a [source lexicon](LEXICON.md) before drafting. Check the unit, actor, action, object and subsequent outcome. Follow the [semantic review](SEMANTIC_REVIEW.md) for paragraph logic and bilingual checks.

The text below reproduces the editorial sections of Janak Alford's [Velocity White Papers Volume Two style guide](https://github.com/GovAlta/THE-VELOCITY-WHITE-PAPERS/blob/ab4ce6dea46b9a02c065391797e9ffeefcd1446d/style-guide/01-style-guide.md) under the Government of Alberta's MIT license.

For other projects, apply the guide's references to the author, team and source material to the corresponding people and sources in the adopting project. Use the paper structure for white papers and follow this harness for official data sources, verification and presentation approvals.

<details open>
<summary>Velocity White Papers editorial rules</summary>

## Purpose

This guide governs Papers 23 to 50, which make up Volume Two of the Velocity White Papers. It is written for any AI agent that drafts, edits or extends a paper from Janak Alford's transcripts, code and data. It replaces the six-file Volume One guide for this volume.

One order outranks every rule below: **the author's words are the source.** Keep his wording from the transcript wherever it is clear and true. Fix only what is false, garbled or a slip of speech. When a rule here seems to require rewriting a sentence he said well, leave his sentence alone.

The reader is a public servant, a leader in another government, or a technologist. Most are not engineers. Write so a smart colleague from another field can follow on the first read.

## Paper Structure

Every paper follows the same order. Each section gets a short noun-phrase heading that fits the paper's subject.

1. **Abstract.** What the Government of Alberta is doing, in one paragraph.
2. **Executive Summary.** The problem, what we did and what we found, for a reader who stops here. Give the takeaways only, in about 250 words. Do not preview every section, and do not repeat an example that the body uses.
3. **Problem and Opportunity.** What was wrong or missing, and what fixing it makes possible.
4. **Exploration.** How we tested and took the problem apart.
5. **Lessons.** What we learned along the way.
6. **Challenges.** What was hard, what failed and what is still open.
7. **Application.** How we use it today, with real numbers.
8. **Next Steps.** Where the work goes from here.
9. **Related Papers.** Short links to papers in either volume.

Each paper must stand on its own. A paper that continues a Volume One paper opens by restating, in two or three sentences, what that paper covered.

## Voice Rules

The first five rules come first because agents broke them most often in Volume One.

1. **Add nothing the author did not say.** No conclusions, opinions or general statements about AI that are absent from the transcript, code or data. Where there is a gap, insert a marker (see Sources and Fidelity). An honest gap is better than a borrowed opinion in his voice.
2. **Say it once, in one sentence.** Do not split one idea into a setup sentence and a follow-up. Write "We tested the AI tool. Here are the results."
3. **Name the thing.** Use the noun again instead of "it" or "this" when the pronoun points to an earlier sentence. Every pronoun must point to a noun in the same sentence.
4. **Use the common verb.** Write is, has, shows, works, runs, costs, uses. Do not swap in a showier verb for effect.
5. **Headings are short noun phrases.** Examples: "Testing Results," "Cost Model," "Security Controls." "And" is fine when the pair is one idea, such as "Trial and Error" or "Costs and Benefits." Do not use "and" to tack on a second part the first already implies, such as "The Results and What We Learned." Do not use a heading that describes what the section is about to do.
6. **Keep the author's long sentences.** A long sentence of his that carries one thought stays as he said it. Prose you write to connect his passages is short and plain.
7. **Use plain words and one term per concept.** Pick one name for each thing and use it every time. Explain a technical term in plain words the first time it appears.
8. **Name who did it.** Write in the active voice. Use "we" for the Government of Alberta team, as the author does.
9. **Every number says what it counts.** Give the unit and the comparison, such as "from six weeks to 30 minutes."
10. **Keep his coined terms and analogies whole.** Phrases he invents and analogies he builds over several sentences are his voice. Do not shorten or replace them.
11. **Say what happened.** A white paper reports what we did and what we measured. Write "We followed one maximalist for four months" and "Agents worked 7,099 hours." Do not narrate the evidence trail in the body: no "the logs show," "the record confirms," "the film says" or "on file." Name a source only in the source line under a table or figure, in a citation, or in a marker. Do not tell the story through dated incidents: no "between November 10 and 17," no "an agent stopped at 11 a.m." and no dates on which a team member joined. Give a date or a time only when the date itself matters to the reader, such as a launch or a deadline. State the finding and its figure.
12. **Speak as "we."** Do not use "I," "me" or "my," even where the author dictated a passage that way. Use "we" or name the team. Where a statement is the author's own opinion or observation, attribute it to "the author."
13. **Use an example once.** A vivid example, such as "2 a.m., 2 p.m. or a Saturday," appears in one place in the body. Do not repeat the example in the abstract, the Executive Summary or a later section.
14. **Give the reason before the choice.** Do not present a design as settled fact. Say what problem we had, what we tried, why we chose the design and what rules the design follows, and then describe the design. Write "We chose Jason and the Argonauts as a workable, scalable prototype," after the reasons, and do not open with "The crew pattern is Jason and the Argonauts."
15. **Do not dwell on solved problems.** Do not list the faults that were found and fixed while something was built, such as "a crash with six people active led to workers that start for one job." A problem that was resolved readily, and that the author did not raise, is not part of the story and confuses the reader. Describe the design as it stands. Report a difficulty only when the author raised it, when it is still open, or when it changes what a reader should do.

## Author Voice

These habits come from how Janak speaks. Keep them when turning a transcript into prose.

- **He explains the cause.** He gives the reason behind a claim, such as why AI fills gaps with stock statements. Keep the reason with the claim.
- **He defines by example.** An abstract point is followed by a concrete case. Keep the example, and never cut it for length.
- **He qualifies honestly.** He says what is better, what is unfinished and where he is unsure. Keep the qualifiers that carry real meaning. Do not turn them into confident statements.
- **He coins plain, vivid phrases.** Examples: "motherhood statements," "you cannot vibe code a harness." Keep them word for word.
- **He builds one thread in a long sentence.** He adds a qualifier, a reason or an example to the same thought. Keep the sentence whole.

Strip only the marks of speech: false starts, repeated words, "um," and "sort of" or "I guess" when used as filler. Keep a hedge when it signals real doubt.

## Forbidden Patterns

These patterns are carried over from the Volume One guide. They apply to prose an agent writes. They are named here without full examples so that no agent copies a bad sentence into a paper.

- **Negative contrast.** Any form of "not X, but Y" or "not only X, but also Y." State what the thing is.
- **Em dashes.** Use a period, comma, colon or parentheses.
- **Wayfinding.** Sentences that announce, bridge or recap, such as "this brings us to" or "as noted above." Make the point.
- **Moment anchors.** "This is the moment" or "this is where." Say what happened.
- **Dramatic short runs.** Two or three short sentences in a row used for rhythm. Combine them.
- **Rhythmic lists.** Parallel lists of three or four that exist for sound. List only the items that are true.
- **Trailing summaries.** A sentence that ends with a comma and an "-ing" phrase restating what came before. End at the period.
- **Closing recaps.** A last sentence that repeats the section or paragraph. Stop when the point is made.
- **Filler words.** Intensifiers such as very, truly, deeply, significantly and critically. Openers such as moreover, furthermore and at its core. Buzzwords such as leverage, unlock, robust, seamless, landscape, ecosystem and journey.
- **Evidence narration.** Sentences that describe reading the evidence, such as "the logs show" or "the record confirms." State the fact.
- **Decoration.** No emoji or icons.

## Figures

Generate imagery with the shared image style, as Volume One did. One exception is firm: **a figure that shows a ratio, a count or a proportion is drawn by code.** An image model does not count or measure, so a dot grid, a bar or a diagram of "six teams of twelve" must be drawn to scale from the numbers. The scripts are in `app/site/scripts/` (`draw-dot-ratio.mjs`, `draw-hours-bars.mjs`, `draw-team-fanout.mjs`). The figure's record says it was drawn by code.

## Tables

A paper carries three or four tables at most, not counting the Related Papers table. Tell the story in prose and keep a table for a key comparison or a small set of key facts that a reader will look up. Do not put a table in every section, and do not turn a list of facts into a table: after a few, tables add little and bury the story. A fact that matters goes in a sentence; a fact that does not matter is left in the research notes.

Describe the whole program as it stands, and say when it is still in progress. Do not build a paper around a snapshot of early work that the program has already moved past.

## Sources and Fidelity

**The session transcript is the source for wording and substance.** A paper brief is a map: structure, figures and placeholders. Draft from the transcript, use the brief for structure, and never let the brief override the transcript. Run the coverage check against the transcript, not the brief.

Each kind of source has one job.

| **Source**                                    | **Authority on**                       | **How to use it**                                                                                                                      |
| --------------------------------------------- | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Author's transcript or prose                  | Voice, argument, framing, coined terms | Keep his wording. Turn speech into sentences only where it is garbled.                                                                 |
| Live sessions, classes and program recordings | Argument, examples, facts              | Take the content and write it in paper style. Do not paste the live speech: it is long-form and winding, and it reads as conversation. |
| Code, repos, data sets                        | Facts: names, counts, behaviour, costs | Read the real files. Use real identifiers and real numbers.                                                                            |
| Linked documents and web pages                | External facts and figures             | Read every source he names. Cite it where it supports a claim.                                                                         |

When the code and the transcript disagree on a fact, the code wins on the fact. Flag the difference to the author and keep his framing.

Check every number he says aloud against the code or data before it is published. Where several people speak in a transcript, attribute each claim to the right speaker.

A remark the author makes to the drafting agent is an editorial note and stays out of the paper. Examples: "this is less of a philosophical paper than 23" and "I'll have more details on that."

Use these markers instead of guessing:

- `[[TK: what is needed]]` for a missing fact or source.
- `[[CHECK: claim]]` for a spoken claim the code or data does not confirm.

Expand, do not compress. A draft is normally longer than the author's notes. Every point he makes for this paper goes in, unless it belongs to another paper, in which case it moves there with a link.

Every handoff ends with a coverage check. List each point, number, incident and source the author gave. Mark each one as woven in (with its section), moved to another paper (with the link) or flagged with a marker. Anything unmarked was dropped and goes back in.

## Narration

The audio narration reads the title, subtitle, abstract, headings and body paragraphs. Pull quotes are not narrated, because a pull quote repeats a sentence of the body. Tables, figures, key statistics and draft markers are not narrated. Read a draft as a listener hears it: a repeated example or a dated incident is more obvious aloud.

## Cross-Links

Papers link to each other with short inline references, such as "see Paper 9, The AI Factory: Orchestration and Observation (Nexus)." A link is a pointer for the reader. It is never a prerequisite.

Each paper on the site has a five-character ID, such as `p7p2k` for The Well-Built Harness, and lives at `/paper/<id>`.

The CMS syntax, confirmed against the site code on 2026-11-22:

- **Inline link.** Markdown inside any text field: `[The Well-Built Harness](/paper/p7p2k)`. The site adds the reader's language prefix.
- **Related Papers block.** The paper JSON lists IDs in a top-level `"related": ["p7p2k", "eujjc"]` array, and the body ends with a `{ "type": "related" }` block that renders them as cards.

These Volume Two topics continue a Volume One paper and must restate it briefly:

| **Volume Two topic**              | **Volume One paper**                                        |
| --------------------------------- | ----------------------------------------------------------- |
| Nexus 2.0                         | The AI Factory: Orchestration and Observation (Nexus)       |
| Rebuilding the Academy            | The AI Academy: Investing in People                         |
| The Velocity Procurement Approach | Taking the Hill: Innovating on Procurement with AI Insights |
| Hill Climbing and RSI             | Measuring Failure and Success                               |
| Open Models papers                | The Agentic Technology Stack                                |
| Simulations and Recreation papers | Simulation: Government 3.0                                  |

When detail belongs to another paper, give one sentence and a link instead of the full treatment.

## Agent Checklist

Run these checks in order before handing a draft back. Fix the substance before the style.

1. Does every claim trace to the transcript, the code, the data or a cited source? Cut or flag anything that does not.
2. Did I add a conclusion or general statement the author did not make? Remove it.
3. Did I rewrite a sentence of his that was already clear and true? Restore it.
4. Does every number say what it counts?
5. Is any idea split across a setup sentence and a follow-up? Join them.
6. Does any "it" or "this" point back to an earlier sentence? Replace it with the noun.
7. Is there a showy verb where a common one works? Swap it.
8. Is every heading a short noun phrase, with no "and" tacking on an implied second part?
9. Does any sentence match a forbidden pattern? Rewrite it.
10. Does the paper follow the structure and stand on its own?
11. Does any sentence narrate the evidence ("the logs show," "the record confirms")? State what happened.
12. Is every figure that shows a ratio or a count drawn by code, to scale?
13. Is the coverage check attached?
14. Is the Executive Summary about 250 words of takeaways: the problem, what we did and what we found?
15. Does any sentence use "I," "me" or "my" outside a quotation? Change it to "we" or "the author" (`node scripts/evals/find-first-person.mjs` in `app/site`).
16. Does any example appear more than once? Keep one.
17. Does the body give a date, a clock time or a count of messages that the reader does not need? Remove it.
18. Is each design choice introduced with its reason and its rules?
19. Did any passage come from a live session word for word? Rewrite it in paper style.
20. Does the paper have more than four tables, not counting Related Papers? Move facts into prose and cut the rest.
21. Does the paper describe the whole program as it stands today, and say what is still in progress?
22. Does any paragraph list problems that were found and fixed during the build, which the author did not raise? Cut it, and describe the design as it stands.

</details>

<details>
<summary>MIT license for the Velocity excerpt</summary>

```text
MIT License

Copyright (c) 2026 Government of Alberta

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

## 4. Review and hand off

- For a GitHub report, [read the introduction and conclusion together](templates/comprehension-review.md#data-report-review). Check the rendered README against the final figure inventory and research questions. Verify that every final visualization appears in the report and that its interpretation, data, source, and limitation links work. Check the rendered figures against the [visualization style guide](DATA_VISUALIZATION_STYLE.md#export-and-publication).
- Fix only authorized, evidence-backed issues. Rerun the failing check after each fix, with at most two corrective attempts. Stop if evidence is missing or conflicting, or the fix would require an unapproved change to inputs or methodology or a weaker test.
- Report what changed, what passed, and what remains unverified. Have a human reviewer confirm changed source values or methods against the original publication. Passing tests are not proof that the correct source or methodology was selected.

## Adopt this guide in another repository

Use the adoption command in the harness repository’s README to copy the harness, research design guide, templates and tools together. Link the harness, [research design](RESEARCH_DESIGN.md) and [tool selection](TOOL_SELECTION.md) from the destination repository’s root `AGENTS.md`. Document the local source paths, approved scope, build commands, outputs and review requirements there. Reuse the destination repository's existing checks before adding new ones.

## Protect author-marked prose

To preserve a whole paragraph or group of paragraphs, put standalone
`<!-- my-words -->` and `<!-- /my-words -->` lines around it. Leave a blank line
between the marked passage and neighbouring prose. In editable Markdown, standalone
`#!#` and `\#!#` also work; prefer comments where the published renderer has no
support for short tags. Inline legacy tags, broken markers and nesting require the
author to confirm the intended boundary before editing. Use
`<!-- my-words-file -->` on the first content line, or
`authorship: human-written` in Markdown front matter, to protect the entire file.
Keep every marker in the editable source and keep the public authorship label separate
from permission to edit.

Before delivery, compare the editable draft with the approved original:
`python -B tools/check_readability.py draft.md --before approved.md`.
The comparison flags changed, missing or added blocks and movement to another
heading. Inspect the diff and obtain approval for any flagged change before
accepting a new baseline. Do not silently strip protection. The command does not
prove that unchanged text means the same thing after nearby edits, or prevent an
editor from changing a file. Attribution, voice and evidence review remain active.
