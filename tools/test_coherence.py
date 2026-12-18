import unittest

from check_coherence import narrative, scan, template, verify_outline


class NarrativeReview(unittest.TestCase):
    def test_visible_prose_and_source_lines(self):
        text = """---
title: this should disappear
---
# A question?
## Introduction
They [built the library](https://example.net/open_(year)).
The library opened. ([Annual review, 2023, p. 11](https://example.net/report#page=13))

![Two unrelated sentences. Ignored.](img.png)
| The table |
| --- |
<details>
<summary>Evidence</summary>
The council recorded the [decision][record].
</details>
[record]: https://example.net/
```
## Ignore code
No change.
```
<!--
More hidden content.
-->
**Visitors came** from [several towns](source).[^1]
[^1]: The survey
"""
        headings, blocks = narrative(text)
        self.assertEqual([n for n, _, _ in headings], [4, 5])
        self.assertEqual(blocks, [
            (6, 'They built the library. The library opened.'),
            (14, 'The council recorded the decision.'),
            (24, 'Visitors came from several towns.'),
        ])
        self.assertEqual([e['line'] for e in template(text)], [6, 14, 24])

    def test_advisory_questions(self):
        text = ('# What did voters decide?\n'
                'Members voted against earlier closing times despite rising costs.\n\n'
                'Children played football during summer holidays outdoors.\n\n'
                '## Weather\n## Recap\n'
                'They played football. Children played football during summer holidays outdoors.')
        warnings = '\n'.join(scan(text, 'en'))
        self.assertIn('en 2, 4 — Can a reader', warnings)
        self.assertIn('en 6 — What does this section', warnings)
        self.assertIn('en 8 — Which person', warnings)
        self.assertIn('en 4, 8 — Does repeating', warnings)
        self.assertIn('Does the ending answer', warnings)

    def test_french_and_rhythm(self):
        self.assertIn('À qui', scan('Ils ont lu le bilan.', 'fr')[0])
        text = 'The students read the book in the park. ' * 5
        self.assertTrue(any('length' in flag for flag in scan(text, 'en')))
        self.assertTrue(scan('## Only headings', 'en'))
        with self.assertRaises(ValueError):
            scan(text, 'unknown')

    def test_shared_outline_and_variants(self):
        texts = {'en': '# Title\n\nA class.\n\nA vote.', 'fr': '# Titre\n\nUne classe.\n\nUn vote.'}
        draft = [dict(line=3, summary='Pupils meet.', link='Introduces pupils.'),
                 dict(line=5, summary='Pupils vote.', link='Explains the outcome.')]
        verify_outline(texts, draft)
        for bad in (None, {}, {'fr': draft}, draft[:1], draft[::-1], template(texts['en']),
                    [draft[0], draft[1] | {'link': None}], [draft[0], draft[1] | {'summary': ''}]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify_outline(texts, bad)
        texts['fr'] = '\n' + texts['fr']
        editions = {'en': draft, 'fr': [row | {'line': row['line'] + 1} for row in draft]}
        verify_outline(texts, editions)
        texts['fr'] = texts['fr'].replace('classe.\n\n', 'classe.\n## Vote\n')
        with self.assertRaisesRegex(ValueError, 'order'):
            verify_outline(texts, editions)


class ReviewRecord(unittest.TestCase):
    def test_current_questions(self):
        from check_coherence import verify_reading
        drafts = {'en': 'They built a house near the lake.'}
        outline = [dict(line=1, summary='House construction', link='Opening event')]
        notes = {q:'Name the builders.' for q in scan(drafts['en'], 'en')}
        self.assertTrue(notes)
        verify_reading(drafts, outline, notes)
        for bad in ({},dict.fromkeys(notes,''),dict(notes, stale='Superseded prompt')):
            with self.assertRaises(ValueError):
                verify_reading(drafts, outline, bad)
