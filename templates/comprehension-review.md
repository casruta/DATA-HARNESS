# Reader comprehension review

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

## Connect the record to release checks

When the release directory contains README.md, add an editorial object to review.json alongside decisions and reviewed_files. Record each standalone Markdown chart by its image path. Follow the report convention of a separate image paragraph followed by a paragraph such as `**Figure 1. How did enrolment change?** The bars show the number of students.` Number the charts consecutively starting at one. Keep the number and first sentence together in bold. Link the plotted data in that same paragraph. Choose meaningful, exact excerpts for subject, comparison and unit. A short verified interpretation must appear verbatim in the review notes.

```json
{
  "editorial": {
    "decision": "pass",
    "report_sha256": "replace with the reviewed README digest",
    "record": "review/reading.md",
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

Include SHA-256 digests for README.md, the notes, each chart and each linked data file in reviewed_files. Use an empty figures object for a text-only report. Only record a pass after checking each item, including tables and any images embedded through HTML. The automated inventory covers standalone Markdown images. It checks approved wording and changed files. Reviewers must still verify meaning and numbers independently.
