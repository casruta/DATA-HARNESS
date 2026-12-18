import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from ai_detectors import load, prepare, windows
from check_ai_writing import passages, review


class WritingReview(unittest.TestCase):
    def test_exclusions_and_line_numbers(self):
        text = '''---
title: As an AI assistant
---
# Heading
> As an AI assistant, I cannot.

“Here is a revised version.” « Voici une version révisée. »

| As an AI assistant |
~~~
As an AI assistant.
~~~
<!-- As an AI assistant. -->
**It is worth noting that** the [court](https://example.org) ruled.

## Disclosures
An AI assistant helped. As an AI assistant.
'''
        self.assertEqual(list(passages(text)), [(14, 'It is worth noting that the court ruled.')])
        self.assertEqual(review(text, 'en')['flags'][0]['rule'], 'generic_lead')
        self.assertEqual(list(passages('## Déclarations\n\nVoici une version révisée.')), [])

    def test_skip_chart_captions_and_navigation(self):
        text = ('![Chart](file.png)\n\n**Figure 1.** Caption.\n\n'
                '[Methods](methods.md) · [Source](data.csv)\n\n'
                '[Cabinet](record) rejected the project.')
        self.assertEqual(list(passages(text)), [(7, 'Cabinet rejected the project.')])

    def test_prompts_in_both_languages(self):
        for text, lang, rule in [
            ('Sure, here is your revised draft.', 'en', 'assistant_reply'),
            ('Voici une version révisée de ce passage.', 'fr', 'assistant_reply'),
            ('Il convient de noter que le projet a pris fin.', 'fr', 'generic_lead'),
            ('Cabinet refused the plan. [turn2search3]', 'en', 'citation_placeholder'),
        ]:
            with self.subTest(text=text):
                result = review(text, lang)
                self.assertEqual(result['flags'][0]['rule'], rule)
                self.assertNotIn(text, json.dumps(result, ensure_ascii=False))

    def test_repetition_localizes_every_start(self):
        text = '\n\n'.join('The main point of this ' + noun for noun in ('report', 'paper', 'study'))
        self.assertEqual(review(text, 'en')['flags'][0]['lines'], [1, 3, 5])
        self.assertEqual(review('I examined 17 disputes. The court ruled.', 'en')['flags'], [])

    def test_cli_makes_no_authorship_claim(self):
        command = [sys.executable, '-B', str(Path(__file__).with_name('check_ai_writing.py')),
                   '--language', 'fr', '--json', '-']
        text = 'Voici une version révisée.'
        result = json.loads(subprocess.check_output(command, input=text.encode()))
        self.assertEqual(result['sha256'], hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(result['detector'], {'status': 'not_requested'})
        self.assertIn('cannot establish authorship', result['notice'])
        self.assertNotIn('disclos', result['notice'].lower())
        self.assertEqual(len(result['flags']), 1)

    def test_prepare_verifies_download_and_cache_before_use(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / 'model.onnx'
            entry = (target, 'https://example.invalid/file', hashlib.sha256(b'good').hexdigest())
            with patch('ai_detectors.assets', return_value=[entry]), patch('ai_detectors.urlopen') as fetch:
                with self.assertRaisesRegex(ValueError, 'Missing'):
                    list(load('en', root))
                fetch.assert_not_called()
                fetch.return_value = BytesIO(b'wrong')
                with self.assertRaisesRegex(ValueError, 'SHA-256'):
                    prepare('en', root)
                self.assertFalse(target.exists())
                fetch.return_value = BytesIO(b'good')
                prepare('en', root)
                prepare('en', root)
                self.assertEqual(fetch.call_count, 2)
                self.assertEqual(list(load('en', root)), [b'good'])
                target.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'SHA-256'):
                    list(load('en', root))
                self.assertEqual(fetch.call_count, 2)

    def test_windows_keep_last_tokens_and_skip_short_inputs(self):
        class Tokens:
            def no_padding(self): pass
            def no_truncation(self): pass
            def num_special_tokens_to_add(self, pair): return 2
            def enable_truncation(self, max_length): self.size = max_length - 2
            def encode(self, text, add_special_tokens=True):
                if not add_special_tokens:
                    return SimpleNamespace(ids=range(len(text)))
                chunks = []
                for start in range(0, len(text), self.size):
                    indices = list(range(start, min(start + self.size, len(text))))
                    chunks.append(SimpleNamespace(ids=[-1, *indices, -2],
                                                  offsets=[(i, i+1) for i in indices]))
                chunks[0].overflowing = chunks[1:]
                return chunks[0]
        self.assertEqual(list(windows(Tokens(), [(7, 'Too short.')])), [])
        chunks = list(windows(Tokens(), [(4, 'a'*509), (10, 'b'*510)]))
        self.assertEqual([lines for lines, _, _ in chunks], [[4, 4], [4, 10], [10, 10]])
        self.assertEqual([i for _, ids, _ in chunks for i in ids[1:-1]], list(range(1021)))
        self.assertTrue(all(128 <= n <= 510 for _, _, n in chunks))
