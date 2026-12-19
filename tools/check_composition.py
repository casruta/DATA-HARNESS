"""Work on a single manuscript sentence by sentence, or verify its final reviewed text."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from check_final_review import FILENAME, verify_edition
from check_research import check as research_check
from composition import FILES, render, replay
from research_integrity import TEMPLATES, check_file, digest, index, read, require, substantive


def save(path, data):
    with NamedTemporaryFile('w', dir=path.parent, encoding='utf8', delete=False) as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write('\n')
    Path(stream.name).replace(path)


def source_context(root, claims, final):
    study = root / 'research'
    brief = research_check(study, claims=claims, brief=True, draft=not final)
    evidence = check_file(study, 'evidence')
    for name, key, array in [('challenge', 'challenges', 'challenges'),
                              ('robustness', 'sensitivity', 'checks')]:
        if not final and (study / (name + '.json')).exists():
            record = check_file(study, name)
            require(record['study_id'] == brief['study']['study_id'], 'Different study in writing brief')
            brief[key] = record[array]
    identity = study / 'review.json'
    participants = read(identity) if identity.exists() else {}
    return dict(study=brief['study'], findings=index(brief['findings']), sources=index(evidence['records']),
                brief=brief, participants=[participants.get(k, '') for k in ('researcher', 'verifier', 'critic')],
                basis=digest([check_file(study, 'design'), evidence, check_file(study, 'findings'),
                              claims or [], brief['guidance'], brief['workflow'],
                              brief.get('challenges'), brief.get('sensitivity')]))


def manuscript_path(root, plan):
    name = plan['manuscript']
    require(Path(name).name == name and name.endswith('.md') and not (root / name).is_symlink(),
            'Choose a Markdown filename in the project root')
    return root / name


def rewind(folder, register, editorial, key, reason):
    require(isinstance(reason, str) and reason.strip(), 'Explain the revision with --reason')
    substantive(reason)
    ids = [row['id'] for row in register['accepted']]
    require(key in ids, 'Unknown sentence to reopen')
    pos = ids.index(key)
    pid = register['accepted'][pos]['paragraph_id']
    reviews = editorial['reviews']
    stop = next((i for i, r in enumerate(reviews) if r['scope'] == 'paragraph' and r['id'] == pid),
                len(reviews))
    removed = dict(sentences=register['accepted'][pos:], pending=register['pending'], reviews=reviews[stop:])
    archive = dict(reason=reason, from_id=key, **removed, revision=len(register['revisions'])+1)
    checksum = digest(archive)
    register['revisions'].append(dict(reason=reason, from_id=key, archive_sha256=checksum))
    register['pending'] = None
    del register['accepted'][pos:]
    del reviews[stop:]
    return folder / 'history' / (checksum + '.json'), archive


def check_history(folder, register):
    for number, revision in enumerate(register['revisions'], 1):
        checksum = revision['archive_sha256']
        archive = read(folder / 'history' / (checksum + '.json'))
        require(digest(archive) == checksum and archive['revision'] == number
                and archive['from_id'] == revision['from_id'] and archive['reason'] == revision['reason'],
                'Composition revision history changed')


def forms(status):
    """Draft the next input shape, leaving all editorial decisions to the reviewer."""
    result = {}
    if 'pending' in status:
        result['accept'] = dict(sha256=status['pending_sha256'], continuity='',
            accuracy=None, clarity=None, meaning=None, word_choice=None, tone=None,
            rhythm=None, familiarity=None, redundancy=None)
    elif 'next_id' in status:
        prev = status['previous_sentence_id']
        result['propose'] = dict(text='', subject='', purpose='', kind='',
            relationship='opening' if not prev else '', inherited_information='', new_information='',
            requires=[prev] if prev else [], finding_ids=[], evidence_ids=[], introductions=[],
            opens=[], resolves=[])
    if 'next_review' in status:
        record = dict(status['next_review'], by='', notes='', decision='')
        if record['scope'] == 'reader':
            record.update(retelling='', limits='', first_difficulty='', resolution='')
        result['review'] = record
    return result


def run(root, action='context', payload=None, *, reason=None, claims=None):
    folder = root / 'composition'
    plan = check_file(folder, 'narrative_plan')
    manuscript = manuscript_path(root, plan)
    if claims is None and (root / 'claims.json').exists():
        claims = read(root / 'claims.json')
    final = action == 'check'
    research = source_context(root, claims, final)
    require(plan['study_id'] == research['study']['study_id'], 'Wrong study for this manuscript')
    paths = [folder / (name + '.json') for name in FILES[1:]]
    if action == 'init':
        require(not any(p.exists() for p in paths), 'Composition already started')
        register, editorial = (check_file(TEMPLATES, n) for n in ('sentence_register', 'editorial_review'))
    else:
        register, editorial = (check_file(folder, n) for n in ('sentence_register', 'editorial_review'))

    check_history(folder, register)
    archive = None
    if action == 'reopen':
        archive = rewind(folder, register, editorial, payload, reason)
    if action == 'discard':
        require(register['pending'] is not None, 'No pending sentence')
        register['pending'] = None
    status = replay(plan, register, editorial, research)
    if action not in ('init', 'reopen', 'discard') and register['accepted']:
        require(check_file(folder, 'reader_state') == status['reader_state'], 'Reader state differs from text')
    if action == 'propose':
        require('next_id' in status and 'pending' not in status, 'Review or discard before proposing')
        require(isinstance(payload, dict), 'Supply one sentence record')
        register['pending'] = payload
    elif action == 'accept':
        require('pending' in status, 'Propose one sentence first')
        require(isinstance(payload, dict) and payload.get('sha256') == status['pending_sha256'],
                'Review the current sentence before accepting')
        register['accepted'].append(dict(id=status['next_id'], paragraph_id=status['paragraph']['id'],
            section_id=status['section_id'], previous_sentence_id=status['previous_sentence_id'],
            sentence=register['pending'], review=payload))
        register['pending'] = None
    elif action == 'review':
        require('next_review' in status, 'No open review at this point')
        editorial['reviews'].append(payload)
    elif action == 'render':
        return render(plan, register['accepted'])
    elif action == 'context':
        return dict(status, plan=plan, forms=forms(status), writing_brief=research['brief'], evidence=research['sources'],
                    manuscript=render(plan, register['accepted']),
                    previous_sentence=register['accepted'][-1] if register['accepted'] else None,
                    research_status='draft only')
    elif final:
        require(status['status'] == 'reviewed composition', 'Finish the composition and independent reading')
        text = manuscript.read_text(encoding='utf8')
        require(text == render(plan, register['accepted']),
                'Published text differs from accepted sentences')
        records = read(root / FILENAME)
        language = plan.get('language', 'en')
        require(isinstance(records, dict) and language in records, f'Missing {language} final review')
        participants = research['participants'] + [r['by'] for r in editorial['reviews']]
        verify_edition(text, records[language], writer=plan['writer'], participants=participants,
                       plan=plan['continuity'])
        return dict(status, manuscript=plan['manuscript'], research_status=research['brief']['status'])
    else:
        require(action in ('discard', 'reopen', 'init'), 'Unknown action')

    # Never persist an invalid proposal or review. Reader knowledge is derived by replay.
    result = replay(plan, register, editorial, research)
    if archive:
        path, record = archive
        path.parent.mkdir(exist_ok=True)
        save(path, record)
        result['archive'] = str(path)
    for path, data in zip(paths, (register, result['reader_state'], editorial)):
        save(path, data)
    return dict(result, forms=forms(result))


def check_release_composition(root, reviewed, claims):
    paths = {'composition/' + n + '.json' for n in FILES}
    research_article = ('research/design.json' in reviewed and
                        any((root / n).exists() for n in ('README.md', 'article.md')))
    if research_article or (root / 'composition').exists() or paths.intersection(reviewed):
        require(paths <= reviewed.keys(), 'Include all composition records in reviewed_files')
        result = run(root, 'check', claims=claims)
        require(result['manuscript'] in reviewed, 'Include the composed manuscript in reviewed_files')
        require(FILENAME in reviewed, f'Include {FILENAME} in reviewed_files')
        for name in ('README.md', 'article.md'):
            if (root / name).exists():
                require(result['manuscript'] == name, 'Compose the manuscript being released')
                break


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path, help='Directory containing research/ and composition/')
    parser.add_argument('action', nargs='?', default='check', choices=('init', 'context', 'propose',
                        'accept', 'discard', 'review', 'reopen', 'render', 'check'))
    parser.add_argument('input', nargs='?', help='JSON file for propose/accept/review or sentence ID to reopen')
    parser.add_argument('--reason', help='Why this sentence needs revision')
    args = parser.parse_args()
    try:
        data = args.input
        if args.action in ('propose', 'accept', 'review'):
            require(data, 'Provide a JSON file')
            data = read(Path(data))
        result = run(args.project, args.action, data, reason=args.reason)
        if args.action == 'render':
            print(result, end='')
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError) as error:
        parser.exit(1, f'{error}\n')
