# Alberta and Canadian public records

Start each report with a question, population, geography, period and comparison. Use official Government of Alberta or Government of Canada publications. Confirm the original publisher and collection method even when an official portal hosts the file. Record unresolved gaps and the claims they affect.

## Find the right record

| Question | Where to start | Check before comparing |
| --- | --- | --- |
| What did Alberta plan to spend or actually spend? | [Alberta budget documents](https://www.alberta.ca/budget-documents) and the corresponding annual reports | Match the fiscal year, ministry responsibilities, reporting entity, accounting basis and program boundaries. Keep budget, forecast and actual columns separate. Record restatements. |
| How did a population, rate or price index change? | [Statistics Canada tables](https://www150.statcan.gc.ca/n1/en/type/data) | Record the table and vector or dimensions, geography, reference period, units, scale, status symbols, and release vintage. |
| Which administrative records exist? | [Open Alberta](https://open.alberta.ca/) and [Open Government Canada](https://open.canada.ca/en) | Follow the catalogue to the resource and data dictionary. Record coverage changes, redactions, revisions and release lag. Count records separately from people or events. |

## Register the evidence

Use one row per distinct source slice in a project register. For local snapshots, copy [the header](tools/sources.csv) to `evidence/sources.csv`. Save the original bytes below that directory. Run the checker from the adopting project root with Python 3.11 or newer.

```sh
python docs/tools/check_sources.py evidence/sources.csv
```

- Use a unique `id` for each row. Cite those IDs beside headline calculations. Identify the publisher's jurisdiction as `AB` or `CA`, independently of the geography measured.
- Give the original HTTPS resource URL, release date or edition, retrieval date (YYYY-MM-DD), reference period, geography, measure, unit, scale and status. Use a precise `locator` such as PDF page, row and column, workbook sheet and cell, or table ID and filters.
- Enter the relative snapshot path and its SHA-256 at acquisition. Preserve the download separately from cleaned data. For a revision, compare both versions and record affected claims before replacing a baseline.
- For retrieval-only projects, document the exact query, filters, retrieval method and source version. Verify a fresh retrieval in a temporary evidence directory. Record any unavailable vintage and its effect on reproducibility.

The checker verifies required fields, publisher jurisdiction codes, URL and date format, unique IDs and file hashes. Reviewers verify official provenance, source meaning and numerical accuracy. A changed web page may reflect layout changes alone. Inspect the content before accepting a revision.

## Check the analysis

1. Define the observation key and expected coverage. Reconcile extracted cells to the original headers, footnotes and totals. Check parentheses for negatives, thousands versus millions, duplicate rows, missing periods and joins that multiply observations. Preserve suppression and unavailable values separately from zero.
2. State how calendar, school and fiscal years align. Match geography and population definitions before calculating rates. For per-person estimates, document the denominator date and reject zero or unavailable denominators. Separate nominal amounts from constant dollars and justify the price index, geography and base period.
3. Recalculate each headline from the source rows. Report both comparison periods, the formula, rounding and the effect of revisions or outliers. Distinguish percent changes from percentage-point differences. Treat a zero comparison base as undefined for relative change.
4. Report every failed check, affected claim and resolution. Withhold unsupported comparisons. Link the source, exact plotted data and calculation from the README. Review sensitive row-level records before publication and use aggregate results where possible.

## Worked source review

- Alberta's [2023–24 annual report](https://open.alberta.ca/dataset/7714457c-7527-443a-a7db-dd8c1c8ead86/resource/07ed6ba1-ef6b-4201-860d-76f319b9eb40/download/goa-annual-report-2023-2024.pdf), printed page 7 (PDF page 11), shows 2,350 budgeted and 4,285 actual in the surplus row, in millions of dollars. Record two IDs with the same file hash. The difference of $1,935 million compares actual with budget in one fiscal year. Year-over-year change uses the prior actual of $11,641 million and yields −$7,356 million.
- [Statistics Canada table 18-10-0005-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000501) reports annual average CPI with 2002 = 100. Its Canada series and Alberta series answer different questions. For an Alberta fiscal-year adjustment, document the choice of geography and the alignment method before applying an index.
