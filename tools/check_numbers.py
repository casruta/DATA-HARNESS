"""List numbers in an article that match no checked claim. Advisory only.

A match means that some claim holds that value. It does not show that the sentence
describes the right measure, place or period. Numbers written as words are not read.
"""
import argparse
from pathlib import Path
import re

from check_readability import prose
from metrics import number
from research_integrity import read

SCALES = {'thousand': 1e3, 'thousands': 1e3, 'mille': 1e3, 'milliers': 1e3, 'k': 1e3, 'million': 1e6, 'millions': 1e6,
          'm': 1e6, 'billion': 1e9, 'billions': 1e9, 'milliard': 1e9, 'milliards': 1e9, 'b': 1e9, 'bn': 1e9,
          'trillion': 1e12}
SUFFIX = (r"(?:[\s-]*(?P<points>percentage[ -]points?|points? de pourcentage)\b"
          r"|[\s-]*(?P<percent>%|per[ -]?cent\b|pour cent\b)"
          r"|[\s-]*(?P<scale>thousand|mille|milliers|millions?|milliards?|billion|trillion)\b"
          r"|(?P<short>k|K|M|B|bn)\b)?")
DIGITS = r"(?:\d{1,3}(?:,\d{3})+|\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:[.,]\d+)?(?!\d|[.,]\d)"
# Skip digits inside names such as COVID-19 and CO2.
NUMBER = re.compile(r"(?<![\w.,])(?<![A-Za-z][-–])(?P<sign>(?<![\w%)])[+−-])?(?P<currency>\$\s?)?"
                    r"(?P<digits>" + DIGITS + ")" + SUFFIX)
# "10 to 20%" gives the first number the unit of the second.
RANGE = re.compile(r"\s*(?:-|–|—|to|and|or|à|et|ou)\s*\$?" + DIGITS + SUFFIX)

YEAR = r"(?:1[89]|20)\d\d"
MONTH = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
         r"Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|janvier|février|mars|avril|mai|"
         r"juin|juillet|août|septembre|octobre|novembre|décembre)\b\.?")
NOT_AMOUNT = r"(?![.,]?\d|\s*(?:%|per[ -]?cent|pour cent))"
# Dates, catalogue numbers and labels identify things. They are not findings.
LABELS = re.compile(
    rf"\b\d+(?:-\d+){{2,}}\b|\b\d{{1,2}}:\d\d\b"
    rf"|\b{YEAR}\s?[-–—/]\s?(?:{YEAR}|\d\d)\b{NOT_AMOUNT}"
    rf"|\b{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?\b{NOT_AMOUNT}|\b\d{{1,2}}(?:er)?\s+{MONTH}"
    r"|\b(?i:figures?|tables?|charts?|sections?|chapters?|appendix|pages?|pp?\.|volume|vol\.|no\.|"
    rf"notes?|steps?|tableau|graphique|chapitre|annexe)\s*\d+(?:[.-]\d+)*\b{NOT_AMOUNT}")

UP = (r"rose|rises?|risen|rising|increas(?:e[sd]?|ing)|gr[eo]w(?:s|n|ing|th)?|climb(?:s|ed)?|"
      r"gain(?:s|ed)?|jump(?:s|ed)?|up|higher|augment(?:é|ée|és|ées|e|ation)|hausse|progressé")
DOWN = (r"fell|falls?|fallen|falling|declin(?:e[sd]?|ing)|decreas(?:e[sd]?|ing)|drop(?:s|ped)?|"
        r"down|lower|shr[aiu]nk|reduc(?:ed|tion)|baiss(?:é|ée|és|ées|e)|diminu(?:é|ée|és|ées|e|tion)|recul(?:é)?")
HEDGE = r"about|around|roughly|approximately|almost|nearly|over|under|(?:more|less) than|environ|près de|plus de"
BEFORE = re.compile(rf"\b(?:(?P<up>{UP})|(?P<down>{DOWN}))"
                    rf"(?:\s+(?:by|of|de|d['’]|an?|another|estimated|just|only|{HEDGE}))*\s+$", re.I)
AFTER = re.compile(rf"\s+(?:(?P<up>{UP}|more)|(?P<down>{DOWN}|less|fewer))\b", re.I)
HEDGED = re.compile(rf"\b(?:{HEDGE})\s+$", re.I)


def clean(text):
    """Blank out Markdown that is not displayed, keeping line numbers."""
    def blank(match):
        return '\n' * match[0].count('\n')
    text = re.sub(r'\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*$', blank, text, flags=re.S | re.M)
    text = re.sub(r'<!--.*?-->|<[A-Za-z/][^>]*>', blank, text, flags=re.S)
    text = re.sub(r'(?m)^[ \t]*\[[^]\n]+\]:[ \t].*$', '', text)
    return re.sub(r'\[\^?\d+\](?:\([^)\n]*\))?', '', text)


def unit_of(match):
    """Return the kind of number and its multiplier."""
    if match['points']:
        return 'points', 1
    if match['percent']:
        return 'percent', 1
    word = match['scale'] or match['short']
    return 'amount', SCALES[word.lower()] if word else 1


def parse(digits):
    """Return the value and the size of its last displayed digit."""
    plain = re.sub(r'[ \u00a0\u202f]', '', digits)
    if re.fullmatch(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?', plain):
        plain = plain.replace(',', '')
    plain = plain.replace(',', '.')  # A remaining comma is a French decimal.
    return float(plain), 10.0 ** -len(plain.partition('.')[2])


def known_values(claims):
    """List (value, kind, is_change) for every number the claims support."""
    values = []
    for item in claims:
        unit = item['unit'].casefold()
        percent_unit = bool(re.search(r'%|per[ -]?cent|pour cent', unit))
        level = 'percent' if percent_unit else 'amount'
        rows = [(item['start'], level, False), (item['end'], level, False),
                (item['difference'], 'points' if percent_unit else 'amount', True)]
        for scale in {SCALES[w] for w in re.findall(r'[a-z]+', unit) if len(w) > 2 and w in SCALES}:
            rows += [(value * scale, kind, moved) for value, kind, moved in rows[:3]]
        if item['percent'] is not None:
            rows.append((item['percent'], 'percent', True))
        for row in item['observations']:
            rows += [(number(row[k]), 'amount', False) for k in ('numerator', 'population', 'scale') if k in row]
        # A unit such as "per 100,000" or an age group in the metric is part of the claim.
        for field in ('metric', 'unit', 'denominator', 'prices', 'coverage', 'period_basis', 'geography'):
            for match in NUMBER.finditer(item[field]):
                kind, scale = unit_of(match)
                rows.append((parse(match['digits'])[0] * scale, kind, False))
        values += rows
    return values


def number_flags(text, claims):
    """Yield numbers that no claim supports, or that move the wrong way."""
    known = known_values(claims)
    seen = set()
    for line, paragraph in prose(clean(text), include_labels=True):
        table = paragraph.startswith('|')
        masked = LABELS.sub(lambda m: '_' * len(m[0]), paragraph)
        for match in NUMBER.finditer(masked):
            before, after = masked[:match.start()], masked[match.end():]
            if after[:1].isalpha():
                continue
            value, step = parse(match['digits'])
            kind, scale = unit_of(match)
            bare = kind == 'amount' and scale == 1 and not match['currency'] and not match['sign']
            moved = BEFORE.search(before) or AFTER.match(after)
            if bare and re.fullmatch(YEAR, match['digits']) and not re.search(r'\b(?:by|de)\s+$', before):
                continue
            if bare and not moved and value < 10 and step == 1 and not table:
                continue

            if value == 0 and step == 1 and not moved:
                continue  # Captions explain a baseline, as in "0% means no change since 2015".

            units = [(kind, scale)]
            if bare and (following := RANGE.match(after)):
                units.append(unit_of(following))
            if table and bare:  # The column heading holds the unit.
                units = [('amount', s) for s in (1, 1e3, 1e6, 1e9)] + [('percent', 1), ('points', 1)]
            elif bare and re.match(r'\s+points?\b', after):
                units.append(('points', 1))
            tolerance = step / 2
            if HEDGED.search(before):
                # "About 1,500" is rounded to its last nonzero digit.
                digits = re.sub(r'\D', '', match['digits'])
                zeros = len(digits) - len(digits.rstrip('0')) if step == 1 and value else 0
                tolerance = step * 10 ** zeros
            matches = [(v, change) for v, k, change in known for unit, s in units
                       if k == unit and abs(abs(v) - value * s) <= tolerance * s + 1e-9 * max(1, abs(v))]
            direction = 0
            if match['sign']:
                direction = 1 if match['sign'] == '+' else -1
            elif moved:
                direction = 1 if moved['up'] else -1
                # "Rose 500" describes a change, so a starting value of 500 is not support.
                matches = [m for m in matches if m[1]]
            if matches and (not direction or any(v * direction > 0 or v == 0 for v, _ in matches)):
                continue
            issue = 'matches no checked claim.'
            if matches:
                issue = f"goes the wrong way. The checked claim is {'an increase' if direction < 0 else 'a decrease'}."
            start = max((m.end() for m in re.finditer(r'[.!?]\s+', paragraph[:match.start()])), default=0)
            end = re.search(r'[.!?](?=\s|$)', paragraph[match.end():])
            sentence = paragraph[start:match.end() + end.end() if end else None]
            flag = dict(line=line, number=match[0].strip(), issue=issue, text=sentence)
            if (key := tuple(flag.values())) not in seen:
                seen.add(key)
                yield flag


def show_numbers(path, text, claims):
    flags = list(number_flags(text, claims))
    for flag in flags:
        print(f"{path}:{flag['line']}: Warning: {flag['number']} {flag['issue']} {flag['text']}")
    if flags:
        print(f"Check {'this number' if len(flags) == 1 else f'these {len(flags)} numbers'} in {path} "
              "against the source. This warning does not block the release.")
    return flags


def check_numbers(root, review, claims):
    """Warn about reviewed Markdown and any extra lines in headlines.txt."""
    notes = review.get('editorial', {}).get('record')
    headlines = {item['headline'] for item in claims}
    for name in review['reviewed_files']:
        if name == notes or not (name == 'headlines.txt' or name.lower().endswith('.md')):
            continue
        text = (root / name).read_text(encoding='utf8')
        if name == 'headlines.txt':
            text = '\n'.join('' if row in headlines else row for row in text.splitlines())
        show_numbers(name, text, claims)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('article', type=Path)
    parser.add_argument('claims', type=Path, help='The claims.json register')
    args = parser.parse_args()
    try:
        if not show_numbers(args.article, args.article.read_text(encoding='utf8'), read(args.claims)):
            print('Every number read matches a checked claim. Compare the wording with the data yourself.')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
