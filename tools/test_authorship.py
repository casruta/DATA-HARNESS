from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_readability import analyze, protected_parts


BLOCK = "<!-- my-words -->\n\nMy own phrasing\n\n<!-- /my-words -->"


class Authorship(unittest.TestCase):
    def test_mixed_report_preserves_line_numbers(self):
        result = analyze(BLOCK + "\n\nOther draft\n\n" + BLOCK)
        self.assertEqual(result['protected_blocks'], 2)
        self.assertEqual(result['words'], 2)
        self.assertEqual([flag['line'] for flag in result['flags']], [7])

    def test_file_signals(self):
        for header in ("<!-- my-words-file -->", "---\nauthorship: human-written\n---",
                       "---\nauthorship: 'human-written' # personal\n---",
                       "---\nauthorship: ai-assisted\n---\n\n<!-- my-words-file -->"):
            original = header + "\nMy own phrasing"
            self.assertEqual(protected_parts(original)[1], [original])
            self.assertEqual(analyze(original)['words'], 0)

    def test_mixed_authorship_and_fenced_example(self):
        text = "---\nauthorship: ai-assisted\n---\n~~~\n" + BLOCK + "\n~~~\nDraft.\n" + BLOCK
        self.assertEqual(analyze(text)['protected_blocks'], 1)
        self.assertEqual(analyze(text)['words'], 1)

    def test_invalid_markers(self):
        for text in ("<!-- my-words -->", "<!-- /my-words -->", "<!-- my-words -->\n" + BLOCK,
                     "Draft.\n<!-- my-words-file -->", "<!-- my-words --"):
            with self.assertRaises(ValueError):
                analyze(text)

    def test_compare_saved_files(self):
        with TemporaryDirectory() as directory:
            old, new = (Path(directory) / name for name in ('original.md', 'draft.md'))
            old.write_text(BLOCK + '\nDraft.', encoding='utf8')
            for changed, status in [(BLOCK, 0), ('', 1), (BLOCK.replace('own', 'new'), 1),
                                    (BLOCK.replace('phrasing', 'phrasing.'), 1)]:
                new.write_text(changed + '\nEdited.', encoding='utf8')
                result = subprocess.run([sys.executable, str(Path(__file__).with_name('check_readability.py')),
                                         str(new), '--before', str(old)], capture_output=True)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertNotIn(b'My own phrasing', result.stdout)

    def test_short_inline(self):
        text = r"Before #!#my first\#!# between #!#my second\#!# after."
        self.assertEqual(analyze(text)['words'], 3)
        self.assertEqual(protected_parts(text)[1], [r'#!#my first\#!#', r'#!#my second\#!#'])

    def test_short_paragraphs(self):
        text = "#!#\nFirst.\n\nSecond.\n\\#!#"
        self.assertEqual(protected_parts(text)[1], [text])
        self.assertEqual(analyze(text)['words'], 0)
        self.assertEqual(analyze(text + "\nOther draft")['flags'][0]['line'], 6)

    def test_short_errors(self):
        for text in (r"#!#unclosed", r"\#!#", r"#!#nested #!#\#!#", "#!#\n<!-- /my-words -->"):
            with self.assertRaises(ValueError):
                analyze(text)

    def test_short_code_examples(self):
        text = r"`#!#` and `\#!#`"
        self.assertFalse(protected_parts(text)[1])
        self.assertFalse(protected_parts("~~~\n#!#\n~~~")[1])
