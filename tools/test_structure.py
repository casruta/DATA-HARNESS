import re
import unittest
from pathlib import Path

from check_structure import validate

# Independent of the checker's list so changing either order breaks the test.
REPORT = """# Did library visits rise after the change in hours?

## Introduction

The library extended its hours in May. Did entries rise in June?

## Key Findings

- Entries rose by 10% from May to June.
- Both branches recorded increases.
- The counters measured visits, including repeat visits.

## Data

I compared monthly totals from the door counters at both branches.

## Results

### Monthly entries

The counters recorded 110 entries in June and 100 in May.

![Monthly library entries](plot.png)

**Figure 1. Entries rose by 10%.** [Data](data.csv)

## Conclusion

Visits rose after the change in hours. The counts alone cannot tell us why.
"""


class ReportStructure(unittest.TestCase):
    def test_valid(self):
        validate(REPORT)
        validate(REPORT + '\n```sh\n## Comment\n```\n')
        validate(REPORT.replace('## Conclusion', '### Repeat visits\nCounts include re-entry.\n## Conclusion'))

    def test_template_matches_checker(self):
        template = (Path(__file__).resolve().parents[1] / 'templates/research-report.md').read_text(encoding='utf8')
        with self.assertRaises(ValueError):
            validate(template)
        filled = re.sub(r'\[[^\]\n]+\]', 'Example', template.replace('# [Research Question]', '# What changed?'))
        validate(filled)

    def test_reject_old_and_mixed_outlines(self):
        old = ('Abstract', 'Key findings', 'Introduction', 'Data sources',
               'Statistical methods', 'Results', 'Disclosures')
        for bad in (
            '# What changed?\n' + ''.join(f'## {name}\nText.\n' for name in old),
            REPORT.replace('## Introduction', '## Abstract\nAnswer.\n## Introduction'),
            REPORT.replace('## Key Findings', '## Key findings'),
            REPORT.replace('## Data', '## Data sources\nRecords.\n## Statistical methods'),
            REPORT.replace('## Introduction', '## Data').replace(
                '## Data\n\nI compared', '## Introduction\n\nI compared'),
            REPORT.replace('## Results', '## Results\n## Results'),
            REPORT + '\n## Disclosures\nAssistance.\n',
            REPORT + '\n## Reproducibility\nCommands.\n',
        ):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'H2 headings'):
                validate(bad)

    def test_require_a_question_and_complete_sections(self):
        for bad in (
            REPORT.replace('hours?', 'hours.'),
            REPORT.replace('## Introduction', '# Another question?\n## Introduction'),
            REPORT.replace('## Introduction', '## Introduction\n### Scope'),
            REPORT.replace('### Monthly entries', '#### Monthly entries'),
            REPORT.replace('### Monthly entries', ''),
            REPORT.replace('### Monthly entries', '### [Subject of comparison]'),
            REPORT.replace('I compared monthly totals from the door counters at both branches.', ''),
            REPORT.split('## Conclusion')[0],
            REPORT.split('## Conclusion')[0] + '## Conclusion\n<!-- TODO -->',
            REPORT.split('## Conclusion')[0] + '## Conclusion\n[source]: source.csv',
            REPORT + '### Another\nText.',
            REPORT.replace('- Entries rose', 'Entries rose'),
            REPORT.replace('## Data', '- Four\n- Five\n- Six\n## Data'),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(bad)

    def test_keep_chart_checks(self):
        for bad in (
            REPORT.replace('Figure 1.', 'Figure 2.'),
            REPORT.replace('[Data](data.csv)', ''),
            REPORT.replace('![Monthly library entries]', '![]'),
            REPORT.replace('## Results', '![Chart](early.png)\n\n## Results'),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(bad)
