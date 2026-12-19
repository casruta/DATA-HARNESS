from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_editorial import check_editorial
from check_final_review import FILENAME
from check_release import fingerprints
from test_final_review import example


class Editorial(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.text = ('![Crime](plot.png)\n\n**Figure 1. Reported crime rates rose.** '
                     'The rate rose 7.2% compared with 2019. [Data](data.csv)')
        self.answer = 'The rate was higher than in 2019.'
        self.entry = dict(subject='crime rates', unit='%', comparison='compared with 2019',
                          data='data.csv', reading=self.answer)
        self.record = dict(decision='pass', record='notes.md', figures={'plot.png': self.entry})
        self.record['point_first'] = dict(outline='openings.txt', decision='pass', reading=self.answer)
        (self.root / 'openings.txt').write_text('3. Reported crime rates rose.\n')
        for path in ['plot.png', 'data.csv', 'notes.md']:
            (self.root / path).write_text(self.answer)

    def run_check(self, text, translations=None):
        (self.root / 'README.md').write_text(text)
        records = {'en': example(text, 'Reported crime rates rose.')}
        if translations:
            records['fr'] = example('Le taux a augmenté.', 'Le taux a augmenté.')
        (self.root / FILENAME).write_text(json.dumps(records))
        files = fingerprints(self.root, [p.name for p in self.root.iterdir()])
        self.record.setdefault('report_sha256', files['README.md'])
        check_editorial(self.root, dict(reviewed_files=files, editorial=self.record), drafts=translations)

    def test_generated_translation(self):
        self.run_check(self.text, {'en': self.text, 'fr': 'Le taux a augmenté.'})
        with self.assertRaisesRegex(ValueError, 'fr: Draft changed'):
            self.run_check(self.text, {'en': self.text, 'fr': 'Le taux a diminué.'})
        with self.assertRaisesRegex(ValueError, 'differ'):
            self.run_check(self.text, {'en': 'Unrelated text', 'fr': 'Le taux a augmenté.'})

    def test_group_question_reaches_editor(self):
        with redirect_stdout(StringIO()) as output:
            self.run_check(self.text.replace(' [Data]', ' A group appealed. [Data]'))
        self.assertIn('README.md:3: A group of who, or a group of what? A group appealed.',
                      output.getvalue())

    def test_active_voice_review_shows_the_sentence(self):
        with redirect_stdout(StringIO()) as output:
            self.run_check(self.text.replace(' [Data]', ' The permit was revoked. [Data]'))
        self.assertIn('README.md:3: Who did what?', output.getvalue())
        self.assertIn('The permit was revoked.', output.getvalue())

    def test_decision_question_reaches_editor(self):
        with redirect_stdout(StringIO()) as output:
            self.run_check(self.text.replace(' [Data]', ' I identified two projects that stopped. [Data]'))
        self.assertIn('README.md:3: Who made the decision?', output.getvalue())

    def test_assistant_remnant_is_advisory(self):
        with (self.root / 'openings.txt').open('a') as outline:
            outline.write('5. As an AI assistant, I can help.\n')
        with redirect_stdout(StringIO()) as output:
            self.run_check(self.text + '\n\nAs an AI assistant, I can help.')
        self.assertIn('README.md:5: assistant_reply', output.getvalue())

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
            self.run_check(self.text.replace('rose.**', 'rose.'))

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

    def test_outline_required(self):
        del self.record["point_first"]
        with self.assertRaisesRegex(ValueError, "outline"):
            self.run_check(self.text)

    def test_new_paragraph_requires_review_even_with_new_report_hash(self):
        with self.assertRaisesRegex(ValueError, "outline"):
            self.run_check(self.text + "\n\nThe city added 20 officers.")

    def test_outline_needs_a_verified_reading(self):
        for field, value in [('decision', 'revise'), ('reading', 'Not in the notes'), ('reading', '')]:
            with self.subTest(field=field, value=value):
                self.record["point_first"][field] = value
                with self.assertRaisesRegex(ValueError, 'interpretation'):
                    self.run_check(self.text)
