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


def protected_parts(text):
    """Return style-checkable lines and protected passages in source order."""
    lines = text.splitlines(keepends=True)
    start = 0
    whole = False
    if lines and lines[0].strip().lstrip('\ufeff') == '---':
        for i, line in enumerate(lines[1:], 1):
            if line.strip() in ('---', '...'):
                start = i + 1
                break
        field = r"""^authorship\s*:\s*(['"]?)human-written\1\s*(?:#.*)?$"""
        whole = any(re.fullmatch(field, line.rstrip()) for line in lines[1:start-1 if start else None])
        if whole and not start:
            raise ValueError('Unclosed human-written front matter')
    first = next((s.strip().lstrip('\ufeff') for s in lines[start:] if s.strip()), '')
    if whole or first == '<!-- my-words-file -->':
        return '', [text]
    visible = ['\n'] * start
    blocks = []
    opened = fence = None
    content = []
    # Match closing tags first so their leading backslash is never lost.
    tokens = re.compile(r'(\x60+).*?\1(?!\x60)|\\?#!#')
    for i, line in enumerate(lines[start:], start):
        row = line.strip().lstrip('\ufeff')
        markers = []
        if fence:
            if re.fullmatch(fence, row):
                fence = None
        elif match := re.match(r'(\x60{3,}|~{3,})', row):
            delimiter = match[1]
            fence = delimiter[0] + '{' + str(len(delimiter)) + ',}'
        elif row in ('<!-- my-words -->', '<!-- /my-words -->'):
            markers = [(0, len(line), 'comment', '/' in row)]
        elif re.match(r'<!--\s*/?my-words\b', row):
            raise ValueError(f'Check my-words marker on line {i+1}')
        else:
            markers = [(m.start(), m.end(), 'short', m[0].startswith('\\'))
                       for m in tokens.finditer(line) if not m[1]]

        cursor = 0
        for left, right, kind, closing in markers:
            if closing:
                if not opened or opened[0] != kind:
                    raise ValueError(f'Unexpected closing my-words marker on line {i+1}')
                content.append(line[cursor:right])
                blocks.append(''.join(content))
                content.clear()
                opened = None
            else:
                if opened:
                    raise ValueError(f'Nested my-words marker on line {i+1}')
                visible.append(line[cursor:left] + ' ')
                content.append(line[left:right])
                opened = (kind, i+1)
            cursor = right
        if opened:
            content.append(line[cursor:])
        else:
            visible.append(line[cursor:].rstrip('\r\n'))
        visible.append('\n')
    if opened:
        raise ValueError(f'Unclosed my-words marker on line {opened[1]}')
    return ''.join(visible), blocks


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
    text, blocks = protected_parts(text)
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
    return dict(protected_blocks=len(blocks), words=words, sentences=sentences, flesch_ease=ease, grade_level=grade, flags=flags)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--before', type=Path, help='Compare protected text against the original')
    args = parser.parse_args()
    text = args.report.read_text(encoding='utf8')
    result = analyze(text)
    if args.before:
        original = args.before.read_text(encoding='utf8')
        result['protected_changes'] = protected_parts(original)[1] != protected_parts(text)[1]
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if result.get('protected_changes'):
        parser.exit(1, 'Review protected changes against the author’s instructions.\n')
