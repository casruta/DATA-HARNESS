# Narrative research articles

Choose this format when a reader wants to understand a finding through events, comparisons or decisions. Keep a complete report available when one exists. An essay can be shorter and follow its own sequence. Identify the format and the actual drafts in the adopting project.

[Confirm the question](RESEARCH_DESIGN.md#confirm-the-article-question) before starting. Choose an opening example that makes the user's focus concrete for the intended reader. End by answering the question and explaining what the evidence means for that reader. Do not retell the intake conversation.

## Choose the output

The person who commissioned the research is the default audience. Start with their question or hypothesis, not a publication brief. [Signal whether the question needs a short answer or a full report](RESEARCH_DESIGN.md#signal-a-short-answer-or-a-full-report). Return a **research answer** unless a manuscript format was requested. State what the evidence supports, what counts against it, the best alternative explanation, and what would change the judgment. Say when the evidence is inconclusive. Do not publish an exploratory answer.

After establishing the findings, use either of these formats on request:

| Format | What the reader gets |
| --- | --- |
| **Academic Paper** | A research question, methods and sources, results, competing interpretations, and limitations. Use the [existing full report template](templates/research-report.md) and its structure checks for GitHub README reports and direct mirrors. |
| **News Analysis** | A subject-first headline followed by the defensible finding, a direct opening, and reporting that explains who acted, what they did, how the outcome changed, and who made the next decision. Use the adopting site’s existing section headings and visual layout. A standalone Data or Methods section is not required. |

Switching formats does not change the scope, findings, confidence, numerical results or causal claims. Keep the same reviewed evidence and calculations; re-review the final text for each edition. Follow the original research source policy in both formats.

### News analysis

- Write the headline as **Subject: Finding**, not as a teaser. Give the best-supported answer in the introduction. The article may open with the author’s own question or first guess when the answer follows within the first three short paragraphs. Keep the adopting publication’s section labels; apply the new headline format to the article title only.
- Compare cases on shared terms. Show how each case supports, qualifies or challenges the main finding, including what changed and what did not. Name the institutions that decided and the parties that asked. [Name individuals](PLAIN_LANGUAGE.md#when-to-name-a-person) only when they help the reader. Separate a request from a ruling, a changed approval from the eventual outcome, and a documented reason from an inference.
- Keep enough detail to make those links intelligible. Cut repeated summaries before cutting evidence. Include inline primary-source links and any scope, denominator, qualification or uncertainty that materially changes the conclusion. Keep detailed methods, source notes and calculations in the project’s research record; link to supporting material separately where useful.
- Take structure and attribution cues from published examples such as [Reuters’ comparison of cancelled Canadian pipelines](https://www.reuters.com/business/energy/canadas-cancelled-oil-pipeline-projects-2025-02-26/) and [ProPublica’s separate source notes](https://www.propublica.org/article/how-we-reported-oscars-story). Reuters, AP, CBC and The New York Times are editorial references, not replacements for source verification.

## Build the argument

[Find the point](WRITING_GUIDE.md#find-the-point) and [start from the author’s draft](WRITING_GUIDE.md#start-from-the-authors-draft) before arranging the evidence.

1. For News Analysis, open with the finding or with the question it answers, and say why it matters. A personal essay may hold the answer longer. Use “I” only for personal observations, methods and changes of mind the author can attest to.
2. Pick the three or four clearest examples and put the rest in a table. Explain what someone intended, what actually happened and why the difference matters. Introduce technical details only where they change the reader's interpretation.
3. Organize the evidence under short, specific headings. Questions work when the text answers them. Move from an example to a broader finding only after explaining whom the data cover, how you selected observations and what counts as one. Test the explanation against a counterexample.
4. Close with a concise answer, what it means for the debate that prompted the question, what changed the author's assessment and what remains uncertain. Disclose relevant interests. Link the clean data and methods separately from the original records.

An essay needs no abstract, list of findings, fixed results headings, standalone methods section or appendix. Keep essential qualifications with the claims. Cut duplicate summaries before cutting evidence. Retain useful links and bookmarks when shortening an existing article.

## Walk through each graphic

Introduce the question the figure answers. Name the axes, units, period and meaning of colours, lines or symbols. Explain whether categories overlap, how to read gaps and zeros, and which comparisons are fair. Walk through one actual value and a useful comparison. Tell the reader what changes in light of that comparison. Give each figure accessible text, a caption and the exact data. Check that a reader can explain the result without relying on colour or following a link.

## Techniques from published reporting

- [ProPublica's examination of risk scores](https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing) pairs two cases, then checks the pattern across thousands of records and reports the supplier's objection. Ask what wider evidence would test the opening example and what the strongest competing explanation predicts.
- [Our World in Data's account of historical child mortality](https://ourworldindata.org/child-mortality-in-the-past) asks whether a striking historical comparison holds elsewhere. That question gives the reader a reason to move to evidence from other places and periods.

Use these examples to study structure. Preserve the author's voice, factual limits and vocabulary in each language. Check [citations and attribution](CITATION_STYLE.md), then [read for continuity](COHERENCE.md).

## Validate an essay

Use `python -B tools/check_structure.py --narrative en article.md` or substitute `fr` and the French draft. Keep the full-report check for the separate research report. Use the [coherence](COHERENCE.md) and [citation](CITATION_STYLE.md) adapters alongside the independent [meaning review](SEMANTIC_REVIEW.md). Verify all supporting inputs before renewing the review.
