import unittest
from check_structure import SECTIONS, validate

REPORT = '# Question?\n' + ''.join(
    f'## {name}\n' + ('- One\n- Two\n- Three\n' if name == 'Key findings' else
                      '### Changes\n![Trend](plot.png)\n\n**Figure 1.** [Data](data.csv)\n'
                      if name == 'Results' else 'Text.\n') for name in SECTIONS)


class ReportStructure(unittest.TestCase):
    def test_valid(self):
        validate(REPORT + '\n```sh\n## Comment\n```\n')

    def test_reject(self):
        for bad in [REPORT.replace('## Disclosures', '## Reproducibility\nCommands.\n## Disclosures'),
                    REPORT.replace('## Introduction', '## Conclusion'),
                    REPORT.replace('## Abstract\nText.', '## Abstract'),
                    REPORT.replace('## Results', '## Results\n## Results'),
                    REPORT.replace('## Abstract', '## Data sources', 1).replace(
                        '## Data sources\nText.\n## Statistical', '## Abstract\nText.\n## Statistical'),
                    REPORT.replace('- Three', ''), REPORT.replace('Figure 1.', 'Figure 2.'),
                    REPORT.replace('[Data](data.csv)', ''), REPORT + '### Another\nText.',
                    REPORT.replace('### Changes', '#### Changes')]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(bad)
