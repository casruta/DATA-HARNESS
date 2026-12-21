"""Check English and French attribution and voice, and estimate English readability.

This is a heuristic scan, not a grammar test. Vowel groups approximate syllables.
Numbers count as one word and one syllable. Check the rendered text separately.
"""
from author_protection import inspect as inspect_author_protection

import argparse
import json
from pathlib import Path
import re

WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*|\d+(?:[,.]\d+)*")
VAGUE = re.compile(r"\b(how far (?:was|were) (?:each|the) year|the measure|"
                   r"where it started|this (?:shows|means|explains)|both endpoint years)\b", re.I)
FRAGMENT = re.compile(r"^(?:changes? (?:in|from|since)|(?:each|both) \w+ compared with|"
                      r"an? (?:increase|decline|decrease) of)\b", re.I)


GROUP_QUESTION = 'A group of who, or a group of what?'
GROUP_QUESTION_FR = 'Un groupe de qui ou de quoi ?'
# Prompt for indefinite labels. A later "the group" can have a clear antecedent.
GROUP = re.compile(
    r"\b(?:a|an|one|some|several|multiple|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+"
    r"(?:(?:local|community|environmental|advocacy|opposition|unnamed)\s+)?"
    r"(?:groups?|organi[sz]ations?|coalitions?)\b"
    r"(?:\s+of\s+(?:people|residents|protesters|opponents|citizens|locals)\b)?"
    r"(?!\s+(?:called|named|known as|of|to|and|or)\b)", re.I)
GROUP_FR = re.compile(
    r"\b(?:un|une|des|plusieurs|certains|certaines|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|\d+)\s+"
    r"(?:groupes?|organismes?|organisations?|coalitions?)\b"
    r"(?!\s+(?:appelé|nommé|de\b|d['’]))", re.I)


def prose(text, *, include_labels=False):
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
        label = row.startswith(('#', '|', '!['))
        if row.startswith('<!--') or (label and not include_labels) or (include_labels and row.startswith('>')):
            row = ''
        item = re.match(r'^(?:[-+*]|\d+[.)])\s+', row)
        if lines and (item or label or not row):
            yield start, ' '.join(lines)
            lines = []
        if item:
            row = row[item.end():]
        # A source-only parenthesis can contain page abbreviations that
        # resemble sentence endings. Keep ordinary link labels in the sentence.
        if not include_labels:
            row = re.sub(r'^(?:</?details>|<summary>.*?</summary>)$', '', row)
            link = r'\[[^\]]+\]\([^)]+\)'
            row = re.sub(r'\(' + link + r'(?:\s*·\s*' + link + r')*\)', '', row)
            row = row.rstrip('*').rstrip()
        # Drop trailing source lists, but retain link labels used within prose.
        if not include_labels:
            row = re.sub(r'(?:\[([^\]]+)\]\([^)]+\)\s*·?\s*)+$', '', row)
        row = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', row)
        row = re.sub(r'`[^`]*`|https?://\S+|[*_]', '', row).strip()
        row = re.sub(r'^(?:Figure|Table) \d+\.\s*', '', row)
        if label and row:
            yield i, row
        elif row:
            if not lines:
                start = i
            lines.append(row)


VOICE_QUESTION = 'Who did what? Use active voice if the record identifies the actor.'
VOICE_QUESTION_FR = 'Qui a fait quoi ? Privilégiez la voix active si la source identifie la personne ou l’organisme.'
# Look for common passive constructions. Linking verbs and active French
# compounds such as "est passé" need no rewrite. A reviewer makes the final call.
PASSIVE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being)\s+(?:(?:not|never|[a-z]+ly)\s+){0,2}"
    r"(?:[a-z]{2,}ed|given|made|taken|written|shown|built|held|sent|paid|spent|"
    r"chosen|overseen|found|set|put|led|won|done|known|brought|cut|drawn|kept|told)\b", re.I)
PASSIVE_FR = re.compile(
    r"(?<!\bse )(?<!s’)(?<!s')\b(?:est|sont|était|étaient|été|être|sera|seront|serait|seraient)\s+"
    r"(?:(?:pas|jamais|[a-zéè]+ment)\s+){0,2}"
    r"(?!ltée\b)(?:(?!(?:pass|entr|rest|arriv|tomb|all|mont|retourn|décéd)é)[a-zÀ-ÿ]{2,}é|"
    r"pris|mis|soumis|admis|exclu|inclus|fait|écrit|construit|rendu|retenu|prévu|défini)e?s?\b", re.I)


def review_flags(text, patterns):
    """Show editors the original sentence, even when it contains a quotation."""
    for line, paragraph in prose(text, include_labels=True):
        masked = re.sub(r'“[^”]*”|"[^"]*"|«[^»]*»', lambda m: '_' * len(m[0]), paragraph)
        for sentence in re.finditer(r'\S.*?(?:[.!?](?=\s)|$)', masked):
            for pattern, question in patterns:
                if pattern.search(sentence[0]):
                    yield dict(line=line, issue=question, text=paragraph[sentence.start():sentence.end()])
                    break


# A grammatically active author can still hide the actor behind a decision.
# Limit this to reported outcomes so methods and observations remain in first person.
DECISION_QUESTION = 'Who made the decision? Lead with the actor and the outcome.'
DECISION_QUESTION_FR = 'Qui a pris la décision ? Nommez d’abord le responsable et précisez sa décision.'
INDIRECT_DECISION = re.compile(
    r"^I (?:identified|found|counted|recorded|noted)\s+(?:that\s+)?"
    r"(?:\w+\s+){0,4}(?:proposals?|projects?|permits?|applications?|approvals?)\s+"
    r"(?:(?:that|which)\s+)?(?:stopped|ended|lost approval|fell through|"
    r"(?:was|were|had been) (?:rejected|approved|denied|withdrawn|overturned|revoked|abandoned))\b", re.I)
INDIRECT_DECISION_FR = re.compile(
    r"^J['’]ai (?:recensé|identifié|relevé|compté|constaté)\s+(?:que\s+)?"
    r"(?:\w+\s+){0,4}(?:projets?|propositions?|permis|demandes?|autorisations?)\s+"
    r"(?:qui\s+)?(?:(?:a|ont) (?:pris fin|perdu leur autorisation|perdu son autorisation)|"
    r"(?:(?:a|ont) été )?(?:rejeté|refusé|annulé|retiré|abandonné|approuvé)e?s?)\b", re.I)
ATTRIBUTION_PATTERNS = ((GROUP, GROUP_QUESTION), (GROUP_FR, GROUP_QUESTION_FR),
                        (INDIRECT_DECISION, DECISION_QUESTION), (INDIRECT_DECISION_FR, DECISION_QUESTION_FR))


def attribution_flags(text):
    return review_flags(text, ATTRIBUTION_PATTERNS)


def active_voice_flags(text):
    return review_flags(text, ((PASSIVE, VOICE_QUESTION), (PASSIVE_FR, VOICE_QUESTION_FR)))


def show_voice(path, flags):
    for flag in flags:
        if flag['issue'] in (VOICE_QUESTION, VOICE_QUESTION_FR):
            print(f"{path}:{flag['line']}: {flag['issue']} {flag['text']}")


def show_attribution(path, flags):
    for flag in flags:
        print(f"{path}:{flag['line']}: {flag['issue']} {flag['text']}")
    if any(flag['issue'] in (GROUP_QUESTION, GROUP_QUESTION_FR) for flag in flags):
        print("Identify the people or organizations, their actions and who decided. "
              "Check the source. If it does not identify them, say so.")


def syllables(token):
    word = token.lower()
    if word.endswith('e') and not word.endswith('le'):
        word = word[:-1]
    return max(1, len(re.findall('[aeiouy]+', word)))


def analyze(text):
    flags, seen = [*attribution_flags(text), *active_voice_flags(text)], set()
    style_text, _ = inspect_author_protection(text)
    words = sentences = sounds = 0
    for line, paragraph in prose(style_text):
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
    parser.add_argument('--check-attribution', action='store_true',
                        help='Print attribution questions and exit 1 if any need review.')
    parser.add_argument('--check-active-voice', action='store_true',
                        help='Print possible passive sentences for editorial review (advisory).')
    parser.add_argument('--before', type=Path, help='Check protected text and its section against an original.')
    args = parser.parse_args()
    text = args.report.read_text(encoding='utf8')
    try:
        before = inspect_author_protection(args.before.read_text(encoding='utf8'))[1] if args.before else None
        current = inspect_author_protection(text)[1]
    except ValueError as error:
        parser.error(str(error))
    if before is not None and before != current:
        parser.exit(1, 'Review changes to protected author wording or its section.\n')
    questions = list(attribution_flags(text)) if args.check_attribution else []
    if questions:
        show_attribution(args.report, questions)
    if args.check_active_voice:
        show_voice(args.report, active_voice_flags(text))
    if not args.check_attribution and not args.check_active_voice:
        print(json.dumps(analyze(text), indent=2, ensure_ascii=False))
    if questions:
        raise SystemExit(1)
