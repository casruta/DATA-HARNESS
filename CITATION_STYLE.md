# Cite evidence where it matters

## Establish responsibility

Search the existing archive first. Look for the original request, contemporaneous correspondence, reasons for the decision and evidence of what happened afterwards. Ask who proposed, opposed, recommended, decided, signed and acted. Name each material participant at the most specific level the evidence supports. Identify the relevant office, minister or director. For a judgment distinguish the authors, judges who joined the reasons and any dissent. A signature alone establishes who signed.

For a contested finding, seek independent confirmation and the strongest contrary evidence. Track which records rely on the same original account. Copies, translations and quotations of one statement share a source. A later record can establish a consequence even when it cannot independently confirm the motive. Explain what established the connection between an intervention and a decision. Say when the relative influence of several parties remains uncertain. One definitive order can establish its own terms.

[Reuters' sourcing guidance](https://reutersagency.com/about/standards-values/) emphasizes named sources and cross-checking. [ProPublica's investigation of undisclosed travel](https://www.propublica.org/article/clarence-thomas-scotus-undisclosed-luxury-travel-gifts-crow) illustrates why this matters. A flight record can establish an aircraft's route. Identifying a passenger needs further evidence.

## Keep citations concise

Finish the thought, then link a short parenthetical reference immediately after the claim. A paragraph can share one reference when the same passage supports all of it. Separate claims when speakers or evidence change. Give the full title and publisher in the source library. Use local punctuation and labels in each language.

| Record | What the reader should see |
| --- | --- |
| Report or letter | Author or institution, year, printed page such as p. 7 or pp. 7–9 |
| Judgment | Short case name, neutral citation and numbered paragraph |
| Legislation | Title or bill number, version and relevant section or clause |
| Data | Publisher, table or series identifier and period |
| Unpaginated material | Author, date and a meaningful heading when available |
| Original calculation | Author's explanation and a link to the exact inputs and method |

For a PDF, display the printed page and link to the physical page in the file. For example, a report with four preliminary pages might show p. 7 and use `#page=11`. Check both against the document. For annual publications, distinguish the reporting year from the publication date. Where one author issued several works in a year, use a short title or another unambiguous label. Never invent a locator.

## Verify before release

Record each claim, responsible parties, source ID, publisher, title, date, URL, exact locator, supporting passage and edition or file digest. Keep the printed page and PDF page in separate fields where applicable. Record what each source adds, its origin, contradictory accounts and the limits on attribution. Mark the author's interpretation explicitly.

Check that each rendered reference resolves to the intended record. Compare the wording with the surrounding passage in the original, including any qualification or dissent. Recompute derived figures. Review the same claims and links in translation. A valid URL or matching file digest cannot establish that a source supports a sentence. Correct or withhold unsupported claims.

## Connect a source register

Use `tools/check_citations.py` from the adopting project's build. Put `{{id}}` or `{{id1,id2}}` after the relevant sentence in each language template. Pass `render(text, records)` a dictionary keyed by those IDs. Each entry needs a publisher, title, localized short label with year or case citation, HTTPS url, locator, excerpt and sha256. Use the registered locator format `p. 7 (PDF p. 11)` to show the printed page and open the physical page. An optional `pin` must occur in the registered locator.

Run `verify_citations(templates, registers, drafts)` with matching language dictionaries for parallel, line-aligned editions. Check hashes independently against the retained files and include the evidence, labels and rendered texts in the reviewed inputs. Rendering verifies the references against that register. A reader must still verify the meaning of each passage and the publication year.
