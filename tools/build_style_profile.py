"""Create a private profile from independently written samples in one language."""
import argparse
import json
import os
from pathlib import Path
import sys

from check_ai_writing import passages
from style_profile import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', required=True, choices=['en', 'fr'])
    parser.add_argument('--confirm-independent', action='store_true', required=True,
                        help='I wrote each sample independently in this language.')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('samples', nargs='+', type=Path)
    args = parser.parse_args()
    try:
        profile = build((p.read_text(encoding='utf-8-sig') for p in args.samples), args.language, passages)
        args.output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        # Exclusive creation protects earlier reviews and the input documents.
        with open(args.output, 'x', encoding='utf-8',
                  opener=lambda path, flags: os.open(path, flags, 0o600)) as target:
            target.write(json.dumps(profile, indent=2) + '\n')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Saved {args.language} measurements from {len(args.samples)} samples.", file=sys.stderr)


if __name__ == '__main__':
    main()
