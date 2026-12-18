"""Offline validation of research inputs, challenges and independent review."""
from hashlib import sha256
import json
from pathlib import Path
import re

from metrics import change, number

HARNESS = Path(__file__).resolve().parents[1]
SCHEMAS = HARNESS / 'schemas'
TEMPLATES = HARNESS / 'templates' / 'research'
EXTRA = ('discovery', 'challenge', 'robustness', 'provenance', 'review')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'Duplicate key or ID {key}')
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f'Invalid JSON number {value}')


def read(path):
    return json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique,
                      parse_constant=invalid_constant)


def index(rows, key='id'):
    return unique((row[key], row) for row in rows)


def validate(data, name):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise ValueError('Install tools/research-requirements.txt for research JSON') from exc
    schema = read(SCHEMAS / f'{name}.schema.json')
    errors = Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data)
    first = next(errors, None)
    if first:
        raise ValueError(f'{name}.json {first.json_path} {first.message}')
    return data


def check_file(root, name):
    return validate(read(root / f'{name}.json'), name)


def digest(data):
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False,
                         separators=(',', ':'), allow_nan=False)
    return sha256(payload.encode()).hexdigest()


def substantive(*values):
    """Catch explicit skipped work. Reviewers judge the substance of the answers."""
    for value in values:
        if isinstance(value, dict):
            substantive(*value.values())
        elif isinstance(value, list):
            substantive(*value)
        elif isinstance(value, str) and re.fullmatch(
                r'(?i)(?:not (?:done|run|checked|performed|completed|reviewed|verified|tested)|'
                r'pending|skipped|todo|tbd|unresolved|n/?a|unknown|[.-]+)[.!]?', value.strip()):
            raise ValueError(f'Incomplete research entry: {value}')


def intensive_review(plan):
    return plan['purpose'] in ('causal inference', 'forecasting')


def documents(root, plan, evidence, provenance, discovery):
    """Check stored files without downloading anything or executing project code."""
    used = {}

    def verify(ref):
        key = ref['path']
        path = (root / key).resolve()
        require(not Path(key).is_absolute() and path.is_relative_to(root.resolve())
                and path.is_file() and path.stat().st_size, f'Invalid research file {key}')
        if key not in used:
            with path.open('rb') as stream:
                checksum = sha256()
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    checksum.update(block)
                used[key] = checksum.hexdigest()
        require(used[key] == ref['sha256'], f'Changed research file {key}')
        return path

    baseline = verify(provenance['original_plan'])
    require(baseline != (root / 'design.json').resolve(), 'Preserve the original plan separately')
    original = validate(read(baseline), 'design')
    require(original['study_id'] == plan['study_id'] and not original['amendments']
            and original['planned_on'] == plan['planned_on'], 'Invalid original plan')
    require(index(original['tests']).keys() <= index(plan['tests']).keys(),
            'Retain original tests and mark abandoned claims withheld')
    require(plan == original or plan['amendments'], 'Design changed without an amendment')
    for amendment in plan['amendments']:
        require('effect' in amendment, 'Record each amendment’s effect')
    substantive(plan['amendments'], provenance['transformations'], provenance['environment'])
    for artifact in provenance['artifacts']:
        verify(artifact['file'])
    for revision in provenance['history']:
        prior = validate(read(verify(revision['previous_findings'])), 'findings')
        require(prior['study_id'] == plan['study_id'], 'Different study in findings history')
        substantive(revision['reason'], revision['effect'])

    searches = index(discovery['searches'])
    screened = {key for s in searches.values() for key in s['included']}
    sources = index(evidence['records'])
    require(screened == sources.keys(), 'Screening does not match included evidence')
    substantive(discovery['stopping_rule'], discovery['gaps'])
    for search in searches.values():
        substantive(search['resource'], search['query'], search['result'], search['excluded'])
    docs = unique((d['snapshot']['sha256'], d) for d in provenance['documents'])
    require(docs.keys() == {r.get('sha256') for r in sources.values()},
            'Document inventory differs from evidence hashes')
    origins = {}
    by_document = {}
    for row in sources.values():
        by_document.setdefault(row['sha256'], []).append(row)
    for checksum, doc in docs.items():
        verify(doc['snapshot'])
        substantive(doc['extraction'])
        text = ' '.join(verify(doc['transcript']).read_text(encoding='utf-8-sig').split())
        for row in by_document[checksum]:
            key = row['id']
            require(' '.join(row['excerpt'].split()) in text, f'{key} excerpt missing from transcript')
            fields = ('kind', 'origin_id', 'interests', 'method_quality', 'edition', 'revision_status')
            require(all(k in row for k in fields), f'{key} missing source appraisal')
            substantive(row['method_quality'], row['interests'], row['edition'])
            require(origins.setdefault(checksum, row['origin_id']) == row['origin_id'],
                    f'{key} one document cannot count as independent origins')
    return searches, sources, len(docs), len(set(origins.values()))


def prepare_packet(root, plan, evidence, discovery, provenance):
    """Give the verifier source inputs without analyst findings or decisions."""
    _, sources, _, _ = documents(root, plan, evidence, provenance, discovery)
    return {'study_id': plan['study_id'], 'question': plan['question'], 'scope': plan['scope'],
            'purpose': plan['purpose'], 'method': plan['method'],
            'sources': [{k: v for k, v in row.items() if k in
                         ('id', 'title', 'publisher', 'url', 'edition', 'retrieved', 'locator', 'sha256')}
                        for row in sources.values()],
            'documents': [d['snapshot'] for d in provenance['documents']]}


def check_links(finding, critique, sources, searches):
    key = finding['id']
    substantive(critique['alternative'], critique['assessment'], critique['change_if'],
                critique['scope_limit'])
    require(set(critique['contrary_searches']) <= searches.keys(), f'{key} unknown search')
    examined = {s for q in critique['contrary_searches'] for s in searches[q]['included']}
    require(set(finding['contrary']) <= examined, f'{key} contrary evidence missing from search')
    links = index(critique['links'], 'source_id')
    for role in ('supporting', 'contrary'):
        require({k for k, v in links.items() if v['role'] == role} == set(finding[role]),
                f'{key} evidence differs from the challenged links')
    for link in links.values():
        substantive(link['reason'])
    require('rating' in finding and 'basis' in finding, f'{key} missing confidence assessment')
    substantive(finding['basis'], finding['confidence'], finding['assessment'], finding['uncertainty'])
    if finding['verdict'] == 'withheld':
        return
    require(finding['rating'] != 'insufficient', f'{key} insufficient evidence must be withheld')
    if finding['inference'] in ('causal effect', 'contribution'):
        mechanism = finding.get('mechanism')
        require(mechanism and set(mechanism['evidence_ids']) <= set(finding['supporting']),
                f'{key} missing evidence for the mechanism')
        substantive(mechanism, finding.get('counterfactual'))
    if all(sources[k]['revision_status'] in ('unknown', 'superseded') for k in finding['supporting']):
        require(finding['verdict'] == 'qualified', f'{key} qualify uncertain or superseded evidence')


def check_sensitivity(finding, checks, intensive):
    key = finding['id']
    rows = [r for r in checks if r['finding_id'] == key]
    variations = {r['variation'].strip().casefold() for r in rows}
    minimum = 2 if intensive and finding['verdict'] != 'withheld' else 1
    require(len(variations) == len(rows) >= minimum, f'{key} needs {minimum} distinct sensitivity checks')
    for row in rows:
        substantive(row['variation'], row['primary'], row['alternative'], row['resolution'])
        if 'estimates' in row:
            estimates = row['estimates']
            a, b = number(estimates['primary']), number(estimates['alternative'])
            threshold = number(estimates['material_change'])
            if (a < 0 < b) or (b < 0 < a):
                require(row['impact'] == 'reversal', f'{key} unreported sign reversal')
            elif abs(b - a) >= threshold:
                require(row['impact'] != 'stable', f'{key} unreported material change')
        if row['impact'] in ('reversal', 'inconclusive'):
            require(finding['verdict'] != 'supported', f'{key} qualify or withhold unstable result')


def verify_review(review, plan, findings, claims, signature, latest):
    require(review['inputs_sha256'] == signature, 'Research inputs changed. Repeat the affected review.')
    require(review['verified_on'] >= latest, 'Verification predates research inputs')
    substantive(review['researcher'], review['verifier'], review['critic'])
    researcher, verifier, critic = (' '.join(review[k].casefold().split())
                                    for k in ('researcher', 'verifier', 'critic'))
    require(researcher not in (verifier, critic), 'Independent verifier and critic required')
    if intensive_review(plan):
        require(verifier != critic, 'Use distinct verifier and critic for this design')
    results = index(review['results'], 'finding_id')
    require(results.keys() == findings.keys(), 'Independent review coverage mismatch')
    for key, row in results.items():
        finding = findings[key]
        substantive(row['method'], row['independent_result'], row['resolution'])
        require((row['decision'] == 'withheld') == (finding['verdict'] == 'withheld'),
                f'{key} unresolved review decision')
        comparisons = index(row['comparisons'], 'claim_id')
        require(set(finding.get('claim_ids', [])) == comparisons.keys(), f'{key} replication coverage')
        for ident, replica in comparisons.items():
            expected = change(replica['start'], replica['end'])
            require(all(claims[ident].get(k) == v for k, v in expected.items()),
                    f'{key} replication disagrees with {ident}')


def load_extra(root, plan, name):
    record = check_file(root, name)
    require(record['study_id'] == plan['study_id'], f'Different study in {name}.json')
    return record


def verify_integrity(root, plan, evidence, report, claims, *, preflight=False, previous=None):
    substantive(plan['robustness'], plan['independent_check'])
    records = {name: load_extra(root, plan, name) for name in EXTRA if name != 'review'}
    provenance = records['provenance']
    searches, sources, count, origins = documents(root, plan, evidence, provenance, records['discovery'])
    if previous is not None:
        old = check_file(previous, 'design')
        old_manifest = check_file(previous, 'provenance')
        require(old_manifest['original_plan']['sha256'] == provenance['original_plan']['sha256']
                and old_manifest['history'] == provenance['history'][:len(old_manifest['history'])],
                'Original plan or research history was replaced')
        n = len(old['amendments'])
        require(old['study_id'] == plan['study_id'] and old['amendments'] == plan['amendments'][:n]
                and index(old['tests']).keys() <= index(plan['tests']).keys()
                and (old == plan or len(plan['amendments']) > n), 'Unrecorded change to previous design')
        prior = previous / 'findings.json'
        if read(prior) != report:
            require(provenance['history'] and provenance['history'][-1]['previous_findings']['sha256']
                    == sha256(prior.read_bytes()).hexdigest(), 'Retain the previous findings and explain changes')
    findings = index(report['findings'])
    # A withheld proposition must not reappear verbatim under another label.
    withheld = {' '.join(f['statement'].casefold().split()) for f in findings.values()
                if f['verdict'] == 'withheld'}
    for f in findings.values():
        if f['verdict'] != 'withheld':
            require(' '.join(f['statement'].casefold().split()) not in withheld,
                    'A withheld statement was reused as a finding')
    critiques = index(records['challenge']['challenges'], 'finding_id')
    checks = records['robustness']['checks']
    require(critiques.keys() == findings.keys(), 'Challenge coverage mismatch')
    require({r['finding_id'] for r in checks} == findings.keys(), 'Robustness coverage mismatch')
    for key, finding in findings.items():
        check_links(finding, critiques[key], sources, searches)
        check_sensitivity(finding, checks, intensive_review(plan))
    used = {i for f in findings.values() if f['verdict'] != 'withheld'
            for i in f.get('claim_ids', [])}
    require(used == claims.keys(), 'Unreviewed numerical claims: ' + ', '.join(sorted(claims.keys() - used)))
    for claim_id, claim in claims.items():
        require({'start', 'end', 'difference', 'percent'} <= claim.keys(),
                f'{claim_id} missing numerical comparison')
        expected = change(claim['start'], claim['end'])
        require(all(claim[k] == v for k, v in expected.items()), f'{claim_id} inconsistent endpoints')
    signature = digest(dict(design=plan, evidence=evidence, findings=report, claims=claims, **records))
    if not preflight:
        review = load_extra(root, plan, 'review')
        latest = max([plan['planned_on']] + [a['date'] for a in plan['amendments']]
                     + [r['retrieved'] for r in sources.values()] + [s['date'] for s in searches.values()])
        verify_review(review, plan, findings, claims, signature, latest)
    return {'inputs_sha256': signature, 'documents': count, 'origins': origins,
            'supporting_origins': {k: len({sources[i]['origin_id'] for i in f['supporting']})
                                   for k, f in findings.items()},
            'status': 'awaiting review' if preflight else 'verified records'}
