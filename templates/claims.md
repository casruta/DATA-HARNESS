# Register adapter

Use the project's own CSV reader to build two dictionaries per measure. Supply metric, geography, unit, denominator, prices, coverage, period_basis, integer year, status, source (path and row keys) and value. Use the literal string "none" for inapplicable denominators and prices. For rates supply numerator, population, scale and an absolute rounding bound in rate units. Include the base year and currency in constant price labels. Use separate dictionary keys for source vintages and formulas where needed.

Call claim(id, earlier, later) from tools/check_claims.py for each comparison. Save the resulting list as JSON following [the register schema](../schemas/claims.schema.json). Print each headline on its own line in a publication file. At release, rebuild expected records independently from approved inputs and call verify(saved, expected, publication_text). Use changes(saved, expected) before approving a replacement. A register compared against itself gives no independent protection.

The release check warns when a number in a reviewed article matches no claim. A match does not show that the sentence is right.

Check other prose, causal claims, translations, charts and captions separately. Use a project renderer or reviewed text snapshots to detect changes. Record the source, calculation and reviewer decision for findings outside simple endpoint comparisons.
