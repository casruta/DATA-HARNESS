"""Compare against separate, author-confirmed English and French reference sets."""
import hashlib
from math import isfinite
import re
from statistics import median

from writing_style import analyze_style

# Editorial tolerances beyond the observed range, in words or percentage points.
TOLERANCE = dict(words_per_sentence=4, sentence_length_sd=3, words_per_paragraph=15,
                 vocabulary_50_pct=8, first_person_pct=12, transitions_pct=8,
                 evidence_markers_pct=20)


def signature(paragraphs):
    prose = ' '.join(paragraph.casefold() for _, paragraph in paragraphs)
    return hashlib.sha256(prose.encode()).hexdigest()


def enough(style):
    return style['words'] >= 200 and style['sentences'] >= 8 and style['paragraphs'] >= 3


def build(samples, language, extract):
    references = {}
    for text in samples:
        if re.search(r'''(?im)^\s*authorship:\s*['"]?ai-assisted\b''', text):
            raise ValueError("Remove AI-assisted work from the independent samples.")
        paragraphs = list(extract(text))
        key = signature(paragraphs)
        if key in references:
            raise ValueError("Duplicate reference prose. Use distinct, independently written samples.")
        style, _ = analyze_style(text, paragraphs, language)
        if not enough(style):
            raise ValueError("Each sample needs 200 words, 8 sentences and 3 paragraphs of eligible prose.")
        references[key] = style['metrics']
    if len(references) < 3:
        raise ValueError("Provide at least three distinct samples in the same language.")
    return dict(schema=1, language=language, references=references)


def compare(profile, paragraphs, language, style):
    if profile is None:
        return {'status': 'no_profile'}
    if not isinstance(profile, dict) or profile.get('schema') != 1 or profile.get('language') != language:
        raise ValueError("Check the profile version and language.")
    refs = profile.get('references')
    if not isinstance(refs, dict) or len(refs) < 3:
        raise ValueError("Incomplete reference set.")
    for key, row in refs.items():
        if not re.fullmatch('[0-9a-f]{64}', key) or not isinstance(row, dict) or row.keys() != TOLERANCE.keys():
            raise ValueError("Invalid profile entry.")
        for name, value in row.items():
            if type(value) not in (int, float) or not 0 <= value <= (100 if name.endswith('_pct') else 1e8) or not isfinite(value):
                raise ValueError("Invalid profile metric.")
    if signature(paragraphs) in refs:
        return {'status': 'reference_sample'}
    if not enough(style):
        return {'status': 'too_short'}
    comparisons = {}
    for name, tolerance in TOLERANCE.items():
        values = [row[name] for row in refs.values()]
        actual = style['metrics'][name]
        low, high = min(values), max(values)
        comparisons[name] = dict(draft=actual, median=median(values), low=low, high=high,
                                 review=actual < low - tolerance or actual > high + tolerance)
    return dict(status='compared', samples=len(refs), comparisons=comparisons)
