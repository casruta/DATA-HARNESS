"""Diagnostics for one comparable observation per year, in original units."""
from collections.abc import Mapping
from math import fsum, sqrt
from numbers import Integral
from random import Random
from statistics import fmean, median, quantiles

from metrics import number


def holm(pvalues):
    """Adjust a prespecified family of p-values, keeping the original order."""
    values = [number(p) for p in pvalues]
    if not values or any(not 0 <= p <= 1 for p in values):
        raise ValueError("Expected a nonempty family of probabilities")
    adjusted = [0.0] * len(values)
    floor = 0.0
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        floor = max(floor, min(1.0, (len(values) - rank) * values[i]))
        adjusted[i] = floor
    return adjusted


def _weights(years):
    """OLS slope weights per decade, including an intercept."""
    center = fmean(years)
    ss = fsum((x - center) ** 2 for x in years)
    return [10 * (x - center) / ss for x in years]


def _slope(weights, values):
    return fsum(w * v for w, v in zip(weights, values, strict=True))


def trend(rows, *, block=None, draws=1999, seed=2026):
    """Return OLS and Sen trends per decade for consecutive integer year/value pairs.

    Resample detrended residuals in circular blocks. Use a basic 95% interval
    and a two-sided zero-slope test using the absolute bootstrap errors.
    Assumes linear signal and stationary, short-memory, constant-variance noise.
    Check residuals, alternative block lengths and changing coverage separately.
    Eight observations is a computational guard, not evidence of adequate power.
    """
    pairs = []
    for year, value in rows.items() if isinstance(rows, Mapping) else rows:
        if isinstance(year, bool) or not isinstance(year, Integral) or value is None:
            raise ValueError("Expected an integer year and finite measurement")
        pairs.append((int(year), number(value)))
    pairs.sort()
    n = len(pairs)
    if n < 8 or any(b != a + 1 for (a, _), (b, _) in zip(pairs, pairs[1:])):
        raise ValueError("Need at least eight consecutive years without duplicates")
    if block is None:
        block = round(n ** (1 / 3))
    if type(block) is not int or not 1 <= block <= n // 2:
        raise ValueError("Choose a block length from one to half the record")
    if type(draws) is not int or draws < 199:
        raise ValueError("Use at least 199 bootstrap draws")
    years, y = zip(*pairs)
    weights = _weights(years)
    center = fmean(years)
    mean = fmean(y)
    deviations = [v - mean for v in y]
    slope = _slope(weights, deviations)
    sen = median(10 * (v - u) / (b - a)
                 for i, (a, u) in enumerate(pairs) for b, v in pairs[i + 1:])
    # Keep calendar spacing when removing a year.
    omitted = [_slope(_weights(years[:i] + years[i + 1:]), deviations[:i] + deviations[i + 1:])
               for i in range(n)]
    influence = max(range(n), key=lambda i: abs(omitted[i] - slope))
    up = sum(v > u for u, v in zip(y, y[1:]))
    down = sum(v < u for u, v in zip(y, y[1:]))

    rng = Random(seed)
    residuals = [(v - slope * (year - center) / 10) * sqrt(n / (n - 2))
                 for year, v in zip(years, deviations)]
    circular = residuals * 2
    errors = []
    for _ in range(draws):
        sample = []
        for _ in range(0, n, block):
            start = rng.randrange(n)
            sample.extend(circular[start:start + block])
        errors.append(_slope(weights, sample[:n]))
    cuts = quantiles(errors, n=40, method='inclusive')
    p = (1 + sum(abs(error) >= abs(slope) for error in errors)) / (draws + 1)
    return dict(start=years[0], end=years[-1], n=n, up=up, down=down, ties=n - 1 - up - down,
                per_decade=slope, low=slope - cuts[-1], high=slope - cuts[0], p=p,
                sen_per_decade=sen, omit_min=min(omitted), omit_max=max(omitted),
                influential_year=years[influence], reversal=any(m * slope < 0 for m in omitted),
                block=block)
