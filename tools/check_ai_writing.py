"""Review Markdown for assistant remnants and repetitive phrasing. Model inference is optional."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from ai_detectors import MODELS, detect, prepare
from check_readability import prose
from pangram_review import diagnostic
from style_profile import compare
from writing_style import analyze_style

CAUTION = ('Advisory only. Model margins and writing patterns cannot establish authorship '
           'or measure the share of AI writing. Verify the disclosure against the drafting history.')
RULES = {
    'assistant_reply': re.compile(
        r"\b(?:as an AI (?:language model|assistant)|en tant qu['’](?:IA|intelligence artificielle))\b"
        r"|^(?:(?:sure|certainly|of course)[!,.:]?\s+)?here(?: is|['’]s) (?:a|the|your) "
        r"(?:revised|rewritten|updated|polished) (?:version|draft|article|text)\b"
        r"|^(?:bien sûr\s*[!,.]?\s+)?voici (?:une|la) version (?:révisée|corrigée|reformulée)\b", re.I),
    'citation_placeholder': re.compile(r'\ue200cite\ue202|:contentReference\[oaicite:|【\d+†[^】]+】|\[turn\d+(?:search|view)\d+\]'),
    'generic_lead': re.compile(
        r"^(?:it is (?:important|worth) (?:to note|noting) that|in today['’]s rapidly evolving"
        r"|il (?:est important|convient) de (?:noter|souligner) que)\b", re.I),
}
ADVICE = {
    'assistant_reply': 'Check for an assistant response pasted into the draft.',
    'citation_placeholder': 'Verify the claim and replace any broken citation with its source.',
    'generic_lead': 'Could the paragraph open with the actual finding?',
    'repeated_opening': 'Check whether the repeated opening helps the comparison.',
}


def passages(text):
    """Keep paragraph starting lines and exclude common quoted and non-prose content."""
    front = re.match(r'\A---[ \t]*\n.*?^---[ \t]*$', text, re.M | re.S)
    if front:
        text = '\n' * front[0].count('\n') + text[front.end():]
    text = re.sub(r'<!--.*?-->', lambda m: '\n' * m[0].count('\n'), text, flags=re.S)
    rows = text.splitlines()
    for line, paragraph in prose(text, include_labels=True):
        if re.match(r'^##\s+(?:Disclosures|Déclarations)\s*$', paragraph, re.I):
            break
        raw = rows[line - 1].strip()
        if re.match(r'^\[[^\]]+\]:\s', raw):
            continue
        if raw.startswith(('#', '|', '![', '<')) or re.match(r'^[*_]*Figure \d+\.', raw):
            continue
        if re.fullmatch(r'(?:\[[^\]]+\]\([^)]+\)\s*·?\s*)+', raw):
            continue
        paragraph = re.sub(r'“[^”]*”|"[^"]*"|«[^»]*»', ' ', paragraph)
        paragraph = ' '.join(paragraph.split())
        if paragraph:
            yield line, paragraph


def writing_flags(paragraphs):
    starts = defaultdict(list)
    for line, paragraph in paragraphs:
        for name, rule in RULES.items():
            if rule.search(paragraph):
                yield dict(lines=[line], rule=name, review=ADVICE[name])
        words = re.findall(r"\d+|[^\W\d_]+(?:['’][^\W\d_]+)*", paragraph.casefold())
        if len(words) >= 5:
            starts[tuple(words[:5])].append(line)
    for lines in starts.values():
        if len(lines) >= 3:
            yield dict(lines=lines, rule='repeated_opening', review=ADVICE['repeated_opening'])


def show_flags(path, flags):
    for flag in flags:
        lines = ','.join(map(str, flag['lines']))
        print(f"{path}:{lines}: {flag['rule']} — {flag['review']}")


def review(text, language, cache=None, *, profile=None, pangram=None):
    paragraphs = list(passages(text))
    style, prompts = analyze_style(text, paragraphs, language)
    result = dict(language=language, sha256=hashlib.sha256(text.encode()).hexdigest(),
                  paragraphs=len(paragraphs), flags=list(writing_flags(paragraphs)) + prompts,
                  style=style, profile=compare(profile, paragraphs, language, style),
                  pangram=diagnostic(pangram, paragraphs) if pangram is not None else {'status': 'not_requested'},
                  detector={'status': 'not_requested'}, notice=CAUTION)
    if cache is not None:
        result['detector'] = detect(paragraphs, language, cache)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', nargs='?', help='Markdown path, or - for standard input')
    parser.add_argument('--language', choices=MODELS, required=True)
    parser.add_argument('--cache', type=Path, default=Path(os.getenv('XDG_CACHE_HOME', Path.home()/'.cache')) / 'ai-review')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--profile', type=Path, help='Private reference measurements for this language')
    files = parser.add_mutually_exclusive_group()
    files.add_argument('--pangram-result', type=Path, help='Read a completed local JSON response')
    files.add_argument('--export-prose', type=Path, help='Write eligible prose to a new local file for manual review')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true', help='Download and verify model assets only')
    mode.add_argument('--models', action='store_true', help='Score locally using verified cached assets')
    args = parser.parse_args()
    if (args.prepare and args.report) or (not args.prepare and not args.report):
        parser.error('Supply either a report or --prepare on its own.')
    if args.prepare and (args.profile or args.pangram_result or args.export_prose):
        parser.error('Setup cannot read or export review files.')

    def read_object(path):
        if path is None:
            return None
        data = json.loads(path.read_text(encoding='utf8'))
        if not isinstance(data, dict):
            raise ValueError('Expected an object in the review file.')
        return data

    try:
        if args.prepare:
            prepare(args.language, args.cache)
            print(f'Verified {args.language} model files in {args.cache}')
            return
        text = (sys.stdin.buffer.read() if args.report == '-' else Path(args.report).read_bytes()).decode('utf8')
        result = review(text, args.language, args.cache if args.models else None,
                        profile=read_object(args.profile), pangram=read_object(args.pangram_result))
        if args.export_prose:
            content = '\n\n'.join(paragraph for _, paragraph in passages(text))
            if not content:
                raise ValueError('No eligible prose to export.')
            args.export_prose.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with open(args.export_prose, 'x', encoding='utf8',
                      opener=lambda path, flags: os.open(path, flags, 0o600)) as target:
                target.write(content)
    except ImportError as exc:
        parser.error(f'{exc}. Install tools/ai-requirements.txt to use --models.')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    model = result['detector']
    count = len(result['flags'])
    print(f"{args.language}: {result['paragraphs']} prose blocks, {count} {'prompt' if count == 1 else 'prompts'}. "
          f"Detector: {model['status']}")
    style, baseline = result['style'], result['profile']
    print(f"{style['words']} words, {style['sentences']} sentences. Profile: {baseline['status']}")
    show_flags(args.report, result['flags'])
    for name, values in baseline.get('comparisons', {}).items():
        if values['review']:
            print(f"  {name}: {values['draft']} (reference range {values['low']}–{values['high']})")
    for window in result['pangram'].get('windows', []):
        print(f"Pangram {result['pangram']['version']} · {window['lines']} · {window['label']} · {window['confidence']}")
    if model['status'] == 'scanned':
        print(f"{model['model']} — raw AI minus human logit, positive favours the AI class")
        for row in model['windows']:
            start, end = row['lines']
            print(f"  Paragraphs starting on lines {start}–{end}: {row['ai_minus_human']:+.3f}")
    print(CAUTION)


if __name__ == '__main__':
    main()
