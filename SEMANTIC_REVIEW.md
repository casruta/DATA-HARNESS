# Review meaning before publication

Start with the [source lexicon](LEXICON.md). For a decision, name the person or institution, the action and its object. Give the reason the record supports. Explain the next step separately. For methods, say what you counted or compared. For an argument, open with the claim, connect the evidence and explain any limit that changes the conclusion.

## Check the draft

Use each language’s actual Markdown. Run these commands from the adopting project.

    python -B docs/tools/check_terminology.py lexicon.json en README.md
    python -B docs/tools/check_semantics.py lexicon.json en README.md

The second command includes the first scan and adds paragraph questions. Both report the paragraph’s starting line, matching phrase, prompt, evidence IDs and an example. They return 1 on a match. Inspect headings, tables and captions too. The scanner skips common quotation and code formats. Review complex Markdown, quotations and references manually. A pattern can miss a paraphrase or flag a valid use. Correct the draft or narrow the rule with a regression test. Never substitute example text automatically.

## Read and verify

1. A fresh reader reads the openings first and then the full article. Ask what one number counts, who acted, what changed, what remained open and how the next paragraph follows. Compare headings, tables and conclusions across languages. Record the reader’s own summary.
2. A separate verifier traces claims to the underlying records, checks verbs and objects against the original language and recomputes totals. Distinguish a request from a ruling, chronology from causation and a selected sample from a national estimate. Record specific sources and corrections.
3. Resolve discrepancies and repeat the affected reviews. No pattern scan can establish causation, judge all reasoning or authenticate reviewer identity.

## Connect the build

Complete the [final editorial review](templates/final-review.md) of every edition with a fresh reader. Store `final-review.json` beside `semantic-review.json` or pass the path as the `final_review` keyword to `verify`. Include both files in the reviewed inventory. Use the same final record for the other checks of these drafts.

Import `check_semantics` from the tools directory. In the project adapter, validate the article’s counts against its data and call `verify(drafts, lexicon, passages, review)`. Supply a mapping of language codes to complete Markdown strings and paths to the three input files. Include the profile, review and data in the project’s reviewed inventory.

After review, record the dictionary from `fingerprints(drafts, lexicon, passages)` as `sha256` in `semantic-review.json`. Add separate `reader` and `verifier` objects with distinct `name` values, a `decision` of `pass` and written `notes`. The build checks the exact decoded drafts, profile and passages. It rejects stale or missing reviews, unsupported excerpts and outstanding questions. Never regenerate approvals during builds.
