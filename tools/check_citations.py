"""Render source IDs as short Markdown citations tied to verified evidence.

Adapters supply a record for each ID with a checked publisher, year, URL,
locator, excerpt and file hash. The adapter owns domain-specific provenance.
"""
import re
from urllib.parse import urlsplit

MARKER = re.compile(r'\{\{([\w.-]+(?:,[\w.-]+)*)\}\}')


def citation(key, record):
    for field in ('publisher', 'title', 'label', 'locator', 'excerpt', 'url', 'sha256'):
        if not record.get(field, '').strip():
            raise ValueError(f'{key}: missing {field}')
    if not re.fullmatch('[0-9a-f]{64}', record['sha256']):
        raise ValueError(f'{key}: invalid source fingerprint')
    url = record['url']
    parts = urlsplit(url)
    if parts.scheme != 'https' or not parts.hostname or re.search(r'[\s<>]', url):
        raise ValueError(f'{key}: check publisher URL')
    url = url.replace('(', '%28').replace(')', '%29')
    label = record['label']
    locator = record['locator']
    page = re.search(r'\bPDF (?:p\. )?(\d+)\b', locator)
    if page:
        if parts.fragment or int(page[1]) < 1:
            raise ValueError(f'{key}: invalid PDF destination')
        url += '#page=' + page[1]
    # Printed pages and PDF indices have different origins.
    printed = re.search(r'\bp\. (\d+|[ivxlcdm]+)\b', re.sub(r'PDF (?:p\. )?\d+', '', locator))
    pin = record.get('pin', '')
    if record.get('printed') and (not printed or record['printed'] != printed[1]):
        raise ValueError(f'{key}: check printed page')
    if pin:
        if pin not in locator:
            raise ValueError(f'{key}: pinpoint absent from locator')
        label += ', ' + pin
    elif printed:
        label += ', p. ' + printed[1]
    elif page:
        label += ', PDF p. ' + page[1]
    if re.search(r'[\[\]\n]', label):
        raise ValueError(f'{key}: invalid label')
    return f'[{label}]({url})'


def render(text, records):
    def replace(match):
        keys = match[1].split(',')
        if len(set(keys)) != len(keys):
            raise ValueError('Repeated ID in ' + match[0])
        links = []
        for key in keys:
            if key not in records:
                raise ValueError('Unknown citation ' + key)
            links.append(citation(key, records[key]))
        return '(' + ' · '.join(links) + ')'
    result = MARKER.sub(replace, text)
    if '{{' in result or '}}' in result:
        raise ValueError('Unresolved citation')
    return result


def verify_citations(templates, registers, drafts):
    """Match source IDs at each location across editions, then check output."""
    if not templates or templates.keys() != registers.keys() or templates.keys() != drafts.keys():
        raise ValueError('Missing citation edition')
    baseline = None
    for language, text in templates.items():
        positions = [(i, key) for i, line in enumerate(text.splitlines(), 1)
                     for key in MARKER.findall(line)]
        if not positions or (baseline is not None and positions != baseline):
            raise ValueError(f'{language}: mismatched citation positions')
        baseline = positions
        used = {key for _, group in positions for key in group.split(',')}
        if used != registers[language].keys():
            raise ValueError(f'{language}: reconcile source IDs {used ^ registers[language].keys()}')
        if render(text, registers[language]) != drafts[language]:
            raise ValueError(f'{language}: stale text or citation')
