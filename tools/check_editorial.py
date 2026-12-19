"""Check reviewed Markdown, chart captions and their linked evidence."""
import re

from check_ai_writing import review as writing_review, show_flags
from check_final_review import check_files
from check_readability import analyze, ATTRIBUTION_PATTERNS, show_attribution, show_voice
from check_openings import verify_openings


def check_editorial(root, review, *, drafts=None):
    files = review['reviewed_files']
    check_files(root, files, review.get('editions'), drafts=drafts)
    if 'README.md' not in files:
        if 'editorial' in review or (root / 'README.md').exists():
            raise ValueError("Include the report in reviewed_files")
        return
    report = (root / 'README.md').read_text(encoding='utf8')
    record = review.get('editorial', {})
    if record.get('report_sha256') != files['README.md']:
        raise ValueError("Renew the comprehension review for the edited report")
    evidence = record.get('record')
    if not evidence or evidence not in files or evidence == 'README.md':
        raise ValueError("Include a separate reader review in reviewed_files")
    notes = (root / evidence).read_text(encoding='utf8')
    if not notes.strip() or record.get('decision') != 'pass':
        raise ValueError("Unresolved editorial review")
    blocks = re.split(r'\n\s*\n', report.strip())
    images = [(i, match) for i, block in enumerate(blocks)
              if (match := re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', block.strip()))]
    if len(images) != len(re.findall(r'^\s*!\[', report, re.M)):
        raise ValueError("Give each chart and caption separate Markdown paragraphs")
    entries = record.get('figures', {})
    if len(images) != len(entries) or {m[2] for _, m in images} != set(entries):
        raise ValueError("The figure inventory differs from the reader review")
    for number, (i, match) in enumerate(images, 1):
        alt, path = match.groups()
        item = entries[path]
        caption = blocks[i+1] if i+1 < len(blocks) else ''
        prose = re.sub(r'\[[^]]+\]\([^)]+\)', '', caption)
        title = rf'\*\*Figure {number}\. [^*]+[.?!]\*\*'
        if not alt.strip() or path not in files or not re.match(title, prose):
            raise ValueError(f"Check the alt text, reviewed image and adjacent caption for {path}")
        if item.get('data') not in files or f"]({item['data']})" not in caption:
            raise ValueError(f"Missing reviewed data link for {path}")
        for field in ('subject', 'comparison', 'unit'):
            phrase = item.get(field, '').strip()
            if not phrase or phrase not in prose:
                raise ValueError(f"Missing approved {field} in {path}")
        answer = item.get('reading', '').strip()
        if not answer or answer not in notes:
            raise ValueError(f"Missing verified reading for {path}")
    verify_openings(root, report, files, record, notes)
    show_flags(root / 'README.md', writing_review(report, 'en')['flags'])
    result = analyze(report)
    questions = {question for _, question in ATTRIBUTION_PATTERNS}
    show_attribution(root / 'README.md', [flag for flag in result['flags'] if flag['issue'] in questions])
    show_voice(root / 'README.md', result['flags'])
    print(f"Editorial review covers {len(images)} figures. Estimated grade {result['grade_level']}, "
          f"reading ease {result['flesch_ease']}, {len(result['flags'])} advisory flags.")
