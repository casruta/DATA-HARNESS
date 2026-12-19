"""Prepare blind openings and check the final editorial review of each publication."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from check_coherence import narrative, reading_copy
from research_integrity import read, require, substantive, unique


FILENAME = 'final-review.json'
OPENING = ('question', 'finding', 'number', 'limits', 'difficulty')
FULL = ('finding', 'limits', 'change', 'lost_thread', 'examples', 'cuts', 'transitions', 'ending')
PLAN = ('start', 'finish', 'discoveries', 'cuts')
PARAGRAPH = ('inherit', 'add', 'why_now', 'next', 'edit')
BREAK = ('question', 'answer')
EDITOR = ('name', 'weakness', 'original', 'sentence_edit', 'alternative', 'choice', 'reason')
CRITIC = ('name', 'misreading', 'response')


def fingerprint(text):
    return sha256(text.encode('utf8')).hexdigest()


def introduction(text):
    """Keep the exact Markdown from the Introduction heading to the next H2."""
    sections = [(n, title) for n, level, title in narrative(text)[0] if level == 2]
    require(sections and sections[0][1].strip().casefold() == 'introduction',
            'Expected an Introduction section to protect')
    lines = text.splitlines(keepends=True)
    end = sections[1][0] - 1 if len(sections) > 1 else len(lines)
    return ''.join(lines[sections[0][0] - 1:end])


def opening(text):
    """Extract a reader copy without project notes, the reverse outline or later answers."""
    heads = narrative(text)[0]
    blocks = reading_copy(text)[0]
    titles = [title for _, level, title in heads if level == 1]
    sections = [(n, title.strip().casefold()) for n, level, title in heads if level == 2]
    require(len(titles) == 1 and sections and sections[0][1] == 'introduction',
            'Use one title and an Introduction for the opening exercise')
    count = 2 if len(sections) > 1 and sections[1][1] in ('key findings', 'faits saillants') else 1
    result = ['# ' + titles[0]]
    for i, (start, _) in enumerate(sections[:count]):
        end = sections[i + 1][0] if len(sections) > i + 1 else len(text.splitlines()) + 1
        paragraphs = [p for n, p in blocks if start < n < end]
        require(paragraphs, 'Check the opening against the rendered article')
        result.extend(('- ' if i else '') + p for p in paragraphs)
    return '\n\n'.join(result) + '\n'


def template(text, protect=False):
    """Prepare a candidate, leaving every judgment and sign-off blank."""
    blocks, breaks = reading_copy(text)
    return dict(plan=dict.fromkeys(PLAN, ''),
                paragraphs=[dict(line=n, **dict.fromkeys(PARAGRAPH, '')) for n, _ in blocks],
                boundaries=[dict(line=n, kind=k, **dict.fromkeys(BREAK, '')) for n, k in breaks],
                writer='', protected_intro_sha256=fingerprint(introduction(text)) if protect else None,
                editor=dict(sha256=fingerprint(text), **dict.fromkeys(EDITOR, '')), critic=dict.fromkeys(CRITIC, ''),
                readings=[dict(sha256=fingerprint(text), reader='', opening=dict.fromkeys(OPENING, ''),
                               full=dict.fromkeys(FULL, ''), verifier='', expected='', evidence='',
                               interpretation='', decision='', issues=[])])


def answers(record, fields, label):
    require(isinstance(record, dict), f'Missing {label}')
    for key in fields:
        value = record.get(key)
        require(isinstance(value, str) and value.strip(), f'Complete {label}.{key}')
        substantive(value)


def normalized(text):
    return ' '.join(text.casefold().split())


def verify_continuity(text, record, plan):
    answers(record.get('plan'), PLAN, 'plan')
    if plan is not None:
        require(record['plan'] == plan, 'Reconcile final review with the narrative plan')
    require(record['editor'].get('sha256') == fingerprint(text),
            'Draft changed since the structural edit')
    blocks, breaks = reading_copy(text)
    for key, fields, anchors in [('paragraphs', PARAGRAPH, [(n, None) for n, _ in blocks]),
                                  ('boundaries', BREAK, breaks)]:
        rows = record.get(key)
        require(isinstance(rows, list) and len(rows) == len(anchors),
                f'Review all current {key} in order')
        for row, (n, kind) in zip(rows, anchors):
            label = f'{key} at line {n}'
            answers(row, fields, label)
            require(type(row.get('line')) is int and row['line'] == n and row.get('kind') == kind,
                    f'Expected {label}')


def verify_edition(text, record, *, writer=None, participants=(), plan=None):
    """Reviewers judge meaning. This checks the evidence they recorded and its version."""
    answers(record, ('writer',), 'review')
    require(text.strip(), 'Empty manuscript')
    if writer is not None:
        require(normalized(record['writer']) == normalized(writer), 'Check the manuscript writer')
    require('protected_intro_sha256' in record, 'Declare whether the introduction is protected')
    editable = text
    if record['protected_intro_sha256'] is not None:
        locked = introduction(text)
        require(fingerprint(locked) == record['protected_intro_sha256'], 'Protected introduction changed')
        editable = text.replace(locked, '', 1)

    editor, critic = record.get('editor'), record.get('critic')
    answers(editor, EDITOR, 'editor')
    answers(critic, CRITIC, 'critic')
    team = {normalized(n) for n in (record['writer'], editor['name'], critic['name'])}
    require(len(team) == 3, 'Use a separate writer, independent editor and critic')
    options = ('original', 'sentence_edit', 'alternative')
    require(editor['choice'] in options, 'Choose original, sentence_edit or alternative')
    require(len({normalized(editor[k]) for k in options}) == len(options),
            'Compare a sentence edit with a distinct change in order or selection')
    verify_continuity(text, record, plan)

    readings = record.get('readings')
    require(isinstance(readings, list) and readings, 'Obtain an independent reading')
    seen, readers, verifiers = set(), set(), set()
    for index, item in enumerate(readings, 1):
        label = f'reading {index}'
        answers(item, ('sha256', 'reader', 'verifier', 'expected', 'evidence',
                       'interpretation', 'decision'), label)
        answers(item.get('opening'), OPENING, label + '.opening')
        answers(item.get('full'), FULL, label + '.full')
        version = item['sha256']
        require(re.fullmatch('[0-9a-f]{64}', version) and version not in seen,
                'A correction needs a different draft and a fresh reading')
        seen.add(version)
        reader, verifier = normalized(item['reader']), normalized(item['verifier'])
        require(reader not in readers, 'Use a fresh reader after a correction')
        readers.add(reader)
        verifiers.add(verifier)
        issues = item.get('issues')
        require(isinstance(issues, list), 'List any material misunderstandings in issues')
        if index == len(readings):
            require(version == fingerprint(text), 'Draft changed since the last independent reading')
            require(item['interpretation'] == 'accurate' and item['decision'] == 'pass' and not issues,
                    'Resolve material issues and obtain a new reading of the corrected draft')
        else:
            require(item['interpretation'] == 'misleading' and item['decision'] == 'revise' and issues,
                    'Retain the reason for each correction')
            for issue in issues:
                answers(issue, ('passage', 'problem', 'correction'), label + '.issue')
                require(issue.get('status') == 'corrected', 'Unresolved material issue')
    require(not team & verifiers, 'Use an independent verifier')
    require(not readers & (team | verifiers | {normalized(p) for p in participants}),
            'Use a fresh reader independent of the writing and verification team')
    require(editor[editor['choice']] in editable, 'Locate the chosen wording in the editable draft')


def verify_final(drafts, records, *, participants=()):
    require(drafts and isinstance(records, dict) and drafts.keys() == records.keys(),
            'Supply a final review for every edition and remove obsolete editions')
    for language, text in drafts.items():
        try:
            verify_edition(text, records[language], participants=participants)
        except ValueError as exc:
            raise ValueError(f'{language}: {exc}') from exc


def check_files(root, files, editions=None, *, drafts=None):
    """File-based releases pin the record as well as the publication texts."""
    primary = next((name for name in ('README.md', 'article.md')
                    if name in files or (root / name).exists()), None)
    if primary is None and editions is None and drafts is None:
        return  # Data-only releases have no article to read.
    defaults = {}
    if primary:
        defaults['en'] = primary
        french = primary[:-3] + '.fr.md'
        if french in files or (root / french).exists():
            defaults['fr'] = french
    if editions is None:
        editions = defaults
    require(FILENAME in files, f'Include {FILENAME} in reviewed_files')
    require(isinstance(editions, dict) and set(editions) <= {'en', 'fr'} and
            all(isinstance(name, str) and name.endswith('.md') for name in editions.values()),
            'Map each published language to a Markdown file in editions')
    names = set(editions.values())
    require(len(names) == len(editions) and set(defaults.values()) <= names <= files.keys(),
            'Include every published edition in reviewed_files')
    sources = {lang: (root / name).read_text(encoding='utf8') for lang, name in editions.items()}
    if drafts is None:
        drafts = sources
    else:
        require(all(drafts.get(lang) == text for lang, text in sources.items()),
                'The rendered editions differ from the reviewed manuscripts')
    verify_final(drafts, read(root / FILENAME))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('drafts', nargs='+', metavar='LANG=FILE')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--opening', action='store_true', help='Print only the blind opening of one edition')
    mode.add_argument('--template', action='store_true', help='Print a blank review for these drafts')
    mode.add_argument('--review', type=Path, help='Check an existing final review')
    parser.add_argument('--protect-introduction', action='store_true', help='Pin the introduction in a new template')
    args = parser.parse_args()
    try:
        paths = unique(arg.split('=', 1) for arg in args.drafts)
        require(set(paths) <= {'en', 'fr'}, 'Supply en=FILE and/or fr=FILE')
        drafts = {lang: Path(name).read_text(encoding='utf8') for lang, name in paths.items()}
        require(args.template or not args.protect_introduction, 'Pin introductions when preparing the template')
        if args.opening:
            require(len(drafts) == 1, 'Give the reader only one opening')
            print(opening(next(iter(drafts.values()))), end='')
        elif args.template:
            print(json.dumps({k: template(v, args.protect_introduction) for k, v in drafts.items()},
                             indent=2, ensure_ascii=False))
        else:
            verify_final(drafts, read(args.review))
            print('Final editorial review matches ' + ', '.join(drafts))
    except (ValueError, OSError) as error:
        parser.exit(1, f'{error}\n')
