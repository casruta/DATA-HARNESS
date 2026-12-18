"""Prompt a reading across paragraphs and check a manually written reverse outline.

A scan never certifies reasoning. Include the draft, evidence and outline in the
versioned review. A line number alone cannot detect an edit on the same line.
"""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import re

from check_readability import prose
from writing_style import WORD, analyze_style, sentences


def narrative(text):
    """Keep visible words, headings and original line numbers for the report dialect."""
    def blank(match):
        return '\n' * match[0].count('\n')

    text = re.sub(r'\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*$', blank, text, flags=re.M | re.S)
    text = re.sub(r'(?ms)^ *(~{3,}|`{3,})[^\n]*\n.*?^ *\1[ \t]*$', blank, text)
    text = re.sub(r'<!--.*?-->', blank, text, flags=re.S)
    text = re.sub(r'(?im)^[ \t]*(?:</?details[^>]*>|<summary>.*?</summary>|\[[^\n\]]+\]: .*)[ \t]*$', blank, text)
    # Keep ordinary link labels, even at the end of a paragraph. Strip linked
    # parenthetical citations, images and footnote references before segmentation.
    target = r'(?:\((?:[^()\n]|\([^()\n]*\))*\)|\[[^\]\n]*\])'
    text = re.sub(r'!\[[^\]\n]*\]' + target + r'|\[\^[^\]\n]*\]', '', text)
    text = re.sub(r'\[([^\]\n]*)\]' + target, r'\1', text)
    text = re.sub(r'\([^()\n]*(?:,\s*(?:18|19|20)\d\d\b|\b(?:pp?|paras?|par)\.)[^()\n]*\)', '', text)
    headings = [(n, len(m[1]), m[2]) for n, line in enumerate(text.splitlines(), 1)
                if (m := re.match(r'^ *(#{1,6})\s+(.+)', line))]
    paragraphs = [(n, p) for n, p in prose(text) if WORD.search(p)]
    return headings, paragraphs


# A repeated word can suggest a link, but its absence proves nothing.
STOP = set(('this that when then with from which what whom their there they these those '
            'were have been would will about also after under over into other more some '
            'cette sont dans avec pour plus même fait entre leur leurs selon sous après '
            'quand comme aussi sans nous vous elles autre avant tout tous ainsi').split())


def topics(text):
    return {word for word in WORD.findall(text.casefold()) if len(word) >= 4
            and word.isalpha() and word not in STOP}


def scan(text, lang):
    """Return line-numbered reading questions, never a score or a publication veto."""
    if lang not in ('en', 'fr'):
        raise ValueError('Expected en or fr')
    fr = lang == 'fr'
    headings, blocks = narrative(text)
    result = []

    def ask(lines, en, french=None):
        prompt = french if fr and french else en
        result.append(f'{lang} {", ".join(map(str, lines))} — {prompt}')

    if not blocks:
        ask([1], 'Where is the narrative?', 'Où est le texte de l’article?')
        return result
    _, flags = analyze_style(text, blocks, lang)
    for flag in flags:
        ask(flag['lines'], flag['review'])
    sections = [line for line, level, _ in headings if level == 2]
    counts = [0] * (len(sections) + 1)
    seen = {}
    for i, (line, paragraph) in enumerate(blocks):
        section = bisect_right(sections, line)
        counts[section] += 1
        if re.search(r'^(?:cela|ceci|ils|elles|ceux-ci|ces derniers)\b' if fr
                     else r'^(?:this|that) (?:was|is|meant|made|led|caused|shows)\b|^(?:they|it)\b',
                     paragraph, re.I):
            ask([line], 'Which person, event or finding does the opening refer to?',
                'À qui ou à quoi renvoie le début du paragraphe?')
        for sentence in sentences(paragraph):
            words = WORD.findall(sentence.casefold())
            if len(words) >= 7:
                phrase = ' '.join(words)
                if phrase in seen:
                    ask([seen[phrase], line], 'Does repeating this sentence advance the argument?',
                        'Pourquoi répéter cette phrase?')
                seen[phrase] = line
            if len(words) > 45:
                ask([line], 'Would separating the claims make the sentence easier to follow?',
                    'Serait-il plus clair de séparer les idées de cette phrase?')
        if i and counts[section] > 1:
            prev, prior = blocks[i - 1]
            before, after = topics(prior), topics(paragraph)
            if min(len(before), len(after)) >= 6 and before.isdisjoint(after):
                ask([prev, line], 'Can a reader follow the change of subject here?',
                    'Le lecteur peut-il suivre le changement de sujet?')
    for line, count in zip(sections, counts[1:]):
        if not count:
            ask([line], 'What does this section explain?', 'Que faut-il retenir de cette section?')
    if len(blocks) >= 3:
        opening = topics(' '.join([title for _, level, title in headings if level == 1] + [blocks[0][1]]))
        ending = topics(' '.join(p for _, p in blocks[-2:]))
        if opening and opening.isdisjoint(ending):
            ask([blocks[0][0], blocks[-1][0]], 'Does the ending answer the opening question?',
                'La fin répond-elle à la question de départ?')
    return result


def template(text):
    return [dict(line=n, summary='', link='') for n, _ in narrative(text)[1]]


def verify_outline(drafts, outline):
    """Check coverage, order and parallel structure. Readers judge the explanations."""
    if not drafts or not set(drafts) <= {'en', 'fr'}:
        raise ValueError('Supply the current editions')
    if isinstance(outline, dict) and set(drafts) != set(outline):
        raise ValueError('Provide an outline for each edition')
    structure = None
    for lang, text in drafts.items():
        entries = outline[lang] if isinstance(outline, dict) else outline
        headings, blocks = narrative(text)
        if not blocks or not isinstance(entries, list) or len(entries) != len(blocks):
            raise ValueError(f'{lang} needs one outline entry per paragraph')
        for (n, _), item in zip(blocks, entries):
            if not isinstance(item, dict) or type(item.get('line')) is not int or item['line'] != n:
                raise ValueError(f'{lang} expected paragraph starting on line {n}')
            for field in ('summary', 'link'):
                value = item.get(field)
                if not isinstance(value, str) or not 2 <= len(WORD.findall(value)) <= 60:
                    raise ValueError(f'{lang} line {n} needs a short {field} in the outline')
        # Compare heading levels and the positions of paragraphs between them.
        shape = [level for _, level in sorted([(n, level) for n, level, _ in headings]
                                             + [(n, 0) for n, _ in blocks])]
        if structure is not None and shape != structure:
            raise ValueError('Check section and paragraph order across editions')
        structure = shape


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('language', choices=['en', 'fr'])
    parser.add_argument('draft', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--template', action='store_true', help='Print an empty JSON outline')
    mode.add_argument('--outline', type=Path, help='Check a completed JSON outline')
    args = parser.parse_args()
    draft = args.draft.read_text(encoding='utf8')
    if args.template:
        print(json.dumps(template(draft), indent=2))
    else:
        for warning in scan(draft, args.language):
            print(warning)
        if args.outline:
            try:
                data = json.loads(args.outline.read_text(encoding='utf8'))
                verify_outline({args.language: draft}, data.get(args.language) if isinstance(data, dict) else data)
            except ValueError as error:
                parser.error(str(error))


def verify_reading(drafts, outline, resolutions):
    """Require an editorial response to current prompts, without enforcing rewrites."""
    verify_outline(drafts, outline)
    expected = {warning for lang, text in drafts.items() for warning in scan(text, lang)}
    if not isinstance(resolutions, dict) or expected != resolutions.keys():
        raise ValueError('Review the current coherence prompts in every edition')
    for warning, note in resolutions.items():
        if not isinstance(note, str) or len(WORD.findall(note)) < 3:
            raise ValueError('Explain the editorial decision for ' + warning)
