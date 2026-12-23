# Research design

## Confirm the article question

Before starting a new article, ask the user to confirm the question it should investigate and answer. Quote their question exactly. If they gave only a topic, suggest one neutral question based on the request. If you cannot propose one, ask what the article should answer, then confirm their wording.

Ask for any missing context in the same exchange. For example, for a topic alone you might ask the following.

> Should the article answer “How has Alberta’s school spending per student changed over time?”
>
> What should I focus on? Who should the article help, and what should they understand or decide? Is there a claim you hope to test? You can leave any of these open.

Only the question needs explicit confirmation. Wait before planning, choosing tools, gathering evidence, delegating or writing. If the user changes the question, confirm the new wording alone. Clarify ambiguous replies, wait through silence and stop on cancellation. Once confirmed, proceed directly. Never summarize the answers or ask the user to approve a brief.

Use the original answers throughout the work. Let the angle guide the choice of groups, measures and comparisons. Let the purpose guide the examples and explanations. Treat a hoped-for finding as a hypothesis and identify evidence that would contradict it. Leave unspecified preferences open.

Record the exact question and confirmation date in the research notes. Resume an unchanged question without asking again. Apply later guidance directly unless it materially changes the question or scope. In that case pause and confirm only the revised question.

## Signal a short answer or a full report

Before starting research, tell the person whether their question calls for a short answer or a full report, and why. One sentence is enough. Judge by what the question needs, without setting a word count.

| Signal | When it fits | Example |
| --- | --- | --- |
| **Short answer** | One measure or comparison from a source that covers it, with limits you can explain in a sentence or two | “This needs a short answer. One Statistics Canada table covers Alberta’s population in both years.” |
| **Full report** | A question about causes, a disputed claim, sources that must be reconciled, or a conclusion that depends on the method | “This needs a full report. Rent, income and population could each explain the change, so I have to test them against each other.” |

Send the signal and continue without waiting for approval. If you can answer immediately, open the answer with it. If the person has already chosen a format, use it. Mention a mismatch once if their format would leave out something that changes the answer.

A full report signal describes what the question needs. By itself, it doesn't authorize writing or publishing a report. Unless the person has already asked for one, give the direct answer first, say what it leaves unsettled and offer the [full report](templates/research-report.md). A short answer still needs its source, unit, period and any limit that changes its meaning.

For a new article, [confirm the question](#confirm-the-article-question) first, then signal in your next message. The article is still what you deliver. The signal tells the person how much evidence the article needs behind it, so don't replace it with a short answer or a report. When rewriting an article, signal only if the rewrite needs new research. An edit to the wording doesn't need one.

If the evidence changes your judgment, say so once and give the reason. For example, a definition that changed partway through the period can turn a short answer into a full report.

## Plan the investigation

Start each investigation with a dated plan in the project's research notes. Write it before inspecting outcomes or choosing a headline. A short comparison can use a few sentences. Use the same plan for a [full report](templates/research-report.md) and any [narrative article](NARRATIVE_STYLE.md) drawn from it.

If work has already begun, identify the results you have seen. Keep the initial plan and date subsequent changes. Explain why each change was necessary and how it affected the answer. Label questions prompted by the results as exploratory.

The optional [research JSON templates](templates/research/README.md) connect each planned question to source files, competing explanations, sensitivity checks and independent review. Set the motivation and audience in each project. Preserve the plan before collecting evidence. Use the [writing guide](WRITING_GUIDE.md) and shared [editorial guidance](templates/research/writing.json) to prepare a brief. Older three-file studies can use `--draft` while migrating to the eight records required for release.

## Planning questions

Copy these questions into the research notes and answer them in proportion to the scope of the study.

1. What are we trying to understand, why are we asking, who needs the answer and which supporting questions must we resolve?
2. What do we already know from prior studies and records? Where do they disagree?
3. Who or what is eligible, where and when? What counts as one observation?
4. What comparison will answer the question? How will we measure it and account for missing records?
5. What else could explain the result? Which observation would change our assessment?
6. What will we check independently, and under what conditions will we withhold a claim?

## Define the question

Write one question the intended reader needs answered. Give the decision or uncertainty that prompted it, the population, place, period and comparison. Break the question into the few supporting questions needed to answer it. For each, define what counts as one observation, the outcome, its unit and any denominator.

Choose the purpose before choosing the [measure](STATISTICAL_REPORTING.md) or [tools](TOOL_SELECTION.md).

| Purpose | What the design needs to establish |
| --- | --- |
| Exploration | What the records measure, how complete they are, which patterns warrant follow-up and which questions remain open. |
| Description | Which observations belong in the count, how complete the coverage is and what the count represents. |
| Association | Which groups or periods are comparable and which other factors could explain the relationship. |
| Causal inference | What would plausibly have happened without the intervention, how to estimate that alternative and which assumptions the comparison needs. |
| Forecasting | What to predict, how far ahead, what was knowable at the forecast date and how to test accuracy against a baseline on later observations. |

## Investigate competing explanations

Review relevant prior studies, primary records and definitions. Record where you searched, what earlier work found, where it disagrees and which difference in coverage or method could matter here. Use that work to refine the question and identify gaps. Follow the [source rules](data-analysis-harness.md#1-define-the-question-and-verify-the-evidence) for the chosen publication.

For an explanatory question, state the leading hypothesis, the strongest plausible alternative and the possibility of no effect. Before examining the results, say what evidence would support each account, count against it or leave them indistinguishable. Include a case or comparison where the preferred explanation could fail. For an exploratory or descriptive question, test competing definitions or sources of error instead of inventing a causal hypothesis.

Identify factors that could affect both the proposed cause and the outcome. Explain how the design addresses each important confounder and what remains unmeasured. Distinguish a **necessary** condition (the outcome would require it), a **sufficient** condition (it would produce the outcome under the stated conditions) and a **contributing** factor (it helped bring the outcome about). Each claim needs its own evidence. If the design only establishes sequence or association, limit the claim accordingly.

## Select and test the evidence

1. Define the eligible population, source coverage, inclusion and exclusion rules, dates, comparison group and stopping rule for collection. Check for selection bias by identifying whom the sample misses and how their absence could change the estimate. Guard against confirmation bias by seeking contrary cases with the same search effort and evidence standard. Record exclusions and their reasons.
2. Keep a [source register](PUBLIC_RECORDS.md#register-the-evidence) with exact locations and editions. Distinguish independent corroboration from repeated accounts of the same record. Preserve contradictory findings, missing records and their implications.
3. Specify the primary comparison, calculations, matching rules, treatment of missing values and checks for duplicate observations. Decide in advance what size or direction of change would matter and why, where applicable.
4. Run the planned [robustness checks](ROBUSTNESS.md). Vary plausible boundaries, denominators or classifications. Report material differences, including reversals. Keep the original comparison visible.

## Record the decision for each claim

Use one row per proposed finding in the research notes. Fill in the first three columns before analysis. Add the observed evidence and judgment after testing. Link the row to the [release review](templates/review.md).

| Question or hypothesis | Strongest alternative | Evidence that would distinguish them | Evidence for and against, with source locations | Supported wording, confidence and remaining uncertainty |
| --- | --- | --- | --- | --- |
| [Claim to test] | [Rival explanation or error] | [Decision rule and inconclusive case] | [Records, calculation and sensitivity result] | [What the reader can conclude and why] |

Explain confidence in each finding using source quality, coverage, agreement and sensitivity to assumptions. Separate confidence in a measured change from confidence in its explanation. Identify the missing evidence most likely to change the judgment. Narrow or withhold unsupported claims. Have an [independent reviewer](CRITICAL_REVIEW.md) challenge the strongest inference and reproduce the headline calculations.

## Worked example

Suppose a city extends library hours and visits increase. Did the extra hours bring more people into libraries? A door counter measures entries, including repeat visits. Without a way to count distinct visitors, the study can answer a question about visits only.

A competing explanation is that use rose across the city during exam season. Compare the change in weekly entries at branches that extended their hours with the change at similar branches that kept their schedules. Check earlier trends, closures and how the city chose branches. If both groups rose equally, the comparison offers no evidence of an additional gain from longer hours. If the city chose branches where demand was already rising faster, even a larger gain may reflect that selection.

## Carry the design into the report

Use the question as the title. Introduce the original uncertainty in **Introduction**. Give the supported answers in **Key Findings**. Explain selection, sources and methods in **Data**. Show the evidence, counterexamples and material sensitivity checks in **Results**. In **Conclusion**, return to the opening uncertainty and explain what the evidence settled and what remains open. Keep the working plan and review history in the research notes.
