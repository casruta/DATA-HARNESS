"""Check the public data report outline, independently of the analytical tests."""
import argparse
import re
from pathlib import Path

SECTIONS = ('Introduction', 'Key Findings', 'Data', 'Results', 'Conclusion')


def validate_narrative(text, lang='en'):
    """Check an essay without imposing the full research report's outline."""
    clean = re.sub(r'(?ms)^(`{3,}|~{3,}).*?^\1[ \t]*$', '', text)
    heads = list(re.finditer(r'^(#+) +(.+)$', clean, re.M))
    levels = [h[1] for h in heads]
    if len(heads) < 4 or levels != ['#'] + ['##'] * (len(heads)-1) or clean[:heads[0].start()].strip():
        raise ValueError('Use a title, introduction, findings and conclusion')
    names = [h[2].strip().casefold() for h in heads]
    if names[1] != 'introduction' or names[-1] != 'conclusion' or len(set(names)) != len(names):
        raise ValueError('Check narrative order and duplicate headings')
    for i, h in enumerate(heads[1:], 2):
        body = clean[h.end():heads[i].start() if i < len(heads) else None].strip()
        if not body or names[i-1] in {'abstract', 'résumé', 'key findings', 'faits saillants',
                                      'statistical methods', 'méthodes statistiques', 'appendix', 'annexe'}:
            raise ValueError('Check essay section ' + h[2])
    for n, m in enumerate(re.finditer(r'^!\[([^\]]*)\]\((.+)\)$', clean, re.M), 1):
        caption = clean[m.end():].strip().split('\n\n',1)[0]
        if not m[1].strip() or not re.match(rf'\*\*Figure\s+{n}\.',caption) or '](' not in caption:
            raise ValueError(f'{lang}: missing alt, numbered caption or chart data for figure {n}')


def validate(text):
    """Check the outline. A reader checks that the conclusion answers the introduction."""
    # Examples and hidden instructions cannot supply headings or section content.
    text = re.sub(r'(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$', '', text)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    headers = list(re.finditer(r'^(#{1,6})[ \t]+([^\n]+)$', text, re.M))
    if (not headers or headers[0][1] != '#' or text[:headers[0].start()].strip()
            or not headers[0][2].strip().endswith('?') or not re.search(r'\w', headers[0][2])):
        raise ValueError('Use the research question itself as the H1 title, ending in ?')
    if [h[2].strip() for h in headers if h[1] == '##'] != list(SECTIONS):
        raise ValueError('Use these H2 headings in order: ' + ', '.join(SECTIONS))
    current = None
    seen = set()
    topics = 0
    for i, h in enumerate(headers):
        level, label = len(h[1]), h[2].strip()
        if not label or label.casefold() in seen:
            raise ValueError('Empty or duplicate heading: ' + label)
        seen.add(label.casefold())
        body = text[h.end():headers[i+1].start() if i+1 < len(headers) else None].strip()
        if not i:
            continue
        if level == 2:
            current = label
        elif level == 3 and current == 'Results':
            topics += 1
        else:
            raise ValueError('Only Results may contain H3 subheadings: ' + label)
        if label != 'Results' and not re.sub(r'(?m)^\[[^\]]+\]: .*$', '', body).strip():
            raise ValueError('Empty section: ' + label)
        if label == 'Key Findings' and not 3 <= len(re.findall(r'^[-*+] [ \t]*\S', body, re.M)) <= 5:
            raise ValueError('Provide three to five key findings')
        if current != 'Results' and re.search(r'^!\[', body, re.M):
            raise ValueError('Place report charts in Results')
    if not topics or re.search(r'(?m)^(?:#+ |[-*] )?\[[^\]\n]+\]$', text):
        raise ValueError('Fill in all placeholders and include result topics')
    for number, match in enumerate(re.finditer(r'^!\[([^\]]*)\]\((.+)\)$', text, re.M), 1):
        caption = text[match.end():].strip().split('\n\n', 1)[0]
        if not match[1].strip() or not caption.startswith(f'**Figure {number}.'):
            raise ValueError(f'Check alt text and caption order for Figure {number}')
        if '](' not in caption and '][' not in caption:
            raise ValueError(f'Link the data for Figure {number}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--narrative', choices=('en','fr'))
    args = parser.parse_args()
    try:
        text = args.report.read_text(encoding='utf-8')
        if args.narrative:
            validate_narrative(text, args.narrative)
        else:
            validate(text)
    except ValueError as exc:
        parser.error(str(exc))
    print(f'{args.report} passes the data report structure check.')
