from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_editorial import check_editorial
from check_release import fingerprints


class Editorial(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.text = ('![Crime](plot.png)\n\n**Figure 1. How did crime rates change?** '
                     'The rate rose 7.2% compared with 2019. [Data](data.csv)')
        self.answer = 'The rate was higher than in 2019.'
        self.entry = dict(subject='crime rates', unit='%', comparison='compared with 2019',
                          data='data.csv', reading=self.answer)
        self.record = dict(decision='pass', record='notes.md', figures={'plot.png': self.entry})
        for path in ['plot.png', 'data.csv', 'notes.md']:
            (self.root / path).write_text(self.answer)

    def run_check(self, text):
        (self.root / 'README.md').write_text(text)
        files = fingerprints(self.root, [p.name for p in self.root.iterdir()])
        self.record.setdefault('report_sha256', files['README.md'])
        check_editorial(self.root, dict(reviewed_files=files, editorial=self.record))

    def test_stale(self):
        self.run_check(self.text)
        with self.assertRaisesRegex(ValueError, 'Renew'):
            self.run_check(self.text.replace('7.2%', '8.2%'))

    def test_missing_context(self):
        for token in ['Crime', 'Figure 1.', 'crime rates', '%', '2019', 'data.csv', '![Crime](plot.png)']:
            self.record.pop('report_sha256', None)
            with self.subTest(token=token), self.assertRaises(ValueError):
                self.run_check(self.text.replace(token, ''))

    def test_missing_paragraph(self):
        self.record['figures'] = {}
        with self.assertRaisesRegex(ValueError, 'paragraphs'):
            self.run_check(self.text.replace('\n\n', '\n'))

    def test_unclosed_title(self):
        with self.assertRaisesRegex(ValueError, 'caption'):
            self.run_check(self.text.replace('?**', '?'))

    def test_link_only(self):
        self.entry['subject'] = 'Data'
        with self.assertRaisesRegex(ValueError, 'subject'):
            self.run_check(self.text)

    def test_unresolved(self):
        self.entry['reading'] = ''
        with self.assertRaisesRegex(ValueError, 'reading'):
            self.run_check(self.text)
        self.record['decision'] = 'revise'
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            self.run_check(self.text)
