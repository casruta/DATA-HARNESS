# Reader comprehension review

## Narrative article review

Use the [reverse outline](../COHERENCE.md#reverse-outline) for the editor’s review. Ask a fresh reader what the author set out to learn, how each section builds on the previous one and where the argument requires a leap. Can the reader distinguish a source’s statement from the author’s analysis? Have a separate reviewer check [each attribution](../CITATION_STYLE.md#establish-responsibility) against the evidence. Apply the shared checks below for headings, graphics, layout and first sentences.

## Data report review

Check the [research question and five section headings](../PLAIN_LANGUAGE.md#data-report-structure) in order. Record the original and final length for revisions. Ask a reader to find the input series in Data, explain one calculation and locate its result. Check translated headings and links. Keep each qualification with the number it describes.

Have the reader read the Introduction and Conclusion together. Ask what question or expectation opened the report, what the answer is and what remains uncertain. Record the reader’s answers. Have the verifier locate the supporting result and check that the population, place, period and comparison stayed the same. If the conclusion changes the question, adds evidence or claims more than the results support, revise and repeat this check.

## Heading review

Show the reader only the [headings](../PLAIN_LANGUAGE.md#compact-headings) for ten seconds. Ask where they would find two specific comparisons. Record any unclear or overlapping labels, revise them and check navigation in each edition.

## Paragraph spacing

Check [paragraph layout](../PLAIN_LANGUAGE.md#paragraph-layout) in each web edition at 375 px and desktop width. Confirm that consecutive paragraphs align on the left, have no first-line indent and show a single 1em gap. Include a paragraph following a sidenote when available.

## Questions for the reader

Give the reader only these questions and the published item under review. Ask the reader to identify missing information instead of guessing.

1. In your own words, what does the figure or table tell you?
2. Who or what does it cover, where and during which years?
3. What do the numbers measure? What units, population or price adjustments apply?
4. What is the comparison point? What would a zero, a negative value or a gap mean if shown?
5. Pick one plotted point or table entry. Explain its value and comparison in a complete sentence.
6. What conclusion would go beyond the evidence? Which words, if any, were unclear?

## Evidence for the verifier

Record the candidate version, reader and verifier roles, review mode, format and display size. Keep the answer key separate until the reader has responded. Use one row per item and attempt.

| Item and version | Reader’s interpretation and example | Source row, calculation and expected meaning | Disagreement and correction | Retest result and decision |
| --- | --- | --- | --- | --- |

Record the reader’s summary of the full report, its limits and any unresolved issues. Link the completed record from the project’s release review.

## Review attribution

Run `python -B docs/tools/check_readability.py --check-attribution README.md` on each Markdown draft, adjusting the path for your project. Exit status 1 means the scan found wording to review. It prints the paragraph’s starting line and the sentence. Check every edition, including summaries, headings, captions and tables, even when the scan finds nothing.

1. Ask **“A group of who, or a group of what?”** Ask the reader to name the party, its action, the institution that decided and the result for each case without opening another section.
2. Check each answer against the primary record. Distinguish filing an objection, winning a ruling and causing the final outcome. A missing name or an unsupported link between events requires a revision or an explicit statement of the evidence limit.
3. Record the passage, source location, correction and reader’s second answer. If the wording is justified, record why, for example a verbatim quotation or a defined aggregate. Withhold approval while any attribution remains unresolved.

The attribution scan also asks “Who made the decision?” for common English and French findings that put the author before a decision, such as “I identified proposals that stopped.” Cover the rest of the paragraph and ask the reader who acted and what they did. For a total, verify the breakdown immediately after the opening. Keep methods, quotations and statements about missing evidence accurate. Review the meaning even when no pattern matches.

Run the [AI writing review](ai-writing-review.md) separately. Record only concrete editorial issues and how the reviewer resolved them. A detector cannot certify authorship.

## Review active voice

Run `python -B docs/tools/check_readability.py --check-active-voice README.md` on each draft and translation. The tool prints a question and the passage for common passive constructions in English and French. It can miss indirect wording or flag a description of a state.

Read each passage and ask “Who did what?” When the source supplies an actor, put that actor before a direct verb wherever this improves clarity. Check for vague subjects even when the scan finds nothing. If you keep a passive sentence that might obscure responsibility, record why. Check quotations, uncertainty and causality after each rewrite.

## Review the first sentences

Run `python -B docs/tools/check_openings.py README.md > review/openings.txt` from the project root after creating the review directory. Adjust the path if the harness lives elsewhere. The tool prints the opening of each prose paragraph in order, with its source line number. It skips Markdown headings, code blocks, images and table rows. Check the output against the rendered report for unusual markup, abbreviations and missing or split sentences. Correct extraction errors before approval.

Give a fresh non-specialist reader the opening alone in each language, without a glossary or the other edition. Ask who the named organization is, what role it plays in the story, and what any unfamiliar term or abbreviation means in context. If the reader can repeat a label but cannot identify the actor, explain the relevance, or tell who made the decision, revise and repeat the opening check. Check later first mentions as they appear in the full draft; not every label needs a definition, but a broad label should not replace a known actor. Check that any first-mention link opens the original source at the relevant passage where feasible and supports the description. Check that later short forms still identify one party.

Record the reader’s unaided summary in the notes. For each unclear opening, record the line number, the point the reader missed, the revision and the retest result. Check that every question receives an immediate answer and each opening faithfully represents its paragraph. A reviewer decides whether the argument holds together. The software checks that the reviewed outline matches the current report.

## Connect the record to release checks

When the release directory contains README.md, add an editorial object to review.json alongside decisions and reviewed_files. Record each standalone Markdown chart by its image path. Follow the report convention of a separate image paragraph followed by a paragraph such as `**Figure 1. District school enrolment rose by 400 students in 2025 compared with 2019.** The bars show annual totals.` Number the charts consecutively starting at one. Keep the number and first sentence together in bold. Link the plotted data in that same paragraph. Choose meaningful, exact excerpts for subject, comparison and unit. A short verified interpretation must appear verbatim in the review notes.

```json
{
  "editorial": {
    "decision": "pass",
    "report_sha256": "replace with the reviewed README digest",
    "record": "review/reading.md",
    "point_first": {
      "outline": "review/openings.txt",
      "decision": "pass",
      "reading": "The district enrolled 400 more students in 2025 than in 2019."
    },
    "figures": {
      "figures/enrolment.png": {
        "subject": "school enrolment",
        "comparison": "compared with 2019",
        "unit": "students",
        "data": "tables/enrolment.csv",
        "reading": "The district enrolled more students in 2025 than in 2019."
      }
    }
  }
}
```

Copy the reader’s actual summary verbatim from the notes into `point_first.reading`. Include SHA-256 digests for README.md, the first-sentence outline, the notes, each chart and each linked data file in reviewed_files. Use an empty figures object for a text-only report. Only record a pass after checking each item, including tables and any images embedded through HTML. The automated inventory covers standalone Markdown images. It checks approved wording and changed files. Reviewers must still verify meaning and numbers independently.
