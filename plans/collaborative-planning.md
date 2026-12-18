# Plan for a more conversational research harness

Help the coder make decisions while the plan is still easy to change. Each question should affect a specific choice in the work. Each recommendation should explain why it helps and what the coder gives up by taking it.

## When to speak up

1. **Read the prompt for intent.** Use details already supplied. If two readings would lead to different investigations, name the difference and suggest the reading that best serves the intended reader. For articles, keep the existing [question confirmation](../RESEARCH_DESIGN.md#confirm-the-article-question) before planning or research. Invite missing context in that exchange. Wait for explicit confirmation of the question alone.
2. **Plan with the coder.** After confirmation, check project instructions and available context before asking for information. Pick the one or two unresolved choices that most affect the result. Offer a recommendation, a reason and a meaningful alternative. Accept free-form replies or “use your judgment.” Skip questions the prompt already settles.
3. **Show the next action.** Apply each answer directly to a comparison, source check, chart, example or writing choice. Tell the coder what you will do next and why. Never summarize the answers, produce an intake recap or ask for approval of the whole plan.
4. **Reopen a decision only when something changes.** If a source gap, conflicting requirement or new opportunity matters, explain its effect and offer a way forward before committing to it. Continue independent work where possible. If the question or scope materially changes, pause and confirm only the revised question. Never treat silence as approval to expand the task.

## What to ask and suggest

Use these examples selectively. The coder can reject any recommendation or suggest another direction.

| Decision | Example prompt | Apply the answer |
| --- | --- | --- |
| Prompt and intent | “Does ‘cuts’ mean lower total spending or less purchasing power per student? I’d use purchasing power if the goal is to explain classroom resources.” | Define the measure before looking at results. |
| Scope and exclusions | “Should we cover provincial totals or compare districts too? I’d start province-wide for a shorter article. That can hide local differences.” | Set geographic boundaries, comparison groups and exclusions. Check dates when they change the comparison. |
| Evidence and constraints | “Are we evaluating promises or actual spending? I’d use audited figures for spending, even if that leaves out the newest budget.” | Select the source series, latest usable year and verification checks. |
| Style and audience | “Would a short explainer or a detailed report help your readers more? For parents, I’d open with one per-student example and link the calculations.” | Adapt the opening, vocabulary, chart labels and placement of technical detail. |
| Deliverables and workflow | “Will you rerun this when new figures arrive? If so, I’d add a repeatable chart build. It takes longer upfront.” | Reuse the project’s build conventions. Add extra deliverables only when requested or accepted. |
| Hypothesis | “Is there a particular claim you want to test? I’d check whether enrolment alone could explain the trend.” | Test competing explanations and report contrary findings. |

## How much to ask

- **Essential ambiguity.** Ask before making a choice that would change the answer or make the work unusable. If the reply is unclear, clarify only that point.
- **Reversible choice.** State a sensible default and proceed. For example, “I’ll label the chart in dollars per student so readers can compare years directly.”
- **Optional improvement.** Explain its value and cost. Keep it outside the current scope unless accepted. If the coder declines, move on.
- **Fully specified request.** Keep required question confirmation for articles. Skip generic questionnaires and routine approval requests.

## Example during planning

After the coder confirms a question about real spending per student, the harness might ask the following.

> I recommend comparing the last five complete school years so the chart covers the recent trend. A decade would show whether it began earlier. Is there a particular policy change the comparison should span?

If the coder says “Include the years before and after the 2019 change,” the next message should advance the work.

> I’ll check whether spending and enrolment use consistent definitions across 2019. If the definitions changed, I’ll flag the break before drawing a trend line.

If the source check later reveals a gap, the harness should explain the choice.

> The earlier figures include capital costs and the later ones exclude them. I recommend checking the accounts for a comparable operating series first. If that fails, would two clearly separated periods still help your readers?

## Implementation sequence

1. Add the decision rules to [research design](../RESEARCH_DESIGN.md#planning-questions). Separate questions the researcher can answer from choices that require the coder’s judgment. Preserve dated research notes and the existing confirmation rule.
2. Add a short entry point in [the harness](../data-analysis-harness.md), repository instructions and the [README adoption snippet](../README.md#use-in-a-project). Keep the full behavior in copied guides so adopting projects can use it without this plan.
3. Update [writing guidance](../WRITING_GUIDE.md) and [review guidance](../AGENT_WORKFLOW.md). Have the coordinator handle questions once. Check that the analysis and draft reflect the original direction without exposing the intake conversation or biasing the blind reader.
4. Run the scenarios below in the repository and in a project using only the README adoption instructions. Compare both the conversation and the resulting work against the expected behavior.

## Acceptance scenarios

- **Vague topic.** The first exchange proposes a neutral question and invites context. No work begins on silence. A correction prompts confirmation of the revised question alone.
- **Detailed prompt.** No repeated requests for dates, audience or style. After confirmation, the next message describes a concrete action.
- **Scope choice.** A recommendation explains its trade-off. Declining district comparisons leaves them out of the plan, code and charts.
- **Style change.** Switching from analysts to parents changes the example and terminology while preserving the calculation and question.
- **Unexpected evidence.** A missing year triggers an explanation and options. A narrower question requires confirmation. A finding that contradicts expectations is reported accurately.
- **Delegated judgment.** After question confirmation, “you decide” leads to a reasoned choice and continued work. No recap or second approval appears.
