# Test whether the finding depends on the comparison

1. Fix the primary years and reason in the protocol. Keep them even if alternatives reverse the finding. Check boundary, classification, calendar, index and sample changes before interpreting alternatives.
2. With comparable coverage, run adjacent starts, a multi-year baseline, equal-length windows, the full series and annual changes. Use metrics.window for equally weighted annual means. Specify any weighting. Record missing years and exclusions. Label exploratory comparisons crossing known definition changes.
3. Recompute rankings by absolute difference and relative growth. Show both when they diverge. For small counts, report the actual observations, display precision and sensitivity to one event. Explain suppression and sampling or recording uncertainty. Justify thresholds for each dataset.
4. Examine exceptional periods, breaks and revised series. Compare primary estimates with leave-one-period-out estimates where appropriate. Avoid joining nonconsecutive years when omitting observations. Keep outliers in the primary analysis unless a documented data error requires correction.
5. Flag any direction reversal, change in leading category, material change in size or inference, or unstable near-zero share. Publish the relevant alternative with its explanation. If the evidence no longer supports the claim, narrow or withdraw it.

For studies using research JSON, record the [variations and outcomes](templates/research/README.md#challenge-each-finding) for each finding. Explain why the chosen changes test a credible alternative. For qualitative findings, describe how the interpretation changed when you varied source selection or classification.

## Refresh

Retain immutable source snapshots or approved retrieval instructions with hashes. Compare source metadata, keys added or lost, historical values, classifications and denominator revisions before re-running. Keep the previous register until review. Save the before and after records for affected claims, reversals, ranking changes, figures and prose. Rebuild every dependent table, graphic, notebook and export, including outputs with unchanged rounded values. Run the release checks again and retain the diff with review decisions.

## Review annual trends and changing samples

Use the [annual series functions](tools/series.py) for comparable, consecutive annual observations. Distinguish the share of successive years that increased from the fitted change per decade. State the number of transitions, including ties. Define a primary period, units, population, fixed geographical weights and hypotheses before examining slopes. Never convert temperatures in Celsius to percentage growth.

From the adopting project's root, put the copied tools directory on the Python path. This example uses invented observations to show the interface.

```python
import sys
sys.path.insert(0, 'docs/tools')
from revisions import coverage, revisions, conclusion_change
from series import trend, holm

weights = {'north': 3, 'south': 1}
panel = {year: {'north': year - 2000, 'south': 4} for year in range(2000, 2032)}
annual = {year: coverage(values, weights)['mean'] for year, values in panel.items()}
fit = trend(annual)
print(fit['up'], fit['n'] - 1, fit['per_decade'], fit['low'], fit['high'])
print(holm([0.01, 0.04, 0.20]))
```

- Check the weights against independent boundary or population records. A fixed sample of cities can describe those cities alone. Report the missing weight and withhold the aggregate if a required part of the frame is absent. Define a separate sensitivity sample if needed.
- Use the slope to describe a linear average rate. Compare the median pairwise slope and leave-one-year-out range. Examine residual plots, persistence and variance. The approximate 95% interval resamples consecutive blocks of detrended residuals with wraparound. Its assumptions include short-range dependence and stable residual behaviour. Repeat with other block lengths. Report the seed, number of draws, block size, interval and diagnostics. Eight years is an input check. It cannot establish whether the series is long enough for a particular claim.
- Define the family of primary tests and error threshold in advance. Pass their two-sided probabilities together to holm. Report raw and adjusted probabilities. Individual intervals do not provide simultaneous coverage. Disclose unavailable outcomes and avoid selecting subgroups after seeing results. For rare events, irregular years, structural changes or strongly changing variance, choose a model appropriate to the data or limit the finding to a descriptive comparison.
- Use [revisions](tools/revisions.py) with explicit key and field lists on matching raw representations. Include quality flags. Call conclusion_change on unrounded findings with estimate, lower, upper and relevant metadata such as period, geography and units. Pass None for an added or removed finding. The interval check assumes a null of zero. Record changes to sign, support, scope and decision even when displayed values round identically. A materiality threshold adds a flag. All changed records need review.
- Keep the prior release immutable. Verify the source and calculation independently before renewing file hashes. A model interval excludes errors in source measurement, geographical coverage and methodology unless these uncertainties were explicitly modelled.
