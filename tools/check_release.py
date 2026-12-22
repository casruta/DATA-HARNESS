"""Run the harness tests or verify a project's comparisons and reviewed files."""
import argparse
import hashlib
import json
from pathlib import Path
import unittest

from check_claims import changes, claim, verify
from check_editorial import check_editorial
from check_numbers import check_numbers
from check_composition import check_release_composition
from check_structure import validate
from check_research import check_release_files, read


CONTENTS = {
    'observations.json': 'the values to compare, as a list of objects with key, a and b',
    'claims.json': 'the saved list of claim() results built from those values',
    'headlines.txt': 'the headline from each claim, one per line',
    'review.json': 'reviewed_files, with a SHA-256 hash for each file, and decisions',
}


def require_files(root, names):
    """Name every absent file at once, with what it should contain."""
    if not root.is_dir():
        raise FileNotFoundError(f'Release directory not found: {root}')
    missing = [name for name in names if not (root / name).is_file()]
    if missing:
        raise FileNotFoundError('\n'.join([f'Missing from {root}:'] + [
            f'  {name}' + (f' ({CONTENTS[name]})' if name in CONTENTS else '') for name in missing]))


def load(path):
    if not path.is_file():
        raise FileNotFoundError(f'File not found: {path}')
    try:
        return read(path)
    except ValueError as error:
        raise ValueError(f'{path} is not valid JSON: {error}') from error


def fingerprints(root, paths):
    return {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in paths}


def check_inventory(root, decisions):
    """Block Markdown in the release folder that nobody reviewed. Subfolders are not scanned."""
    files, excluded = decisions['reviewed_files'], decisions.get('excluded_files', {})
    required = {'headlines.txt', 'README.md', 'article.md'}
    if invalid := sorted(required & excluded.keys()):
        raise ValueError('Review these files instead of excluding them: ' + ', '.join(invalid))
    if blank := sorted(k for k, reason in excluded.items()
                       if not isinstance(reason, str) or not reason.strip()):
        raise ValueError('Explain why these files need no review: ' + ', '.join(blank))
    present = {p.name for p in root.iterdir() if p.is_file() and p.suffix.lower() == '.md'}
    missing = sorted((present | {'headlines.txt'}) - files.keys() - excluded.keys())
    if missing:
        raise ValueError('Add to reviewed_files, or to excluded_files with a reason: ' + ', '.join(missing))


def check(root, expected, *, previous=None, previous_study=None):
    require_files(root, ['claims.json', 'headlines.txt', 'review.json'])
    saved = load(root / 'claims.json')
    if previous is not None:
        print(json.dumps(list(changes(previous, expected)), indent=2))
    verify(saved, expected, (root / 'headlines.txt').read_text(encoding='utf8'))
    decisions = load(root / 'review.json')
    for item in expected:
        for flag in item['flags']:
            if not decisions['decisions'].get(item['id'], {}).get(flag, '').strip():
                raise ValueError(f"Unresolved {item['id']}: {flag}")
    files = decisions['reviewed_files']
    check_inventory(root, decisions)
    require_files(root, files)
    check_numbers(root, decisions, expected)
    check_release_files(root, files, expected, previous=previous_study)
    check_release_composition(root, files, expected)
    if not files or fingerprints(root, files) != files:
        raise ValueError("Reviewed files changed. Inspect the diff before renewing review.")
    if (root / 'README.md').is_file():
        validate((root / 'README.md').read_text(encoding='utf8'))
    check_editorial(root, decisions)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path)
    parser.add_argument('--previous', type=Path)
    parser.add_argument('--previous-study', type=Path)
    args = parser.parse_args()
    if args.directory:
        try:
            require_files(args.directory, CONTENTS)
            expected = [claim(**pair) for pair in load(args.directory / 'observations.json')]
            prior = load(args.previous) if args.previous else None
            check(args.directory, expected, previous=prior, previous_study=args.previous_study)
        except (OSError, ValueError) as error:
            parser.exit(1, f'{error}\n')
    else:
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
        result = unittest.TextTestRunner().run(suite)
        if not result.testsRun or not result.wasSuccessful():
            raise SystemExit(1)
        # A skipped test means a missing dependency, so the suite has not checked the harness.
        if result.skipped:
            raise SystemExit(f'{len(result.skipped)} tests were skipped. '
                             'Install tools/test-requirements.txt and run the suite again.')
