# Plan to confirm the article question before research

For every new article, the first exchange should establish the single question the user wants the article to investigate and answer. This proposal covers narrative articles and articles based on data reports.

## First exchange

If the user supplied a question, repeat it verbatim. If they supplied a topic, propose one neutral question using only the request. For example, a user who asks for an article on Alberta school spending might see this prompt.

> Should the article investigate and answer “How has Alberta’s spending per student changed over time?” Please confirm or suggest a different question.

If the request gives too little context to propose a question, ask “What question should this article investigate and answer?” Repeat the user's answer for confirmation.

Wait for explicit approval of the displayed question. If the user edits it, show the revision and ask again. If the reply is ambiguous, clarify it. Silence leaves the task paused. Cancellation ends it. Until confirmation, do no research planning, tool selection, source lookup, analysis, delegation or drafting.

## Implementation steps

1. Put confirmation first in the workflow and adoption snippet in `README.md`, the research instructions in `AGENTS.md` and the research design section of `data-analysis-harness.md`. Keep the rule in the files copied by adopting projects so they receive it even without this repository's instructions.
2. Update `RESEARCH_DESIGN.md` to record the exact approved wording and confirmation date at the top of the existing research notes. Derive supporting questions and evidence requirements from it. For a resumed task, reuse documented approval for the same question. Pause and reconfirm any material change in scope, then preserve the old wording and date the revision.
3. In `NARRATIVE_STYLE.md` and `AGENT_WORKFLOW.md`, ask writers and reviewers to compare the opening, evidence and conclusion with the approved question. If the evidence cannot answer it, explain the limitation and ask before substituting another question.

## Acceptance checks

- Try an explicit question, a broad topic and an empty brief. Check that each path reaches a confirmation prompt before any task work.
- Reply with a correction, then confirm. Verify that work starts only after approval and the notes and article use the corrected question.
- Try silence, an unclear reply and cancellation. Verify that none starts research.
- Resume an approved investigation, then change the population or comparison. Verify that only the changed scope requires another confirmation.
- Repeat the first exchange using only the README adoption instructions and copied files. Check that the same pause occurs without this repository's root instructions.
