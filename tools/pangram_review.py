"""Map an existing Pangram 4 result to reviewed Markdown. Never upload a draft."""
from bisect import bisect_left
import re


def diagnostic(data, paragraphs):
    if not isinstance(data, dict) or data.get('stage') != 'STAGE_SUCCESS':
        raise ValueError('Expected a successful Pangram task result.')
    text, version, windows = (data.get(k) for k in ('text', 'version', 'windows'))
    if not isinstance(version, str) or not re.fullmatch(r'4\.\d+(?:\.\d+)?', version):
        raise ValueError('Expected a Pangram 4 result.')
    if not isinstance(text, str) or not isinstance(windows, list) or not windows:
        raise ValueError('Missing Pangram text or windows.')
    # Preserve word order and boundaries. Only whitespace normalization is safe.
    expected = [(word, line) for line, paragraph in paragraphs for word in paragraph.split()]
    tokens = list(re.finditer(r'\S+', text))
    if not expected or [match.group() for match in tokens] != [word for word, _ in expected]:
        raise ValueError('Pangram result does not match this edition of the filtered prose.')
    starts = [m.start() for m in tokens]
    ends = [m.end() for m in tokens]
    result = []
    for item in windows:
        if not isinstance(item, dict):
            raise ValueError('Invalid Pangram window.')
        start, end = item.get('start_index'), item.get('end_index')
        if (type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text)
                or text[start:end] != item.get('text') or not text[start:end].strip()):
            raise ValueError('Invalid Pangram window offsets or text.')
        label, confidence = item.get('label'), item.get('confidence')
        if label not in ('Human Written', 'AI-Assisted', 'AI-Generated') or confidence not in ('Low', 'Medium', 'High'):
            raise ValueError('Unexpected Pangram window label or confidence.')
        first, stop = bisect_left(ends, start+1), bisect_left(starts, end)
        lines = sorted({line for _, line in expected[first:stop]})
        result.append(dict(lines=lines, label=label, confidence=confidence))
    return dict(status='imported', version=version, windows=result)
