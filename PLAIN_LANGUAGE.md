# Writing for readers who are new to the data

Write for a colleague who understands the public issue and has no training in statistics. Keep every fact and qualification needed to interpret a finding. Shorten the explanation only when the reader can still tell what changed, by how much and compared with what.

For standalone [narrative articles](NARRATIVE_STYLE.md), follow the essay guidance on structure, length, openings and question headings. Check [citations](CITATION_STYLE.md) and [continuity](COHERENCE.md) alongside the shared rules for attribution, accessible comparisons and accurate language.

## Data report structure

Use the [report template](templates/research-report.md) for complete data reports and their direct mirrors. Write the research question itself as the only H1 and end it with a question mark. Use the following five H2 headings in this exact order and capitalization in English. Translate them together in other editions. Keep site metadata in the page template. Technical guides, notebooks and the harness overview keep their own layouts.

| Heading | What belongs here |
| --- | --- |
| Introduction | Explain what prompted the question, why it matters and what the reader should expect to learn. Define the population, place, period and reason for the comparison. |
| Key Findings | Give three to five distinct findings in complete sentences. Lead with the answer and include the relevant units, baselines and periods. |
| Data | Link original publishers and records. Give releases, coverage, revision status and gaps. Explain selection, matching, missing values, transformations, units, denominators and adjustments. Describe the calculation in words, including timing, weighting, uncertainty and statistical tests when used. |
| Results | Use compact, unnumbered H3 topics here only. State each finding and show the evidence, including material counterexamples. Give every chart alt text, a sequential figure number, an adjacent caption and a link to the exact data. |
| Conclusion | Answer the question raised in the Introduction within the same scope. Identify the result that confirmed, changed or left open the initial expectation. State what remains uncertain. Introduce no new evidence. |

After the answer, include a short, unheaded disclosure note covering verified authorship, review status and relevant interests. Keep rebuild commands, notebook instructions and replication procedures in contributor documentation.

Keep the [research design](RESEARCH_DESIGN.md), literature search and technical diagnostics in the project notes. State limitations beside the findings they affect. Distinguish association from cause. Keep discussion of prior work and recommendations out of the public data report.

When editing, compare the original and revised prose lengths and keep them close. Reuse space from repeated summaries for the actual calculations. Avoid padding or fixed section quotas. Keep article URLs, figure order and source links stable. Translate headings and content together, then check both editions.

Run `python -B docs/tools/check_structure.py README.md` in the adopting project before publication. The checker verifies the outline and chart placement. A [reader and verifier](templates/comprehension-review.md#data-report-review) check that the ending answers the opening question and that each claim follows from the evidence.

## Author voice and attribution

Use “I”, “me” and “my” when describing your own analysis as a single author. In French use “je”, “j’” and the corresponding singular forms. State findings directly when the subject is known. Describe independent checks accurately. Reserve “we” for actual joint authorship. Preserve quotations and official names.

Match the question to the evidence. If you selected disputed cases, say how many and identify the period. If a reader asks who changed an outcome, name the participant, the request, the authority, the action taken and what happened next. Link the ruling or primary record. Separate evidence that a group participated from evidence that its request affected the result.

When a draft says “a group”, ask **“A group of who, or a group of what?”** Apply the same test to “three organizations”, “the authorities”, “the developer” and “someone else”. Name each party where the claim appears. If several cases share a sentence, pair each participant with the right case. Use “the group” later only when a reader can tell which group you mean.

If a ruling only reopened a hearing, say so. Name the applicants and the court that ruled. Identify who made any later decision. If an official signed on behalf of others, specify that role.

For an aggregate, define who the count includes. If the source withholds names, give the most specific description it supports and state the limit. Withhold unsupported claims of responsibility. Preserve quotations and clarify ambiguous wording outside them.

Read the headline, first sentences and captions alone. Ask a reader to name the actor, the action and the limit on attribution. Check plural pronouns flagged by the English readability scan in context, including quoted speech and collective bylines. Review tables and translations separately.

### When to name a person

Always name the institution that made a decision and the party that asked for it. Name an individual only when at least one of these is true.

- The person appears again later in the article.
- The person’s own words, reasons or conflict of interest matter to the finding.
- The person alone held the decision, such as a minister or a president, and the title would leave readers unsure who acted.

Otherwise use the institution or the role, such as “a U.S. appeals court” or “the tribunal”. Keep the full names in the source register and link the record. Leaving out a name must never hide who decided, who asked, or whether anyone dissented.

## Active voice

Prefer active voice in titles, summaries, findings, methods, captions, tables and translations. Ask “Who did what?” Put the person or institution that acted before the verb. For your own calculations, use “I” in English and “je” in French. A measurement can also take an active verb, as in “Spending fell 6%.”

When a finding reports a decision, ask “Who made the decision?” Read the opening on its own. “I identified six refusals” puts the researcher first and hides the decision. Name the responsible institutions and say what they refused. For a mixed total, identify the kinds of decision makers in the opening and immediately give the names, actions and counts for each category. Separate the person who objected from the authority that ruled and anyone who later ended the project. Keep “I” for methods and limits such as “I found no evidence that the objections caused the withdrawal.”

| Draft | Revision when the record supports it |
| --- | --- |
| The permit was revoked. | Ontario’s Environmental Review Tribunal revoked the permit. |
| A comparison was made between the two years. | I compared the two years. |
| Les résultats ont été publiés par Statistique Canada. | Statistique Canada a publié les résultats. |

Replace vague subjects and phrases like “a decision was made” with a named actor and the action. Check whether the record supports “requested”, “recommended”, “approved” or “withdrew”. Keep the distinction between participating, deciding and causing an outcome. If the evidence only shows that two measures moved together, describe that relationship.

Keep direct quotations intact. Use passive voice when the evidence leaves the actor unknown, identifying someone would breach privacy, or the result matters more and readers can still tell who acted. Check the meaning in context. For example, “The rate was lower” describes a state. Review [possible passive sentences](templates/comprehension-review.md#review-active-voice) before publication.

## Compact headings

Use one H1 for the research question (aim for 5–12 words). In a full report, keep the fixed H2 headings above and use H3 only for comparisons within Results (2–5 words). Keep figure titles to 3–8 words. Use sentence case for headings you write and stop at H3. Treat word counts as targets, especially in translation or when a proper name needs more space.

Name the subject in the heading and give the finding in the opening sentence. In full reports, reserve questions for the main research question. Keep the distinction that matters, such as “Spending per resident” and “Funding per pupil”. Drop lead-ins such as “A closer look at”. Use a full caption for the result, period, units and qualifications.

Scan the headings alone for ten seconds. Can a reader locate each comparison and tell adjacent sections apart? Then read the opening sentences alone to check that they convey the findings and limits. Verify links, contents lists and translated headings after renaming a section.

## Paragraph layout

Separate paragraphs with a blank line in Markdown. Let the publishing platform handle line wrapping. Avoid manual line breaks, leading spaces and empty paragraphs for spacing.

For web articles, left-align body paragraphs and keep the first line flush with the rest. Leave 1em between consecutive paragraphs at every screen width, including when a sidenote sits between them. Apply the same layout to translations. Preserve the separate styles for headings, figures, captions, tables and notes. GitHub controls the display of README files.

## Write the report

- Open the Introduction with the problem or uncertainty. Lead Key Findings and the Conclusion with the answer. If the evidence cannot answer the question, explain what remains uncertain and why.
- Start **every paragraph** with its own point. Give the finding, explanation, methodological choice or limitation that the rest of that paragraph supports. Apply this rule to summaries, explanatory list items, captions and translations too.
- Use complete sentences in findings, explanations, captions, bullets, methods and disclosures. Give each statement a clear subject and verb. Headings, axis labels, column names, units and source links may be short. A question should make sense on its own.
- Name the subject when a phrase such as “the rate” could mean several things. Explain unfamiliar abbreviations and classifications at first use. Describe the practical meaning of a statistical term before relying on it.
- Specify the population, place, period and unit. Distinguish total amounts from amounts per person, budgets from spending, and current dollars from amounts adjusted for inflation. Identify the year used to express purchasing power.
- State the comparison in words. Explain whether each year is compared with the previous year, a fixed year or an average. For a delayed outcome, say when the change happened and which later period was measured.
- Use one verified observation to explain an unfamiliar scale or a surprising result. For a chart that can circulate alone, include the context in the chart and caption. Explain what zero means when it could be misunderstood.
- Explain a result once in the body. Use the caption to help readers interpret the chart. Keep technical detail in linked methods when the main text already gives enough information to understand the finding.
- Preserve uncertainty and describe the limits of the evidence. Say when a comparison cannot establish why something happened. Check the [statistical reporting standard](STATISTICAL_REPORTING.md) before simplifying a technical claim.

## Write the point first

A reader who reads only the opening sentences should understand the argument in order. Give each paragraph one job. If a later sentence introduces a second finding, start another paragraph with that finding. If a later qualification would reverse or narrow the opening claim, move it into the opening sentence.

- **Findings.** Name the measure and comparison. For a “how much” question, give the amount or a useful range when the evidence supports one. For a “why” question, distinguish an observed relationship from a demonstrated cause.
- **Explanations.** State the reason first. Replace “The size of each change matters” with “Annual temperatures can rise over time when the increases outweigh more frequent declines.”
- **Methods.** Say what the choice lets readers compare. “Using the same five stations each year keeps changes in station coverage from affecting the comparison.”
- **Coverage.** Name the population and period measured. “Two years of airport records cannot establish a province-wide trend in heavy rain.”
- **Captions.** Lead with the chart’s message, then explain how to read the marks. A figure number is a label. Keep the chart title short and put the answer in the caption.

Use a precise subject and verb. For example, ask “Why did Alberta’s average temperature rise over time despite more year-to-year decreases than increases?” instead of “How can Alberta warm?” Answer with “The temperature increases added up to more than the decreases.”

For “How much did Alberta’s average temperature change from one decade to the next?” lead with “Alberta’s average temperature rose by 0.05 °C to 0.84 °C in the six comparisons between complete calendar decades.” Follow with the decades that had the smallest and largest increases. Verify all values against the project’s own data before using them.

## Read only the first sentences

Run `python -B tools/check_openings.py README.md` from the harness root with the report path, or use the copy in the adopting project. Give a reader the numbered sentences alone. Ask them to reconstruct the conclusions and their limits without the headings, charts or supporting sentences. Then compare each opening with its full paragraph and the section topic. Move a buried answer forward, replace a vague reference, or split a paragraph that makes two points. Keep the supporting evidence and citations. Include protected passages in the reading. Flag any concern for the author and leave the wording intact unless the author authorizes a specific revision. Repeat after edits and record the [reader’s interpretation](templates/comprehension-review.md#review-the-first-sentences).

## Examples

These examples use hypothetical figures. Replace them with checked observations in a report.

**“How far was each year from 2019?”** The question leaves readers to guess what the chart measures. A complete caption could read as follows.

> District enrolment in 2025 was 8% above its 2019 level despite a fall from 5,600 students in 2024 to 5,400 in 2025. The chart compares each year from 2015 to 2025 with the 2019 total of 5,000 students. At 0%, enrolment matched the 2019 total.

**“The rate ended below where it started.”** Name the rate and both points in time.

> The district’s graduation rate was lower in the year after the funding increase than in the year before it.

**“Both endpoint years are available.”** Explain what the missing information allows the reader to compare.

> The district reported its spending in 2019 and 2025, so I can compare those two years. The district did not report spending in 2022, so I cannot calculate how much spending changed from 2022 to 2023.

## Decide whether the draft is ready

1. Read each finding without the author’s notes. Ask a reader to explain the comparison, interpret one observation and identify the main limitation. For charts, start with the image and caption alone.
2. Have a separate reviewer check that interpretation against the source rows, dates, units, calculations and rounding. If the reader needs to guess, or another reasonable reading changes the conclusion, revise the passage and repeat the test. Record the outcome in the [critical review](CRITICAL_REVIEW.md).
3. Use Flesch Reading Ease and Flesch–Kincaid Grade Level as rough English prose diagnostics. Aim for grades 10–12 or simpler in the main report. Inspect difficult passages in context. Never remove a qualifier, split a coherent idea or add complexity to meet a score.
4. Check the revised text in the rendered README and other published versions. Confirm that the caption, accessible description and surrounding paragraph agree. Resolve material misunderstandings before publication.
