"""Small, dependency-free calculations. Keep precision until display."""
from math import isfinite
from statistics import fmean


def number(value):
    if isinstance(value, bool) or not isfinite(float(value)):
        raise ValueError(f"Invalid observation {value!r}")
    return float(value)


def ratio(value, denominator, scale=1):
    denominator, scale = number(denominator), number(scale)
    if denominator <= 0 or scale <= 0:
        raise ValueError("Expected positive denominator and scale")
    return number(number(value) / denominator * scale)


def constant_dollars(amount, index, reference):
    return ratio(amount, index, reference)


def change(start, end):
    start, end = number(start), number(end)
    delta = number(end - start)
    return dict(start=start, end=end, difference=delta,
                percent=ratio(delta, start, 100) if start > 0 else None)


def window(series, before, after):
    """Compare unweighted annual means, rejecting absent or repeated years."""
    years = [*before, *after]
    if not before or not after or len(set(years)) != len(years) or max(before) >= min(after):
        raise ValueError("Need distinct, ordered comparison periods")
    return change(*(fmean(number(series[y]) for y in group) for group in (before, after)))
