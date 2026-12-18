# Narrative research articles

Choose this format when a reader wants to understand a finding through events, comparisons or decisions. Keep a complete report available when one exists. An essay can be shorter and follow its own sequence. Identify the format and the actual drafts in the adopting project.

[Confirm the question](RESEARCH_DESIGN.md#confirm-the-article-question) before starting. Choose an opening example that makes the user's focus concrete for the intended reader. End by answering the question and explaining what the evidence means for that reader. Do not retell the intake conversation.

## Build the argument

1. Open with the author's question and why it mattered. Use “I” for personal observations, methods and changes of mind the author can attest to. A personal opening may pose the question before revealing the answer.
2. Pick the clearest example or comparison. Explain what someone intended, what actually happened and why the difference matters. Introduce technical details only where they change the reader's interpretation.
3. Organize the evidence under short, specific headings. Questions work when the text answers them. Move from an example to a broader finding only after explaining whom the data cover, how you selected observations and what counts as one. Test the explanation against a counterexample.
4. Close with a concise answer, what changed the author's assessment and what remains uncertain. Keep a short, accurate disclosure of assistance and interests. Link the clean data and methods separately from the original records.

An essay needs no abstract, list of findings, fixed results headings, standalone methods section or appendix. Keep essential qualifications with the claims. Cut duplicate summaries before cutting evidence. Retain useful links and bookmarks when shortening an existing article.

## Walk through each graphic

Introduce the question the figure answers. Name the axes, units, period and meaning of colours, lines or symbols. Explain whether categories overlap, how to read gaps and zeros, and which comparisons are fair. Walk through one actual value and a useful comparison. Tell the reader what changes in light of that comparison. Give each figure accessible text, a caption and the exact data. Check that a reader can explain the result without relying on colour or following a link.

## Techniques from published reporting

- [ProPublica's examination of risk scores](https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing) pairs two cases, then checks the pattern across thousands of records and reports the supplier's objection. Ask what wider evidence would test the opening example and what the strongest competing explanation predicts.
- [Our World in Data's account of historical child mortality](https://ourworldindata.org/child-mortality-in-the-past) asks whether a striking historical comparison holds elsewhere. That question gives the reader a reason to move to evidence from other places and periods.

Use these examples to study structure. Preserve the author's voice, factual limits and vocabulary in each language. Check [citations and attribution](CITATION_STYLE.md), then [read for continuity](COHERENCE.md).

## Validate an essay

Use `python -B tools/check_structure.py --narrative en article.md` or substitute `fr` and the French draft. Keep the full-report check for the separate research report. Use the [coherence](COHERENCE.md) and [citation](CITATION_STYLE.md) adapters alongside the independent [meaning review](SEMANTIC_REVIEW.md). Verify all supporting inputs before renewing the review.
