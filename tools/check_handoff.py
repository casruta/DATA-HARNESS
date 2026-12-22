"""Check subagent handoffs and print a short digest for the main agent.

Run from the project root. A matching quote shows the words exist in the source.
It does not show that the claim follows from them.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parents[1] / 'schemas' / 'handoff.schema.json'
SUMMARY_WORDS = 150
STRAIGHT = str.maketrans('‘’“”', '\'\'""')
# Formats whose text cannot be searched as saved. A person or agent opens these.
OPEN_BY_HAND = {'.xlsx', '.xls', '.docx', '.png', '.jpg', '.jpeg'}
ZIP_TEXT = ('.csv', '.tsv', '.txt', '.md', '.json')
ZIP_LIMIT = 300_000_000  # Unpacked bytes. Larger archives are left for a person or agent.


def inside(root, name):
    """Return the file, or None if it is missing or outside the project."""
    path = (root / name).resolve()
    return path if path.is_relative_to(root.resolve()) and path.is_file() else None


def squash(text):
    """Ignore line breaks, extra spaces and curly quotation marks. Everything else must match."""
    return ' '.join(text.translate(STRAIGHT).split())


def searchable(path):
    """Return (text, whether a missing quote is an error). Text is None if it can't be searched."""
    kind = path.suffix.lower()
    try:
        if kind in OPEN_BY_HAND:
            return None, False
        if kind == '.zip':
            with zipfile.ZipFile(path) as archive:
                members = [m for m in archive.infolist() if m.filename.lower().endswith(ZIP_TEXT)]
                if not members or sum(m.file_size for m in members) > ZIP_LIMIT:
                    return None, False
                return squash('\n'.join(archive.read(m).decode('utf-8-sig') for m in members)), True
        if kind == '.pdf':
            if not shutil.which('pdftotext'):
                return None, False
            result = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(path), '-'],
                                    capture_output=True, timeout=120)
            # Columns, tables and scans can scramble PDF text, so a missing quote is not proof of an error.
            return (squash(result.stdout.decode('utf-8', 'replace')) if not result.returncode else None), False
        return squash(path.read_text(encoding='utf-8-sig')), True
    except (UnicodeDecodeError, zipfile.BadZipFile, RuntimeError, NotImplementedError, subprocess.TimeoutExpired):
        return None, False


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
        else:
            if path not in texts:
                texts[path] = searchable(path)
            text, conclusive = texts[path]
            if text is not None and squash(finding['quote']) in text:
                continue
            if not conclusive:
                by_hand.append(number)
            else:
                problems.append(f'finding {number}: the quote is not in {finding["source"]}')
    return problems, by_hand


def digest(name, record, by_hand):
    lines = [f'{name} ({record["status"]}): {record["task"]}', f'  {squash(record["summary"])}']
    for number, finding in enumerate(record['findings'], 1):
        note = f'\n     Open the source to check: "{squash(finding["quote"])}"' if number in by_hand else ''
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
