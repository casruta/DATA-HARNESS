import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

from check_handoff import check, main

ROOT = Path(__file__).resolve().parents[1]


class Handoffs(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'project'
        self.root.mkdir()
        (self.root / 'data.csv').write_text('ref_date,geo,value\n2025,Alberta,4980659\n', encoding='utf-8')
        (self.root / 'notes.md').write_text('Alberta’s population grew\nfaster than  Canada.\n', encoding='utf-8')
        (self.root / 'report.pdf').write_bytes(b'%PDF-1.7 \xff')
        self.record = {
            'task': 'Find the population', 'status': 'complete', 'summary': 'Alberta had 4,980,659 people.',
            'findings': [self.finding('data.csv', '2025,Alberta,4980659')],
            'files': ['data.csv'], 'open_questions': []}

    def finding(self, source, quote):
        return {'claim': 'A claim', 'source': source, 'locator': 'row 2', 'quote': quote}

    def problems(self, **changes):
        return check(dict(self.record, **changes), self.root)[0]

    def test_quotes_are_found_across_line_breaks(self):
        self.assertEqual(check(self.record, self.root), ([], []))
        self.assertEqual(self.problems(findings=[self.finding('notes.md', "Alberta's population grew faster than Canada.")]), [])

    def test_an_altered_number_is_rejected(self):
        self.assertIn('quote is not in', self.problems(
            findings=[self.finding('data.csv', '2025,Alberta,4980695')])[0])

    def test_quotes_in_pdfs_are_left_for_a_reader(self):
        record = dict(self.record, findings=[self.finding('report.pdf', 'Some exact words')])
        self.assertEqual(check(record, self.root), ([], [1]))
        with mock.patch('check_handoff.shutil.which', return_value='pdftotext'), \
                mock.patch('check_handoff.subprocess.run') as run:
            run.return_value = mock.Mock(returncode=0, stdout=b'Some exact\nwords')
            self.assertEqual(check(record, self.root), ([], []))
        self.assertIn('"Some exact words"', self.run_main(json.dumps(record))[1])

    def test_quotes_are_searched_inside_zip_files(self):
        with zipfile.ZipFile(self.root / 'table.zip', 'w') as archive:
            archive.writestr('table.csv', '2025,Alberta,4980659\n')
        self.assertEqual(check(dict(self.record, findings=[self.finding('table.zip', '2025,Alberta,4980659')]),
                               self.root), ([], []))
        self.assertTrue(self.problems(findings=[self.finding('table.zip', '2025,Alberta,4980695')]))

    def test_missing_and_outside_files_are_rejected(self):
        (self.root.parent / 'private.csv').write_text('2025,Alberta,4980659', encoding='utf-8')
        for name in ('absent.csv', '../private.csv', str(self.root.parent / 'private.csv')):
            with self.subTest(name):
                self.assertTrue(self.problems(files=[name]))
                self.assertTrue(self.problems(findings=[self.finding(name, '2025,Alberta,4980659')]))

    def test_long_or_empty_handoffs_are_rejected(self):
        self.assertIn('151 words', self.problems(summary='word ' * 151)[0])
        self.assertTrue(self.problems(findings=self.record['findings'] * 11))
        self.assertTrue(self.problems(findings=[], files=[]))
        self.assertTrue(self.problems(findings=[self.finding('data.csv', '2025')]))
        self.assertTrue(self.problems(status='blocked'))
        self.assertTrue(check([], self.root)[0])

    def run_main(self, *records):
        paths = []
        for number, text in enumerate(records):
            path = self.root / f'{number}.json'
            path.write_text(text, encoding='utf-8')
            paths.append(str(path))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = main(['--root', str(self.root), *paths])
        return code, output.getvalue()

    def test_one_bad_handoff_does_not_hide_a_good_one(self):
        code, output = self.run_main('{', json.dumps(self.record))
        self.assertEqual(code, 1)
        self.assertIn('do not use yet', output)
        self.assertIn('Alberta had 4,980,659 people.', output)
        self.assertEqual(self.run_main(json.dumps(self.record))[0], 0)

    def test_template_matches_the_schema(self):
        template = json.loads((ROOT / 'templates' / 'handoff.json').read_text(encoding='utf-8'))
        problems = check(template, self.root)[0]
        self.assertEqual(len(problems), 2)  # The two placeholder paths.
        self.assertTrue(all('missing or outside' in p for p in problems))

    def test_agent_files_can_be_loaded(self):
        for path in (ROOT / 'templates' / 'agents').glob('*.md'):
            with self.subTest(path.name):
                _, header, body = path.read_text(encoding='utf-8').split('---\n', 2)
                fields = dict(line.split(': ', 1) for line in header.splitlines())
                self.assertEqual(fields['name'], path.stem)
                self.assertTrue(fields['description'] and body.strip())
                self.assertNotIn('Agent', fields['tools'].split(', '))


if __name__ == '__main__':
    unittest.main()
