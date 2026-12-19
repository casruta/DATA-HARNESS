# Final editorial review

Run this review for each article and translation before pushing a release. Start while the prose is still editable. The goal is to improve the article and test what a reader takes away from it. The build checks the saved work and never grants approval.

## Plan and test the order

Before drafting or editing, record the reader’s starting point, intended understanding, discoveries in sequence and material to leave out. Use the [composition plan](research/COMPOSITION.md#set-up-one-manuscript) when available. For an existing article, retain those four notes separately until you generate the candidate record.

Have the independent editor [read across breaks](../COHERENCE.md#read-across-breaks) with the headings and citations hidden. Read the last paragraph before each break with the first two after it. Restore the complete edition and check whether the placement of a table, example or definition asks readers to infer a missing step.

## Compare two versions

1. The writer states the answer the evidence supports in one sentence. Compare it with the headline, opening, key findings and conclusion. Preserve the author's question, voice, quotations and any protected passages.
2. An independent editor finds the weakest **editable** passage. Look for a missing definition, a number without a clear denominator, a jump between cases, a buried example or an unsupported implication. Keep the original. Compare a sentence-level revision with a version that moves, combines or cuts material. For a short passage, try changing the order of its facts. Which version makes the relationship clearest with the least added explanation? Check accuracy, voice, chronology and the limits on each claim. Choose either version or retain the original, apply the choice and explain the tradeoff.
3. A separate critic gives the strongest plausible misreading and identifies the words that invite it. The editor addresses it or explains which evidence and wording already rule it out. Check the result against the actual sources. If the issue concerns a protected introduction, clarify the first editable passage and test the opening again. Keep the introduction intact. Escalate a remaining material conflict to the author.
4. Regenerate the article, citations and translated editions. Repeat affected research, composition, figure and source checks. Keep earlier records. An editor can retain a deliberate stylistic choice when readers interpret it accurately.

For example, “Attendance rose by 20” can imply 20 additional people. If the register counts door entries, try “The library recorded 20 more entries. One person could enter several times.” Verify the counting rule before keeping the revision.

## Give a fresh reader the opening

Use one reader per exercise who has not seen the analysis, previous reviews, full draft or answer key. Keep the [first sentences exercise](comprehension-review.md#review-the-first-sentences) and the isolated chart reading separate. A writer, editor, critic or verifier cannot supply the blind reading.

From a release directory, point `tool` at the installed checker. The commands below print the opening and a blank working record. Use new working filenames for later drafts. Use `--protect-introduction` when the author has reserved that section. Keep the original fingerprint across revisions and retain any project test against the approved source.

```sh
tool=docs/tools/check_final_review.py
python -B "$tool" en=README.md --opening > opening-en.md
python -B "$tool" en=README.md --template --protect-introduction > candidate-review.json
```

For two languages, pass both `en=README.md fr=README.fr.md` to the template and verification commands. Generate each opening separately. Substitute `article.md` for an essay. Compare the extracted prose with the rendered page. If the Markdown has unusual formatting, supply the corresponding rendered excerpt. Only the reader copy goes to the reader.

Give the reader the title, introduction and key findings. For an essay without a findings list, stop at the end of the introduction. Save the reader's first answers before sharing the whole piece.

- What question does the author ask?
- What answer or expectation do you take away so far?
- What does the main number count? If none appears, say what you would need to know.
- What remains uncertain? What conclusion would go too far?
- Where did you pause or reread? If everything was clear, say what helped.

Then show the full rendered edition. Ask for the main finding, its limits and anything that changed the reader's interpretation. Record which passage made the difference. A narrative can intentionally leave a question open. A later definition that reverses the reader's understanding of an earlier statistic calls for an edit.

Ask the reader to identify the first place they lost the question or their attention drifted (`lost_thread`), why each new example appeared (`examples`), what felt premature or repetitive (`cuts`), where the prose sounded forced or mechanical (`transitions`) and how the ending changed their view of the opening example (`ending`). If nothing was confusing, record what made the reasoning clear. Keep the first answers even when they suggest an edit.

## Verify and revise

A separate verifier checks both readings against the sources and the intended question. Record the expected answer and cite specific evidence, including the unit, relevant actor and uncertainty. Resolve disagreements before sign-off. Save one entry per language in `final-review.json`. The template supplies the exact fields.

| Field | What to retain |
| --- | --- |
| `writer`, `protected_intro_sha256` | Writer identity and the original protected section fingerprint, or null when editable. Protection covers the Introduction H2 through the line before the next H2. |
| `plan` | Record `start`, `finish`, `discoveries` and `cuts`. In sequential composition these must match the narrative plan’s `continuity` object. |
| `paragraphs` | For each prose line in the template, fill in `inherit`, `add`, `why_now`, `next` and `edit`. Consider removal or relocation. Give the opening its question and the last paragraph its resolution. |
| `boundaries` | Keep each line and kind in order. State the `question` and locate the `answer`, or explain a deliberate break. |
| `editor` | Name, weakness, original, `sentence_edit`, structural `alternative`, choice (one of those three keys) and reason. Copy the chosen Markdown exactly from the final editable text. The template pins the structural review to the draft with `sha256`. |
| `critic` | Name, plausible misreading and response. |
| `readings` | One entry per attempt with the draft fingerprint, reader identity, unaided opening answers, full reading, verifier identity, expected answer and evidence. |
| `interpretation`, `decision`, `issues` | The verifier records `accurate`, `pass` and an empty list only when both readings are sound. Record `misleading`, `revise` and each material discrepancy otherwise. |

For a material issue, retain the original reading. Add an issue such as the following to that attempt's `issues` list.

```json
{
  "passage": "Attendance rose by 20.",
  "problem": "The reader counted distinct visitors.",
  "correction": "Name the unit and explain repeat entries next to the count.",
  "status": "open"
}
```

After revising, set the issue status to `corrected` and append the new draft's blank reading from a fresh template. Have another fresh reader repeat both stages. Repeat the structural review for the revised draft using its new template. Keep the original protected fingerprint, the earlier readings, the current editor comparison and critic response. A corrected issue alone cannot close the review. A pass requires a new version and reading. Archive completed reviews before starting a later release. Never generate answers, renew approvals or replace a protected fingerprint in a build.

## Connect to publication

```sh
python -B "$tool" en=README.md --review final-review.json
```

- For a [file-based release](comprehension-review.md#connect-the-record-to-release-checks), include the final record and each published Markdown file in `reviewed_files`. The checker looks for `README.md` or, in its absence, `article.md`, plus the matching `.fr.md` if present. For custom paths or a French primary edition, set a top-level `editions` map in `review.json`, for example `{"en":"article.md","fr":"translations/article.md"}`. Keep distinct publications in separate release directories. Numerical releases without an article need no editorial record.
- For [sequential composition](research/COMPOSITION.md), keep the record in the project root. The final reader must be new to the research and composition reviews. Use the same writer as the plan.
- For a [semantic review](../SEMANTIC_REVIEW.md), keep the record beside the semantic review or supply its path with `final_review=`. The final reader must be independent of the earlier semantic reading and verification. Reuse the same final record across checks of the same editions.
- For generated translations, pass the complete language-to-Markdown mapping to `check_editorial(root, review, drafts=drafts)`. For a custom build, call `check_final_review.verify_final(drafts, records)` with that mapping and the parsed final record. Bind the record, drafts and evidence to the project's reviewed inventory. A site that adapts a report should check the exact editions it publishes.

Keep reviews private when needed. Scores, sentence length and style prompts remain advisory. The checker verifies coverage, distinct recorded roles, version matches, the chosen wording and the correction history. Reviewers judge accuracy and clarity. Software cannot certify identity, blindness or the truth of an answer.
