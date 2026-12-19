# Read for continuity

Read the complete draft in each language. A paragraph can stand up to fact checking yet leave the reader unsure why it appears here.

Use [the composition workflow](templates/research/COMPOSITION.md) while writing. Compare consecutive sentences as you go, then use the reverse outline below to challenge the structure of the complete draft.

## Work from the reader's question

- **Within sentences**, put a familiar person, object or fact near the start. Give new information room at the end. Use a pronoun only when the reader can identify its subject. Repeat the precise noun when a synonym would change the meaning.
- **Between sentences**, say what changed. Check whether “this” refers to a finding, a decision or an entire sequence. Read aloud for repeated openings, awkward pauses and strings of sentences with the same rhythm.
- **Between paragraphs**, carry forward a specific detail and show what it leads to. “The auditors then tested those invoices” identifies the connection. “Consequently” would imply a cause that a timeline alone cannot establish. A clear shift in time or subject can be enough.
- **Across sections**, ask what question the previous section leaves open and how the next section answers it. Move an explanation earlier if readers need it to interpret a chart or a decision.
- **Across the whole article**, read the opening and conclusion together. Check that they concern the same population, time period and question. Remove new claims from the conclusion or establish them in the body.

The [Harvard Writing Center's guide to transitions](https://writingcenter.fas.harvard.edu/transitions) illustrates how familiar information can connect adjacent paragraphs. Try removing a transition word. If the logic disappears, explain the relationship in the sentences themselves.

## Read across breaks

Before drafting, identify what readers already know, what they should understand at the end and what discoveries change their minds along the way. Give every example a job. Decide what can go in a note or disappear. Preserve this plan when revising an existing article.

Read the uninterrupted prose first. Then inspect each break in context, including breaks where adjacent paragraphs share vocabulary.

```sh
python -B tools/check_coherence.py en article.md --prose
python -B tools/check_coherence.py en article.md --boundaries
```

The first command hides headings, parenthetical linked sources, source lists, tables, images and numbered captions. The second shows the last paragraph before each internal heading, table or figure and up to two paragraphs after it. Line numbers refer to the original Markdown. Adjacent breaks may share context. Check each separately with the rendered page in view. Compare the extracts with the original for unusual markup, including HTML or custom captions. Repeat with `fr` for a French edition.

For every paragraph, identify the detail it inherits, what it adds, why it belongs here and what it leaves for the next paragraph. Try cutting or moving it. At each break, identify the question that crosses it and where the reader finds an answer. A change of scene may work without an explicit connection. Record why. Restore headings, citations, captions and figures before testing the final edition.

For instance, a school closed after a public hearing. The next paragraph opens with a new school's budget. A sentence about both schools could smooth the change of subject while leaving a basic question unanswered. Try moving the board's vote and reasons ahead of the budget. If the vote explains the closure and the new school played no part, cut the budget. Check the minutes before attributing the vote to the hearing.

## Reverse outline

Adapt [Purdue OWL's reverse outline](https://owl.purdue.edu/owl/general_writing/the_writing_process/reverse_outlining.html). After drafting, record one short summary per paragraph and explain what it contributes relative to the preceding one. Describe the opening's purpose in the first row. For example, a paragraph that compares invoices with receipts might test whether an earlier spending authorization led to payment.

From the harness root, generate a working copy once. Preserve each paragraph’s starting line in `line`. Fill in `summary` and `link` with 2–60 words each, then check the saved outline. Use a new working path when revising so earlier notes survive.

```sh
python -B tools/check_coherence.py en article.md --template > outline.json
python -B tools/check_coherence.py en article.md --outline outline.json
```

Read the outline on its own. Where two rows play the same role, consider merging them. Where a row asserts a cause, find the evidence connecting it to the preceding event. Check each translated edition against its actual paragraphs. Share notes only if both drafts have matching positions and meaning.

## Independent reading

The [final editorial review](templates/final-review.md) tests the opening before the reader sees any later qualifications. An explanation for a coherence prompt can justify retaining a sentence. It cannot close a material misunderstanding in the final review.

Have a fresh reader summarize the first sentences and then the complete article. Record any change in understanding and the passages that caused it. A separate verifier checks the evidence, chart interpretation and the strength of each causal claim. Use the [review workflow](AGENT_WORKFLOW.md) and [reader questions](templates/comprehension-review.md). Resolve material disagreements and review the corrected text again.

Treat automated warnings as reading prompts. A complete outline establishes coverage alone. Preserve the reviewed drafts, outline, evidence and independent readings together. When any of them changes, inspect the diff and renew the affected review before publication.

For publication call `verify_reading(drafts, outline, resolutions)` from the article adapter. Pass the current language-to-Markdown dictionary, the completed outline and a dictionary mapping each exact prompt from `scan(text, language)` to the editor’s response. A justified transition may remain. A missing or obsolete response requires another reading. Include all three inputs in the independent review fingerprints.
