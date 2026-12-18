"""Bilingual, advisory style checks. Keep draft words out of the output."""
from collections import defaultdict
from itertools import groupby
import re
from statistics import fmean, pstdev

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d+(?:[.,]\d+)*")
BREAK = re.compile(r'(?<=[.!?])\s+')
ABBREV = re.compile(r'(?:\b(?:Dr|Mr|Mrs|Ms|M|Mme|Prof|St|No|Fig|vs|p|pp)|(?:\b[a-z]\.)+[a-z])\.$', re.I)
REFERENCE = re.compile(r'\[[^\]]+\](?:\(|\[)|\[\^[^\]]+\]|https?://')
FACT = re.compile(r'\d|\b(?:according to|reported by|selon|d’après|d\x27après)\b', re.I)
TRANSITION = re.compile(
    r"^(?:moreover|furthermore|additionally|in addition|in conclusion|in summary|"
    r"all things considered|it is also worth noting|de plus|en outre|par ailleurs|"
    r"en conclusion|en résumé|en définitive|qui plus est)\b", re.I)
BALANCED = re.compile(
    r"\b(?:not only\b.+?\bbut (?:also|equally)|on (?:the )?(?:one|other) hand|"
    r"not\b[^.!?]{2,85}\bbut|non seulement\b.+?\bmais aussi|d['’]une part|"
    r"d['’]autre part|ce n['’]est pas\b[^.!?]{2,85}\bmais)\b", re.I)
GENERAL = re.compile(
    r'\b(?:(?:these|the) (?:results|findings|trends|figures|data) (?:clearly )?'
    r'(?:highlight|underscore|demonstrate|prove|reveal)|'
    r'(?:this|it) (?:clearly )?(?:underscores|highlights|proves|demonstrates)|'
    r'(?:plays?|played) (?:a |an )?(?:key|vital|important|critical|essential) role|'
    r'(?:ces (?:résultats|données|tendances|chiffres) (?:soulignent|démontrent|prouvent|révèlent)|'
    r'(?:cela|ceci) (?:souligne|démontre|prouve)|joue(?:nt)? un rôle (?:clé|essentiel|important)))\b', re.I)
PROMPTS = {
    'generic_transitions': ('Do these transitions explain how the claims connect?',
                            'Ces transitions expliquent-elles le lien entre les idées?'),
    'balanced_constructions': ('Is each contrast meaningful or does the phrasing impose a symmetry?',
                               'Chaque opposition éclaire-t-elle la comparaison?'),
    'sentence_opening': ('Do these repeated sentence openings clarify a sequence?',
                         'Ces débuts de phrase répétés clarifient-ils la suite des idées?'),
    'sentence_pattern': ('Do consecutive sentences need the same grammatical pattern?',
                         'Ces phrases successives ont-elles besoin de la même construction?'),
    'sentence_rhythm': ('Read the run aloud. Would a different sentence length clarify a point?',
                        'Lisez ces phrases à voix haute. Une autre longueur clarifierait-elle une idée?'),
    'paragraph_rhythm': ('Do these paragraphs each develop a separate point?',
                         'Chaque paragraphe développe-t-il une idée distincte?'),
    'recurring_phrase': ('A phrase recurs across paragraphs. Keep necessary names and technical terms.',
                         'Une expression revient dans plusieurs paragraphes. Gardez les noms et les termes précis.'),
    'abstract_claim': ('What observation supports this claim? Check nearby evidence and name the effect.',
                       'Quel fait étaye cette affirmation? Vérifiez les preuves voisines et précisez l’effet.'),
}


def sentences(paragraph):
    start = 0
    for boundary in BREAK.finditer(paragraph):
        piece = paragraph[start:boundary.start()]
        if not ABBREV.search(piece):
            yield piece
            start = boundary.end()
    yield paragraph[start:]


def frame(sentence):
    """Recognize a small set of surface patterns, without claiming a full parse."""
    for pattern in (
        r"^I (?:\w+ed|found|saw|used|took)\b", r"^j['’]ai \w+",
        r"^(?:the|a|an) (?:\w+ ){1,3}(?:was|were|is|are) \w+ed\b",
        r"^(?:le|la|les) (?:\w+ ){1,3}(?:a|ont) été \w+",
        r"^(?:in|en|from|de) \d{4}\b", r"^(?:if|si)\b.+,",
    ):
        if re.search(pattern, sentence, re.I):
            return pattern


def diversity(words):
    """Mean share of distinct words in moving 50-word windows."""
    if len(words) >= 50:
        return fmean(len(set(words[i:i+50])) * 2 for i in range(len(words) - 49))


def analyze_style(text, paragraphs, language):
    lengths, sizes, shapes, words = [], [], [], []
    phrases, openings, flags = defaultdict(set), [], []
    raw = text.splitlines()
    first_person = transitions = supported = 0

    def prompt(rule, lines):
        flags.append(dict(rule=rule, lines=sorted(set(lines)), review=PROMPTS[rule][language == 'fr']))

    for line, paragraph in paragraphs:
        actual = []
        for sentence in sentences(paragraph):
            tokens = WORD.findall(sentence.casefold().replace("’", "'"))
            if tokens:
                actual.append((sentence, tokens))
        if not actual:
            continue
        # Preserve source markers stripped by the Markdown reader.
        end = line
        while end < len(raw) and raw[end].strip() and not re.match(r'^\s*(?:[-+*] |\d+[.)] |[#>|])', raw[end]):
            end += 1
        evidence = bool(FACT.search(paragraph) or REFERENCE.search(' '.join(raw[line-1:end])))
        supported += evidence
        if GENERAL.search(paragraph) and not evidence:
            prompt('abstract_claim', [line])
        sizes.append((line, sum(len(tokens) for _, tokens in actual), len(actual)))
        for sentence, tokens in actual:
            lengths.append((line, len(tokens)))
            words.extend(tokens)
            opens_with_transition = bool(TRANSITION.search(sentence))
            transitions += opens_with_transition
            openings.append((line, tuple(tokens[:3]) if len(tokens) >= 5 else None))
            first_person += bool(re.search(r"\b(?:I|my|me|je|j['’]|mon|ma|mes)\b", sentence, re.I))
            shapes.append((line, frame(sentence), opens_with_transition, bool(BALANCED.search(sentence))))
            # Ignore openings, numbers and likely names. Collapse overlapping matches below.
            original = WORD.findall(sentence)
            for i in range(1, len(original) - 6):
                phrase = tuple(original[i:i+7])
                if all(token.isalpha() and token.islower() for token in phrase):
                    phrases[phrase].add(line)

    for shape, group in groupby(shapes, key=lambda row: row[1]):
        lines = [row[0] for row in group]
        if shape and len(lines) >= 3:
            prompt('sentence_pattern', lines)
    for opening, group in groupby(openings, key=lambda row: row[1]):
        lines = [row[0] for row in group]
        if opening and len(lines) >= 3 and not any(
            f['rule'] == 'sentence_pattern' and set(lines) <= set(f['lines']) for f in flags
        ):
            prompt('sentence_opening', lines)
    for rule, column in [('generic_transitions', 2), ('balanced_constructions', 3)]:
        lines = set()
        for i in range(len(shapes) - 2):
            selected = [row[0] for row in shapes[i:i+6] if row[column]]
            if len(selected) >= 3:
                lines.update(selected)
        if lines:
            prompt(rule, lines)
    for series, count, minimum, spread, rule in [
        (lengths, 5, 8, 2, 'sentence_rhythm'), (sizes, 4, 30, 6, 'paragraph_rhythm')
    ]:
        lines = set()
        for i in range(len(series) - count + 1):
            window = series[i:i+count]
            nums = [row[1] for row in window]
            if min(nums) >= minimum and max(nums) - min(nums) <= spread and len({r[2:] for r in window}) == 1:
                lines.update(row[0] for row in window)
        if lines:
            prompt(rule, lines)
    seen = []
    for lines in sorted(phrases.values(), key=len, reverse=True):
        if len(lines) >= 3 and not any(lines <= reported for reported in seen):
            prompt('recurring_phrase', lines)
            seen.append(lines)

    n = len(lengths)
    counts = [size for _, size in lengths]
    metrics = {}
    if n:
        metrics = dict(words_per_sentence=fmean(counts), sentence_length_sd=pstdev(counts),
                       words_per_paragraph=len(words)/len(sizes), vocabulary_50_pct=diversity(words),
                       first_person_pct=100*first_person/n, transitions_pct=100*transitions/n,
                       evidence_markers_pct=100*supported/len(sizes))
    return dict(words=len(words), sentences=n, paragraphs=len(sizes),
                metrics={k: round(v, 2) for k, v in metrics.items() if v is not None}), flags
