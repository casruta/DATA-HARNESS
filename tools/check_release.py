"""Run the harness tests or verify a project's comparisons and reviewed files."""
import argparse
import hashlib
import json
from pathlib import Path
import unittest

from check_claims import changes, claim, verify
from check_editorial import check_editorial
from check_structure import validate
from check_research import check_release_files


def fingerprints(root, paths):
    return {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in paths}


def check(root, expected, *, previous=None):
    saved = json.loads((root / 'claims.json').read_text(encoding='utf8'))
    if previous is not None:
        print(json.dumps(list(changes(previous, expected)), indent=2))
    verify(saved, expected, (root / 'headlines.txt').read_text(encoding='utf8'))
    decisions = json.loads((root / 'review.json').read_text(encoding='utf8'))
    for item in expected:
        for flag in item['flags']:
            if not decisions['decisions'].get(item['id'], {}).get(flag, '').strip():
                raise ValueError(f"Unresolved {item['id']}: {flag}")
    files = decisions['reviewed_files']
    check_release_files(root, files, expected)
    if not files or fingerprints(root, files) != files:
        raise ValueError("Reviewed files changed. Inspect the diff before renewing review.")
    if (root / 'README.md').is_file():
        validate((root / 'README.md').read_text(encoding='utf8'))
    check_editorial(root, decisions)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path)
    parser.add_argument('--previous', type=Path)
    args = parser.parse_args()
    if args.directory:
        pairs = json.loads((args.directory / 'observations.json').read_text(encoding='utf8'))
        expected = [claim(**pair) for pair in pairs]
        prior = json.loads(args.previous.read_text(encoding='utf8')) if args.previous else None
        check(args.directory, expected, previous=prior)
    else:
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
        if not suite.countTestCases() or not unittest.TextTestRunner().run(suite).wasSuccessful():
            raise SystemExit(1)
