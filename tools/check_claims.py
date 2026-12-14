"""Build and verify a register from independently supplied observations."""
from check_statistics import compare, FIELDS


def claim(key, a, b, *, small_base=None):
    values, flags = compare(a, b, small_base=small_base)
    pct = values['percent']
    display = 'undefined' if pct is None else f'{pct:+.1f}%'
    label = f"{a['geography']}, {a['year']}–{b['year']} | {a['metric']} ({a['unit']})"
    if a['prices'] != 'none':
        label += f", {a['prices']}"
    return dict(id=key, **{field: a[field] for field in FIELDS},
                years=[a['year'], b['year']], sources=[a['source'], b['source']],
                observations=[a, b], **values, flags=flags,
                headline=f"{label} {display}")


def verify(register, expected, report):
    if not expected or len({c['id'] for c in expected}) != len(expected):
        raise ValueError("Missing or duplicate claim IDs")
    if register != expected:
        raise ValueError("Register differs from evidence. Review the refresh diff.")
    lines = report.splitlines()
    for item in expected:
        if lines.count(item['headline']) != 1:
            raise ValueError(f"Incorrect or duplicate publication line for {item['id']}")


def changes(old, new):
    before, after = ({r['id']: r for r in rows} for rows in (old, new))
    for key in sorted(before.keys() | after.keys()):
        a, b = before.get(key), after.get(key)
        if a != b:
            yield dict(id=key, before=a, after=b,
                       reversal=bool(a and b and a['difference'] * b['difference'] < 0))
