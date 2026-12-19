# Compose a research article one sentence at a time

A line is one complete sentence, regardless of screen width. Plan the whole article first. Then compose, check and accept each sentence in order. Reconsider the sequence at each paragraph and section boundary. A writer supplies the language and editorial decisions. The tool shows context, records those decisions, checks their consistency and renders the accepted text.

Use the shared [writing guidance](writing.json) and [workflow](writing_workflow.json) across subjects. The [workflow schema](../../schemas/writing_workflow.schema.json) describes the instructions included in every writing brief. Keep all names, facts and editorial choices in the project.

## Set up one manuscript

Start with a [research study](README.md) in `my-study/research/`. Drafting needs design, evidence and findings. Finish the challenges and sensitivity tests first where possible. The final check requires the full reviewed study. Put `claims.json` beside `research/` if the study links numerical comparisons. Use a separate working directory for each edition.

Run the commands from the harness root. When using an adopted copy, prefix the template and tool paths with `docs/`. Use the same Python environment as the research checker.

```sh
project=my-study
tool=tools/check_composition.py
mkdir -p "$project/composition"
cp templates/research/narrative_plan.json "$project/composition/"
```

Complete the [plan](narrative_plan.json) using the [plan schema](../../schemas/narrative_plan.schema.json). Set the study ID, writer, root Markdown filename, title, central argument and assumed knowledge. The study supplies the question, motivation and audience. Specify each section’s purpose and each paragraph’s contribution. Use `bridge` to say what brings the reader here and which idea the paragraph hands forward. Keep section and paragraph IDs unique within each category.

Complete `continuity` before drafting. Use `start` for the reader’s starting point and `finish` for what the reader should understand by the end. In `discoveries`, give the sequence of findings and why each example belongs. In `cuts`, identify material to omit or move to notes and explain the choice. Copy that object to `plan` in the final review. If the argument changes, revise the plan and replay the affected writing decisions.

List unfamiliar people, institutions, places, terms and concepts in `entities`. Each entry has an `id` and a list of `names`, including short forms. Only add `assumed_reason` when the audience can reasonably recognize the name. Check facts about an institution’s role as carefully as its actions. Review the inventory for omissions throughout drafting.

The renderer uses the title as H1 and section headings as H2. For [full reports](../research-report.md), use the research question and the five prescribed headings. Mark each key finding paragraph with `bullet` set to true. Put a `topic` on the opening paragraph of each Results subsection for an H3. Optional `before` entries contain one Markdown table row or image per line. Put caption prose in the register and review figures and tables separately.

```sh
python -B "$tool" "$project" init
python -B "$tool" "$project" context
```

Initialization creates the other three records. A second initialization refuses to replace them. Work with one writer at a time. Keep snapshots under version control.

## Compose and accept one sentence

Run `context` before each sentence. Read the manuscript, previous sentence, current paragraph, following paragraph, reader knowledge and study brief. Check the relevant source passages and the full documents. Decide which idea the reader needs next. The `forms` field lists available actions with editable JSON objects. Save just the object for the action you intend to take into a working file.

1. Fill `forms.propose`. Supply one sentence in `text`, including any inline links or trailing parenthetical citations. Give its `subject`, `purpose`, `inherited_information` and `new_information`. Opening sentences inherit the reader’s question. Each subsequent sentence must account for the preceding one. Add earlier sentence IDs to `requires` where they supply necessary context.
2. Choose a `relationship` from the [sentence schema](../../schemas/sentence_register.schema.json). Use explanation, comparison, chronology or another accurate connection. A shift of subject can be deliberate. Carry a familiar detail forward where it helps. Avoid repetitive formulas and unnecessary transition words.
3. Choose a `kind`. A `claim` needs publishable `finding_ids` and corresponding `evidence_ids`, including support for each finding. Keep qualifications beside the claim. A `context` sentence needs evidence. Reserve `question` and `transition` for editorial prose without factual assertions. Include any new questions in `opens` and copy the exact text of questions you address into `resolves`. An explicit explanation of why a question remains unanswered counts as addressing it.
4. At the first mention of an unfamiliar name, give the reader its role or relevance. Add an `introductions` entry with `entity_id` and `description`. The description must appear in the sentence and the introduction needs evidence. The [reader state](../../schemas/reader_state.schema.json) updates only on acceptance.

```sh
python -B "$tool" "$project" propose sentence.json
```

Read the candidate in context. Inspect meaning, accuracy, tone, clarity, familiarity, word choice, rhythm and repetition. Read the adjacent sentences aloud, including across section boundaries. Explain the connection in `continuity`. Complete `forms.accept` using the supplied digest and set each check to true only after resolving concerns. Never automate affirmative answers. If the sentence needs work, run `discard` and propose the revised sentence.

```sh
python -B "$tool" "$project" accept acceptance.json
python -B "$tool" "$project" context
```

The first sentence opens a paragraph. After each acceptance, either propose one more sentence or close the paragraph. A pending sentence blocks both another proposal and a wider review. The [sentence register](sentence_register.json) preserves each accepted sentence, its dependencies and review. Before acceptance, the checker flags possible unlisted names and pairs with no shared subject words for a closer reading. Repeating words is optional.

## Read at each boundary

Complete `forms.review` only when the passage is ready. Preserve its scope, ID and digest. Enter the reviewer in `by`, a substantive assessment in `notes` and `pass` in `decision`. The [review schema](../../schemas/editorial_review.schema.json) and [shared workflow](writing_workflow.json) describe each stage.

```sh
python -B "$tool" "$project" review review-step.json
```

- **Paragraph** — Read the handoff from the preceding paragraph. Check that the paragraph develops its stated idea and leads naturally to the next one.
- **Section** — Read the whole sequence. Reorder examples or merge sentences that repeat a point. Review the section before drafting the next one.
- **Article** — Return to the opening question. Account for every open question, preserve uncertainty, and check the manuscript against the research. Follow the [continuity review](../../COHERENCE.md).
- **Independent reader** — Give a fresh reader only the rendered manuscript. Preserve their response before explaining the intended meaning. Record their `retelling`, the `limits` they understood, `first_difficulty` and the editor’s `resolution`. Explain if nothing was unclear. A writer, research participant or earlier composition reviewer cannot fill this role. Leave the step pending if a fresh reader is unavailable.

```sh
python -B "$tool" "$project" render > "$project/draft.md"
```

Rendering prints only accepted Markdown. Inspect the result before installing it under the plan’s `manuscript` filename. Keep working records, revisions and reviewer details private where needed.

Before running `check`, complete the [final editorial review](../final-review.md) and put `final-review.json` in the project root. Set `language` in the narrative plan to `fr` for French or leave the default `en` for English. Use a new reader who has seen neither the research nor earlier composition reviews. Reopen the first affected sentence for any edits. Include the final review in the release inventory.

## Revise and verify

Reopen the earliest sentence affected by a correction, removal, insertion or merge. Use an accepted ID from this manuscript.

```sh
python -B "$tool" "$project" reopen S2 --reason "Clarify who made the decision."
```

The command retains the earlier accepted text, rebuilds reader knowledge and archives the removed suffix, pending work and affected reviews under `composition/history/`. It also reopens the containing paragraph. Reconsider the archived sentences individually in their new context. Earlier changes can alter the meaning of later pronouns, references and transitions. Because every sentence follows its predecessor, the whole suffix needs review. Keep the hashed history available for verification.

Changes to the outline, study design, evidence, decisions, linked claims, challenges, sensitivity checks or shared writing instructions invalidate the starting context. Reopen `S1` and review from the beginning. Never silently recalculate approvals. Historical releases should retain their reviewed harness version.

```sh
python -B "$tool" "$project" check
```

This final check replays the reviews, checks the full research record, compares the derived reader state and requires the actual manuscript to match the accepted rendering. Use the existing structure, citation, figure and editorial checks for the publication format. For a file-based release with research JSON and `README.md` or `article.md`, include the manuscript and all four `composition/` JSON records in `reviewed_files`. Keep the eight research records listed separately. The [release checker](../../tools/check_release.py) runs the same composition checks. Numerical releases without an article can retain the research-only workflow.

A successful replay demonstrates consistency of the supplied records. Sentence segmentation, entity matching and transition warnings are heuristics. An editor must still assess unnamed or unlisted entities, the truth of each assertion, attribution, flow and reader independence. Hashes cannot establish who wrote the text or when.
