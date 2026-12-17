"""Report advisory English prose diagnostics for a Markdown file.

This is a heuristic scan, not a grammar test. Vowel groups approximate syllables.
Numbers count as one word and one syllable. Check the rendered text separately.
"""
import argparse
import json
from pathlib import Path
import re

WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*|\d+(?:[,.]\d+)*")
VAGUE = re.compile(r"\b(how far (?:was|were) (?:each|the) year|the measure|"
                   r"where it started|this (?:shows|means|explains)|both endpoint years)\b", re.I)
FRAGMENT = re.compile(r"^(?:changes? (?:in|from|since)|(?:each|both) \w+ compared with|"
                      r"an? (?:increase|decline|decrease) of)\b", re.I)


def prose(text):
    """Yield paragraphs with their starting line, including list items and captions."""
    fence, lines, start = '', [], 0
    for i, raw in enumerate(text.splitlines() + [''], 1):
        row = raw.strip()
        if fence:
            if row.startswith(fence):
                fence = ''
            continue
        if row.startswith(('~~~', '```')):
            fence, row = row[:3], ''
        if row.startswith(('#', '|', '![', '<!--')):
            row = ''
        item = re.match(r'^(?:[-+*]|\d+[.)])\s+', row)
        if lines and (item or not row):
            yield start, ' '.join(lines)
            lines = []
        if item:
            row = row[item.end():]
        # Drop trailing source lists, but retain link labels used within prose.
        row = re.sub(r'(?:\[([^\]]+)\]\([^)]+\)\s*·?\s*)+$', '', row)
        row = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', row)
        row = re.sub(r'`[^`]*`|https?://\S+|[*_]', '', row).strip()
        row = re.sub(r'^(?:Figure|Table) \d+\.\s*', '', row)
        if row:
            if not lines:
                start = i
            lines.append(row)


def syllables(token):
    word = token.lower()
    if word.endswith('e') and not word.endswith('le'):
        word = word[:-1]
    return max(1, len(re.findall('[aeiouy]+', word)))


def analyze(text):
    flags, seen = [], set()
    words = sentences = sounds = 0
    for line, paragraph in prose(text):
        for sentence in re.split(r'(?<=[.!?])\s+', paragraph):
            tokens = WORD.findall(sentence)
            if not tokens:
                continue
            sentences += 1
            words += len(tokens)
            sounds += sum(map(syllables, tokens))
            issues = []
            if not sentence.rstrip('”’")').endswith(('.', '?', '!')) or FRAGMENT.search(sentence):
                issues.append('possible fragment')
            if len(tokens) > 30:
                issues.append('over 30 words')
            if VAGUE.search(sentence):
                issues.append('check comparison or referent')
            # A quotation or genuine team byline may justify the plural.
            if re.search(r'\b(?!(?:US)\b)(?i:we|us|our|ours|ourselves)\b', sentence):
                issues.append('check author voice and use I for single-author work')
            for match in re.finditer(r'\b[A-Z]{2,}\b', sentence):
                acronym = match.group()
                if acronym in seen:
                    continue
                seen.add(acronym)
                prefix = sentence[:match.start()]
                initials = ''.join(w[0].upper() for w in WORD.findall(prefix))
                if not (prefix.endswith('(') and initials.endswith(acronym)):
                    issues.append(f'check first use of {acronym}')
            flags.extend(dict(line=line, issue=issue, text=sentence) for issue in issues)

    ease = grade = None
    if words:
        length, density = words / sentences, sounds / words
        ease = round(206.835 - 1.015 * length - 84.6 * density, 1)
        grade = round(0.39 * length + 11.8 * density - 15.59, 1)
    return dict(words=words, sentences=sentences, flesch_ease=ease, grade_level=grade, flags=flags)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.report.read_text(encoding='utf8')), indent=2, ensure_ascii=False))
