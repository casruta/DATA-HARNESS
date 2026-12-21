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

Import `check_semantics` from the tools directory. In the project adapter, validate the article’s counts against its data and call `verify(drafts, lexicon, passages, review)`. Supply a mapping of language codes to complete Markdown strings and paths to the three input files. Include the profile, review and data in the project’s reviewed inventory.

After review, record the dictionary from `fingerprints(drafts, lexicon, passages)` as `sha256` in `semantic-review.json`. Add separate `reader` and `verifier` objects with distinct `name` values, a `decision` of `pass` and written `notes`. The build checks the exact decoded drafts, profile and passages. It rejects stale or missing reviews, unsupported excerpts and outstanding questions. Never regenerate approvals during builds.

## Test the article's conclusion

For a publication-profile article, map every evidence-bearing H2/H3 section to the conclusion before sign-off. A named case can support the conclusion, qualify its scope, or challenge the proposed explanation. A court overturning an approval is evidence of a change in legal status, not by itself evidence of permanent cancellation. Compare it with a case that was later reapproved and with a cancellation that had another documented explanation.

Use the existing `semantic-review.json` record. Add an `argument` object keyed by the current language codes. Each edition needs a short `conclusion` and `headline_limit` in its own language. Each row in `sections` needs a stable shared `id`, the one-based heading `line` in that edition, a `relationship` of `supports`, `qualifies` or `challenges`, known `evidence_ids` from the passage CSV, a `reason` for the link, and a `limit` stating what the evidence cannot establish. Translations may reorder cases or cite different passages but must use the same IDs and relationships.

Map visible sections with prose under H2/H3. Standard introduction, takeaways, conclusion, data, and source headings are not duplicate evidence sections; a Results container with case subheadings is not mapped separately. Use modest wording, not a forced verdict. Put the important qualification alongside the claim in the public copy.

The editor checks whether the headline, section sequence and conclusion agree. The separate verifier follows the citations, looks for an overlooked competing explanation, and checks the strength of attribution. A completed map does not verify causation or editorial judgment.

Adopting publication adapters call `verify(drafts, lexicon, passages, review, require_argument=True)` and record `fingerprints(drafts, lexicon, passages, argument=argument)` after independent review. Old adapters remain compatible. A changed map, edition or passage register needs a new review; never refresh the hashes as part of a routine build.
