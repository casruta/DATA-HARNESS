"""Check study links and decisions. Do not infer truth from a successful check."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

NAMES = ('design', 'evidence', 'findings')
HARNESS = Path(__file__).resolve().parents[1]
SCHEMAS = HARNESS / 'schemas'
TEMPLATES = HARNESS / 'templates' / 'research'


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate key or ID {key}')
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique)


def index(rows):
    return unique((row['id'], row) for row in rows)


def check_file(root, name):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise ValueError('Install tools/research-requirements.txt for research JSON') from exc
    schema = read(SCHEMAS / f'{name}.schema.json')
    data = read(root / f'{name}.json')
    errors = Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data)
    first = next(errors, None)
    if first:
        raise ValueError(f'{name}.json {first.json_path} {first.message}')
    return data


def writing_brief(plan, report=None):
    """Combine shared instructions with one validated study, without editing either."""
    brief = {
        'guidance': check_file(TEMPLATES, 'writing'),
        'study': {k: plan[k] for k in ('study_id', 'question', 'audience', 'purpose',
                                      'scope', 'method', 'robustness', 'independent_check')},
    }
    # Earlier designs did not record a motivation. Never guess one.
    brief['study']['motivation'] = plan.get('motivation')
    if report is not None:
        brief['findings'] = [f for f in report['findings'] if f['verdict'] != 'withheld']
        brief['withheld_ids'] = [f['id'] for f in report['findings'] if f['verdict'] == 'withheld']
        brief['key_findings'] = report['key_findings']
        brief['conclusion'] = report['conclusion']
    return brief


def check(root, *, plan_only=False, claims=None, brief=False):
    plan = check_file(root, 'design')
    tests = index(plan['tests'])
    dates = [plan['planned_on']] + [a['date'] for a in plan['amendments']]
    if dates != sorted(dates):
        raise ValueError('Amendments must follow the plan in date order')
    if plan_only:
        if brief:
            return writing_brief(plan)
        return {'study_id': plan['study_id'], 'tests': len(tests)}

    evidence = check_file(root, 'evidence')
    report = check_file(root, 'findings')
    if not plan['study_id'] == evidence['study_id'] == report['study_id']:
        raise ValueError('Different study IDs')
    sources = index(evidence['records'])
    for key, record in sources.items():
        url = urlsplit(record['url'])
        if not url.hostname or url.username is not None or any(c.isspace() for c in record['url']):
            raise ValueError(f'{key} invalid public source URL')
    findings = index(report['findings'])
    by_test = unique((f['test_id'], f['id']) for f in findings.values())
    if tests.keys() != by_test.keys():
        raise ValueError('Each planned test needs one decision, including withheld claims')
    claimed = index(claims or [])
    used = set()
    allowed = set()
    for key, f in findings.items():
        pro, con = set(f['supporting']), set(f['contrary'])
        if pro & con or not (pro | con) <= sources.keys():
            raise ValueError(f'{key} missing or conflicting evidence IDs')
        used.update(pro | con)
        if not set(f.get('claim_ids', [])) <= claimed.keys():
            raise ValueError(f'{key} missing numerical claim ID')
        if f['verdict'] == 'withheld':
            continue
        if not pro:
            raise ValueError(f'{key} lacks supporting evidence')
        if f['inference'] == 'causal effect' and (
                plan['purpose'] != 'causal inference' or not f.get('counterfactual')):
            raise ValueError(f'{key} causal effect needs a causal design and counterfactual')
        if f['inference'] == 'forecast' and plan['purpose'] != 'forecasting':
            raise ValueError(f'{key} requires a forecasting design')
        allowed.add(key)
    if used != sources.keys():
        raise ValueError('Unused evidence IDs ' + ', '.join(sorted(sources.keys() - used)))
    for section in ('key_findings', 'conclusion'):
        if not set(report[section]) <= allowed:
            raise ValueError(f'{section} contains an unknown or withheld finding')
    if brief:
        return writing_brief(plan, report)
    return {'study_id': plan['study_id'], 'tests': len(tests), 'records': len(sources),
            'withheld': sorted(findings.keys() - allowed),
            'links': [{'test': t, 'finding': key, 'verdict': findings[key]['verdict'],
                       'supporting': findings[key]['supporting'], 'contrary': findings[key]['contrary']}
                      for t, key in by_test.items()]}


def check_release_files(root, reviewed, claims):
    folder = root / 'research'
    paths = {f'research/{name}.json' for name in NAMES}
    if any((root / p).exists() or p in reviewed for p in paths):
        if not paths <= reviewed.keys():
            raise ValueError('Include all three research JSON files in reviewed_files')
        check(folder, claims=claims)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--claims', type=Path)
    parser.add_argument('--writing-brief', action='store_true',
                        help='Combine this study with the shared editorial guidance')
    args = parser.parse_args()
    try:
        result = check(args.directory, plan_only=args.plan_only, brief=args.writing_brief,
                       claims=read(args.claims) if args.claims else None)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
