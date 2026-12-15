"""Print a Markdown report's first sentences for an independent reading."""
import argparse
from pathlib import Path
import re

from check_readability import prose


def first_sentence(paragraph):
    """Conservative English sentence boundaries. Reviewers check the rendered text."""
    for match in re.finditer(r"""[.!?]+[”’"')\]]*(?=\s|$)""", paragraph):
        sentence = paragraph[:match.end()]
        if match.end() < len(paragraph) and re.search(
                r'\b(?:e\.g|i\.e|Dr|Mr|Mrs|Ms|Prof|Fig|No|vs|(?<!°)[A-Z])\.$', sentence):
            continue
        return sentence
    return paragraph


def openings(report):
    """Keep source line numbers, skipping Markdown structure and source lists."""
    # Inspect the displayed prose, preserving protected words and source positions.
    front = re.match(r'\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*$', report, flags=re.S | re.M)
    if front:
        report = '\n' * front[0].count('\n') + report[front.end():]
    report = re.sub(r'`+[^`\n]*`+|\\?#!#',
                    lambda m: m[0] if m[0].startswith('`') else '', report)
    report = re.sub(r'<!--.*?-->', lambda m: '\n' * m[0].count('\n'), report, flags=re.S)
    report = re.sub(r'(?im)^[ \t]*<details(?: open)?>[ \t]*$|^[ \t]*</details>[ \t]*$|'
                    r'^[ \t]*<summary>.*?</summary>[ \t]*$|^[ \t]*\[[^]\n]+\]:[ \t]+.*$', '', report)
    report = re.sub(r'(?m)^([ \t]*>[ \t]*)+', '', report)
    report = re.sub(r'\[([^]\n]+)\]\[[^]\n]*\]', r'[\1](reference)', report)
    report = re.sub(r'(?<!`)`([^`\n]+)`(?!`)', r'\1', report)
    return [(line, first_sentence(text)) for line, text in prose(report)
            if re.search(r'\w', text)]


def outline(report):
    return ''.join(f'{line}. {sentence}\n' for line, sentence in openings(report))


def verify_openings(root, report, files, editorial, notes):
    review = editorial.get('point_first', {})
    path = review.get('outline')
    if not path or path not in files or path in ('README.md', editorial.get('record')):
        raise ValueError("Include the first-sentence outline in reviewed_files")
    expected = outline(report)
    if not expected or (root / path).read_text(encoding='utf8') != expected:
        raise ValueError("Review the complete current first-sentence outline")
    reading = review.get('reading', '').strip()
    if review.get('decision') != 'pass' or not reading or reading not in notes:
        raise ValueError("Record the reader's first-sentence interpretation and resolve objections")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    print(outline(args.report.read_text(encoding='utf8')), end='')
