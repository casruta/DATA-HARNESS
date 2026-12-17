# Building a source lexicon

Before drafting, write down what one row represents. Keep separate entries for the thing studied, the request, the decision and what happened next. Use this vocabulary when planning sentences and again during [semantic review](SEMANTIC_REVIEW.md).

1. Export a UTF-8 CSV with unique `source_id` and verbatim `excerpt` columns. Keep a source register linking each ID to the document, date, location and original URL. Preserve qualifications and negation.
2. Compare how authors use a term. Read the surrounding sentences and identify who acted, the verb, its object and any conditions. Check at least one example where a similar phrase has a different effect. A party may withdraw an application, withdraw an objection or leave a hearing while maintaining its objection.
3. Write a plain definition and a natural sentence for each language. Treat translations and paraphrases as editorial examples. Reserve quotation marks for source wording. Preserve the author’s conversational voice in personal passages.
4. Add narrow, project-specific questions for demonstrated mistakes. Include a test for each mistake and a legitimate nearby use. Keep valid uses when refining a rule. Review the profile whenever the unit or evidence changes.

## Profile format

This miniature profile illustrates one language. For a bilingual profile add `fr` to `languages` and supply French meanings, examples, patterns and prompts for every entry. The evidence must match the original language.

```json
{
  "languages": ["en"],
  "terms": {
    "project": {
      "forms": ["project", "projects"],
      "evidence": {"A1": "the project opened"},
      "en": {"meaning": "One development", "example": "The project opened in May."}
    }
  },
  "terminology": {
    "unit": {"term": "project", "en": ["\\b17 disputes\\b", "What does one row count?"]}
  },
  "reasoning": {
    "cause": {"term": "project", "en": ["objected.{1,50}therefore", "What evidence connects the objection and the outcome?"]}
  }
}
```

Run `python -B docs/tools/build_lexicon.py lexicon.json passages.csv`. It verifies each selected quotation by ID and counts rows containing each literal form, ignoring case. Repeated passages can inflate counts. A frequent word may describe several things, and a rare word may be the precise legal term. Read the cited document before adopting its language.

Use trusted, reviewed patterns only. Each rule references one term and pairs a Python regular expression with a question. Choose a short context, bound distances between words and avoid nested repetition.
