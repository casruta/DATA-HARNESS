"""Check study links and decisions. Do not infer truth from a successful check."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from research_integrity import (EXTRA, SCHEMAS, TEMPLATES, check_file, index, load_extra,
                                prepare_packet, read, unique, verify_integrity)

NAMES = ('design', 'evidence', 'findings')


def writing_brief(plan, report=None):
    """Combine shared instructions with one validated study, without editing either."""
    brief = {
        'guidance': check_file(TEMPLATES, 'writing'),
        'workflow': check_file(TEMPLATES, 'writing_workflow'),
        'study': {k: plan[k] for k in ('study_id', 'question', 'audience', 'purpose',
                                      'scope', 'method', 'robustness', 'independent_check')},
    }
    brief['study'].update({k: plan[k] for k in ('prior_knowledge', 'amendments', 'planned_on')})
    brief['questions'] = [{k: v for k, v in test.items() if k != 'proposition'}
                          for test in plan['tests']]
    # Earlier designs did not record a motivation. Never guess one.
    brief['study']['motivation'] = plan.get('motivation')
    if report is not None:
        brief['findings'] = [f for f in report['findings'] if f['verdict'] != 'withheld']
        brief['withheld_ids'] = [f['id'] for f in report['findings'] if f['verdict'] == 'withheld']
        brief['limitations'] = [
            {k: f[k] for k in ('id', 'test_id', 'assessment', 'uncertainty', 'contrary')}
            for f in report['findings'] if f['verdict'] == 'withheld']
        brief['key_findings'] = report['key_findings']
        brief['conclusion'] = report['conclusion']
    return brief


def check(root, *, plan_only=False, claims=None, brief=False, draft=False, packet=False,
          preflight=False, previous=None):
    if sum((plan_only, draft, packet, preflight)) > 1 or (brief and (packet or preflight)):
        raise ValueError('Choose one research stage')
    if previous and (plan_only or draft or packet):
        raise ValueError('Previous study comparison requires the integrity checks')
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
    if evidence['study_id'] != plan['study_id']:
        raise ValueError('Different study IDs')
    sources = index(evidence['records'])
    for key, record in sources.items():
        url = urlsplit(record['url'])
        if not url.hostname or url.username is not None or any(c.isspace() for c in record['url']):
            raise ValueError(f'{key} invalid public source URL')
    if packet:
        return prepare_packet(root, plan, evidence, load_extra(root, plan, 'discovery'),
                              load_extra(root, plan, 'provenance'))
    report = load_extra(root, plan, 'findings')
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
    if draft:
        result = {'status': 'draft only'}
    else:
        result = verify_integrity(root, plan, evidence, report, claimed,
                                  preflight=preflight, previous=previous)
    if brief:
        result.update(writing_brief(plan, report))
        if not draft:
            result['challenges'] = load_extra(root, plan, 'challenge')['challenges']
            result['sensitivity'] = load_extra(root, plan, 'robustness')['checks']
        return result
    return {**result, 'study_id': plan['study_id'], 'tests': len(tests), 'records': len(sources),
            'withheld': sorted(findings.keys() - allowed),
            'links': [{'test': t, 'finding': key, 'verdict': findings[key]['verdict'],
                       'supporting': findings[key]['supporting'], 'contrary': findings[key]['contrary']}
                      for t, key in by_test.items()]}


def check_release_files(root, reviewed, claims, *, previous=None):
    folder = root / 'research'
    paths = {f'research/{name}.json' for name in (*NAMES, *EXTRA)}
    if previous or any((root / p).exists() or p in reviewed for p in paths):
        if not paths <= reviewed.keys():
            raise ValueError('Include all research JSON files in reviewed_files')
        check(folder, claims=claims, previous=previous)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument('--plan-only', action='store_true')
    stage.add_argument('--draft', action='store_true', help='Check basic links only, never for release')
    stage.add_argument('--replication-packet', action='store_true', help='Show source inputs without answers')
    stage.add_argument('--review-inputs', action='store_true', help='Validate inputs before independent sign-off')
    parser.add_argument('--previous-study', type=Path, help='Prior reviewed research directory')
    parser.add_argument('--claims', type=Path)
    parser.add_argument('--writing-brief', action='store_true',
                        help='Combine this study with the shared editorial guidance')
    args = parser.parse_args()
    try:
        result = check(args.directory, plan_only=args.plan_only, brief=args.writing_brief,
                       draft=args.draft, packet=args.replication_packet, preflight=args.review_inputs,
                       previous=args.previous_study, claims=read(args.claims) if args.claims else None)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
