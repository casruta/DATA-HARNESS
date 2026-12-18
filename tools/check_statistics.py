"""Validate a project adapter's typed observations before calculating changes."""
from math import isclose
import re
from unicodedata import normalize
from metrics import change, number, ratio

FIELDS = ('metric', 'geography', 'unit', 'denominator', 'prices', 'coverage', 'period_basis')


def compare(a, b, *, small_base=None):
    for field in FIELDS:
        if not a[field].strip() or a[field] != b[field]:
            raise ValueError(f"Incompatible {field}")
    # Scale zero is arbitrary. Use an absolute trend or difference instead.
    unit = normalize('NFKC', a['unit']).casefold()
    if re.search(r'°\s*[cf]\b|\b(?:celsius|fahrenheit|degrees?\s+[cf])\b', unit):
        raise ValueError('Use absolute differences for Celsius or Fahrenheit, not percent growth')
    if int(a['year']) >= int(b['year']):
        raise ValueError("Expected increasing years")
    for row in (a, b):
        if not row['source'].strip() or row['status'] not in ('observed', 'revised', 'preliminary'):
            raise ValueError("Unavailable observation or provenance")
        if row['denominator'] != 'none':
            expected = ratio(row['numerator'], row['population'], row['scale'])
            tolerance = number(row.get('rounding', 0))
            if not isclose(expected, number(row['value']), abs_tol=tolerance):
                raise ValueError(f"Rate disagrees with inputs for {row['metric']}")
    if a['denominator'] != 'none' and a['scale'] != b['scale']:
        raise ValueError("Rate scale changed")
    result = change(a['value'], b['value'])
    flags = []
    if result['percent'] is None:
        flags.append('undefined growth')
    if small_base is not None and result['start'] < small_base:
        flags.append('small baseline')
    if a['status'] != b['status'] or a['status'] != 'observed':
        flags.append('check vintage')
    return result, flags


def reconcile(rows, total, *, rounding=0):
    keys = [key for key, value in rows]
    if not keys or len(set(keys)) != len(keys):
        raise ValueError("Empty or duplicate components")
    if abs(sum(number(v) for k, v in rows) - number(total)) > number(rounding):
        raise ValueError("Components disagree with aggregate")
