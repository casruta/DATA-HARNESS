"""Compare snapshots before replacing observations, geographical samples or claims."""
from math import fsum, isclose
from metrics import number


def _valid_key(value):
    return bool(value.strip()) if isinstance(value, str) else (
        value is not None and number(value) == value)


def revisions(before, after, keys, fields):
    """Compare raw scalar fields in two row sets. Preserve blank, zero and flag changes.

    Use identical representations across snapshots (e.g. csv.DictReader strings).
    Added and removed keys emit one record per field, even for empty observations.
    """
    if isinstance(keys, str) or isinstance(fields, str):
        raise ValueError("Pass keys and fields as lists")
    keys, fields = tuple(keys), tuple(fields)
    names = keys + fields
    if not keys or not fields or len(set(names)) != len(names):
        raise ValueError("Specify distinct key columns and observation fields")

    def index(rows):
        result = {}
        for row in rows:
            if not all(name in row for name in names):
                raise ValueError("Missing key or observation column")
            key = tuple(row[k] for k in keys)
            if not all(map(_valid_key, key)) or key in result:
                raise ValueError(f"Invalid or repeated key {key}")
            for field in fields:
                value = row[field]
                if value is not None and not isinstance(value, str):
                    number(value)  # Require finite values or explicit missing markers.
            result[key] = row
        return result

    old, new = index(before), index(after)
    changes = []
    for key in sorted(old.keys() | new.keys(), key=repr):
        kind = 'added' if key not in old else 'removed' if key not in new else 'revised'
        for field in fields:
            a, b = old.get(key, {}).get(field), new.get(key, {}).get(field)
            if kind != 'revised' or a != b:
                changes.append(dict(key=key, field=field, before=a, after=b, kind=kind))
    return changes


def coverage(values, weights):
    """Check a single period against the same independently fixed weights each time.

    The fraction measures represented weight. Missing regions block the mean.
    Callers must verify the frame covers the intended population or area.
    """
    if not weights or not all(map(_valid_key, values)) or not all(map(_valid_key, weights)) or set(values) - set(weights):
        raise ValueError("Check geography against the fixed frame")
    frame = {k: number(w) for k, w in weights.items()}
    if min(frame.values()) <= 0:
        raise ValueError("Expected positive geographical weights")
    seen = {k: number(v) for k, v in values.items() if v is not None}
    total = fsum(frame.values())
    missing = sorted(frame.keys() - seen.keys(), key=repr)
    fraction = fsum(frame[k] for k in seen) / total
    mean = None if missing else fsum((frame[k] / total) * v for k, v in seen.items())
    return dict(fraction=fraction, missing=missing, mean=mean)


def conclusion_change(before, after, *, material=None):
    """Flag changes to a signed estimate and its interval around a null of zero.

    Supply unrounded estimate, lower and upper, plus scope and decision metadata.
    Use None for a missing finding. Material is an absolute threshold in the
    estimate's units. Every revision requires review, even below the threshold.
    """
    if material is not None and number(material) <= 0:
        raise ValueError("Specify a positive material change threshold")

    def read(item):
        if item is None:
            return None
        if not {'estimate', 'lower', 'upper'} <= item.keys():
            raise ValueError("Missing estimate or interval")
        value, low, high = (number(item[k]) for k in ('estimate', 'lower', 'upper'))
        if low > high:
            raise ValueError("Reversed interval")
        return value, (value > 0) - (value < 0), (low > 0) - (high < 0)

    a, b = read(before), read(after)
    flags = []
    if a is None and b is None:
        raise ValueError("No findings supplied")
    if a is None or b is None:
        flags.append('added' if a is None else 'removed')
    elif before != after:
        if a[1] != b[1]:
            flags.append('direction')
        if a[2] != b[2]:
            flags.append('interval_support')
        delta = abs(b[0] - a[0])
        if material is not None and (delta >= number(material) or isclose(delta, number(material), rel_tol=1e-12)):
            flags.append('material')
        for k in sorted((before.keys() | after.keys()) - {'estimate', 'lower', 'upper'}):
            if k not in before or k not in after or before[k] != after[k]:
                flags.append(f'changed:{k}')
        if not flags:
            flags.append('revised')
    return dict(before=before, after=after, flags=flags, review=bool(flags))
