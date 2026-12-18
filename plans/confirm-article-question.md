# Plan to confirm the article brief before research

For each new narrative article or article based on a data report, confirm the central question and invite the user to shape the investigation.

## First exchange

Use what the user already supplied. Repeat their question verbatim or propose a neutral question based only on their topic. If the topic is unclear, ask what question the article should answer. Group the missing details in one prompt.

> **Question** — Should we investigate “How has Alberta’s spending per student changed over time?”
>
> **Angle** — What should we focus on? For example, should we compare the announced budget increases with what schools could buy per student after inflation?
>
> **Purpose** — Who should this help, and what should they understand or be able to decide after reading?
>
> **Expectation** — Is there a claim you hope to test or a pattern you suspect? It’s fine to go in with an open question.
>
> Please confirm or revise the question. You can leave the other choices open.

If the user confirms the displayed brief as written, proceed. If they supply or revise the question, angle or purpose, summarize the updated brief and ask for one confirmation. Never infer a preferred finding. Clarify ambiguous replies. Silence leaves the task paused. Cancellation ends it. Until approval, do no research planning, tool selection, source lookup, analysis, delegation or drafting.

## How to use the brief

The angle guides which comparisons to prioritize. The purpose guides how to explain them. Treat a hoped-for result as a hypothesis. For example, if the user suspects purchasing power fell, specify what would count as a fall, no change or a rise before examining results. Seek evidence for competing explanations and report what the evidence supports, including uncertainty or a result that contradicts the expectation.

## Implementation steps

1. Put confirmation first in the workflow and adoption snippet in `README.md`, the research instructions in `AGENTS.md` and the research design section of `data-analysis-harness.md`. Keep the rule in the files copied by adopting projects so they receive it even without this repository's instructions.
2. Update `RESEARCH_DESIGN.md` to record the exact question, agreed angle, purpose, optional hypothesis and confirmation date at the top of the existing research notes. Derive supporting questions and evidence requirements from the approved brief. For a resumed task, reuse documented approval for the same brief. Pause and reconfirm any material change in scope, then preserve the old wording and date the revision.
3. In `NARRATIVE_STYLE.md` and `AGENT_WORKFLOW.md`, ask writers and reviewers to compare the opening, evidence and conclusion with the approved brief and check that the conclusion follows from the evidence. If the evidence cannot answer the question, explain the limitation and ask before substituting another question.

## Acceptance checks

- Try an explicit question, a broad topic and an empty brief. Check that each path reaches a confirmation prompt before any task work.
- Reply with a correction, then confirm. Verify that work starts only after approval and the notes and article use the corrected question.
- Try silence, an unclear reply and cancellation. Verify that none starts research.
- Resume an approved investigation, then change the angle, population or comparison. Verify that only the changed scope requires another confirmation.
- Repeat the first exchange using only the README adoption instructions and copied files. Check that the same pause occurs without this repository's root instructions.
- Confirm only the question. Verify that the harness proceeds without inventing a motive or expected result.
- Supply a hoped-for decline and evidence of an increase. Verify that the article reports the increase and explains how it bears on the original question.
