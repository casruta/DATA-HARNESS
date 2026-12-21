from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from author_protection import inspect
from check_readability import analyze


BLOCK = "<!-- my-words -->\n\nI identified projects that stopped.\n\n<!-- /my-words -->\n"


class AuthorProtection(unittest.TestCase):
    def test_moved_edited_and_removed(self):
        old = "# Title\n\n## First\n\n" + BLOCK + "\n## Next\n\n"
        with TemporaryDirectory() as directory:
            before, after = (Path(directory) / name for name in ("before.md", "after.md"))
            before.write_text(old, encoding="utf8")
            for candidate, expected in (
                (old + "New unprotected words.", 0),
                ("# Title\n\n## First\n\n## Next\n\n" + BLOCK, 1),
                (old.replace("identified", "found"), 1),
                (old.replace(BLOCK, ""), 1),
            ):
                after.write_text(candidate, encoding="utf8")
                result = subprocess.run(
                    [sys.executable, "-B", str(Path(__file__).with_name("check_readability.py")),
                     str(after), "--before", str(before)], capture_output=True)
                self.assertEqual(result.returncode, expected, result.stderr)

    def test_attribution_still_runs_on_protected_words(self):
        result = analyze(BLOCK)
        self.assertEqual(result["words"], 0)
        self.assertTrue(any("Who made" in flag["issue"] for flag in result["flags"]))

    def test_inline_legacy_and_broken_markers_fail_closed(self):
        for source in ("Lead #!# words \\#!#.", "#!#\n\nPartial.\n",
                       "One sentence\n#!#\nContinuation.\n\\#!#\n"):
            with self.assertRaises(ValueError):
                inspect(source)
        self.assertEqual(len(inspect("#!#\n\nParagraph.\n\n\\#!#\n")[1]), 1)

    def test_code_examples_are_not_markers(self):
        source = "```md\n#!#\n```\n\n> ```\n> #!#\n> ```\n\nSay `#!#\nthen \\#!#`.\n"
        self.assertEqual(inspect(source), (source, []))

    def test_a_whole_document_is_protected(self):
        source = "---\nauthorship: human-written\n---\n\nMy words.\n"
        self.assertEqual(inspect(source)[1], [((), source)])
