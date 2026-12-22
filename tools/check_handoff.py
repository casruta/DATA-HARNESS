"""Check subagent handoffs and print a short digest for the main agent.

Run from the project root. A matching quote shows the words exist in the source.
It does not show that the claim follows from them.
"""
import argparse
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parents[1] / 'schemas' / 'handoff.schema.json'
SUMMARY_WORDS = 150
# Formats whose text cannot be searched as saved. A person or agent opens these.
OPEN_BY_HAND = {'.pdf', '.xlsx', '.xls', '.zip', '.docx', '.png', '.jpg', '.jpeg'}


def inside(root, name):
    """Return the file, or None if it is missing or outside the project."""
    path = (root / name).resolve()
    return path if path.is_relative_to(root.resolve()) and path.is_file() else None


def squash(text):
    return ' '.join(text.split())


def check(record, root, texts=None):
    """Return (problems, findings whose quotes need checking by hand)."""
    texts = {} if texts is None else texts
    errors = sorted(Draft202012Validator(json.loads(SCHEMA.read_text(encoding='utf-8')))
                    .iter_errors(record), key=lambda e: list(map(str, e.path)))
    if errors:
        return ['{}: {}'.format('/'.join(map(str, e.path)) or 'handoff', e.message[:200])
                for e in errors], []
    problems, by_hand = [], []
    if (words := len(record['summary'].split())) > SUMMARY_WORDS:
        problems.append(f'summary: {words} words. Keep it to {SUMMARY_WORDS} and move detail to a file')
    if record['status'] == 'complete' and not record['findings'] and not record['files']:
        problems.append('status: complete, but there are no findings or files')
    if record['status'] != 'complete' and not record['open_questions']:
        problems.append(f'open_questions: say what is missing when the status is {record["status"]}')
    for name in record['files']:
        if not inside(root, name):
            problems.append(f'files: {name} is missing or outside the project')
    for number, finding in enumerate(record['findings'], 1):
        path = inside(root, finding['source'])
        if not path:
            problems.append(f'finding {number}: {finding["source"]} is missing or outside the project')
        elif path.suffix.lower() in OPEN_BY_HAND:
            by_hand.append(number)
        else:
            if path not in texts:
                try:
                    texts[path] = squash(path.read_text(encoding='utf-8-sig'))
                except UnicodeDecodeError:
                    texts[path] = None
            if texts[path] is None:
                by_hand.append(number)
            elif squash(finding['quote']) not in texts[path]:
                problems.append(f'finding {number}: the quote is not in {finding["source"]}')
    return problems, by_hand


def digest(name, record, by_hand):
    lines = [f'{name} ({record["status"]}): {record["task"]}', f'  {squash(record["summary"])}']
    for number, finding in enumerate(record['findings'], 1):
        note = ' [open the source to check this quote]' if number in by_hand else ''
        lines.append(f'  {number}. {finding["claim"]} ({finding["source"]}, {finding["locator"]}){note}')
    lines += [f'  File: {path}' for path in record['files']]
    lines += [f'  Open: {question}' for question in record['open_questions']]
    return '\n'.join(lines)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('handoffs', nargs='+', type=Path)
    parser.add_argument('--root', type=Path, default=Path('.'), help='project root (default: this folder)')
    args = parser.parse_args(arguments)
    failed, texts = False, {}
    for path in args.handoffs:
        try:
            record = json.loads(path.read_text(encoding='utf-8-sig'))
            problems, by_hand = check(record, args.root, texts)
        except (OSError, ValueError) as error:
            problems = [str(error)]
        if problems:
            failed = True
            print(f'{path}: do not use yet')
            for problem in problems:
                print(f'  Fix: {problem}')
        else:
            print(digest(path, record, by_hand))
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
