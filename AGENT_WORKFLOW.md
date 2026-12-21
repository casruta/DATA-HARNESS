# How to review a report with independent agents

## Plan the work

For an article, the coordinator verifies [question confirmation](RESEARCH_DESIGN.md#confirm-the-article-question) before assigning work. Check the draft against the original answers. Does the main comparison address the requested focus? Can the intended reader use the explanation? Does the conclusion account for contrary evidence? Revise the relevant passage instead of adding a summary of the user's answers. Keep the fresh reader blind.

The coordinator lists the questions, intended readers, publication formats and source version. Give the editor, analyst and skeptical reviewer the same draft. Ask them to identify unclear wording, questionable comparisons and plausible misreadings independently. Collect their findings before they discuss solutions. Assign one owner per file and use separate branches for independent changes.

## Draft and test

Before the steps below, [find the point](WRITING_GUIDE.md#find-the-point) of an article. Ask a reader who has seen only the findings what surprised them, in one sentence. If they cannot say, return to the argument before checking facts or style.

1. The editor revises the prose and captions. The analyst checks the calculations and prepares a separate answer key from the source rows. The coordinator assembles a single candidate and identifies its version.
2. Give a fresh reader agent each rendered figure or table with its caption in isolation. Omit the author’s brief, earlier discussion, surrounding paragraphs and answer key. Start with a clean conversation if the agent has seen them. For a text-only reading, supply the published alt text, caption and accessible table. Record which format the reader tested.
3. Ask the reader the [comprehension questions](templates/comprehension-review.md). Save the first answers before sharing the key. Then ask the reader to summarize the report’s main finding and its limits using the full README.
4. A verifier who did not draft the passage checks each answer against the source rows and the key. The verifier reviews the final captions, labels and alt text across exports, including the mobile layout. Record discrepancies, missing context and any unsupported inference.

## Check who did what

Before sign-off, run the [attribution review](templates/comprehension-review.md#review-attribution). When the draft says “a group”, ask “A group of who, or a group of what?” The editor checks the primary record first. Ask the author only if the evidence available leaves a material question unanswered. The reader must be able to identify who acted and who decided from the passage. Return unclear claims for revision and verify each correction against its source.

For a finding about a decision, ask the reader “Who made the decision?” after showing only the opening. If “I identified” hides the answer, lead with the decision makers and their actions. Have the verifier reconcile any breakdown with the records and check who merely participated.

## Prefer active sentences

The writer follows the [active voice rules](PLAIN_LANGUAGE.md#active-voice) from the first draft. The editor [reviews possible passive sentences](templates/comprehension-review.md#review-active-voice) and checks the rest of the text for hidden actors and weak verbs. The verifier checks that each revision preserves the source’s meaning, uncertainty and assignment of responsibility.

## Test whether the openings tell the story

Give an independent reader the [first sentences](PLAIN_LANGUAGE.md#read-only-the-first-sentences) in order before revealing the full draft. Keep this task separate from the isolated figure test so neither exercise gives away the other’s answers. Ask what changed, by how much, and what remains uncertain. The verifier compares that reading with the source data and each complete paragraph. Flag the line number of any missing point or misleading simplification. Return revisions to the author and repeat the reading. Record the result in the [review notes](templates/comprehension-review.md#review-the-first-sentences).

## Fresh-read material article edits

For a new article or a change that could alter the reader's takeaway, ask a reader who has not seen the draft or answer key to read the title, introduction and key findings first. Record what they think changed, who acted or decided, and the comparison or unit behind the main number, if any. Then show the full rendered article and ask where the thread broke or the takeaway changed. Check the answer against the evidence. If a break obscures the point, compare a local wording change with moving, combining or cutting the passage; preserve author-protected text. Fix any material misunderstanding and retest the affected edition. Reuse the existing review notes: one short note per edition with the passage, what the reader understood and the fix or reason to keep it. No separate record, schema or release gate is needed.

Use the publishing project's routes or deployment configuration as the authoritative list of editions. Record the language, exact reviewed manuscript or build input, and rendered route for each (for example, `en → posts/project.en.md → /posts/project/` and `fr → posts/project.fr.md → /fr/posts/project/`). Open each output and verify that the route renders the corresponding language and reviewed text; don't infer the list from whichever file is named README. If a claim changes, check the paired edition even when only one language was edited. Spelling fixes, repairs to links that still point to the same source, and purely visual layout fixes that leave meaning and reader context intact do not require another fresh reader; still run existing checks and inspect affected output.

## Resolve objections before release

A material misunderstanding or a missing answer sends the passage back to its owner. Correct the text or underlying analysis, rebuild affected outputs and repeat the test with a fresh reader. Retain the initial misunderstanding and the revised answer. Withhold a finding that still requires guessing. The coordinator closes the review only after the evidence supports the wording and the release checks pass.

If independent agents are unavailable, use a separate human reader where possible. Otherwise record a self-review, reconstruct the comparison from the data by a separate method and document what remains untested. A readability score cannot demonstrate comprehension. Record a text-only review separately from any visual inspection still needed.
