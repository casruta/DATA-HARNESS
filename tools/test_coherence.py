import unittest

from check_coherence import boundaries, narrative, reading_copy, scan, template, verify_outline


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

    def test_uninterrupted_reading(self):
        text = """---
title: Hidden
---
# Opening

## Introduction
The [council](link) voted (May 1, 2021). ([City (notice), 2021](a_(b)) · [Minutes](c))

## The vote
The council voted again.

### Results
| Results |
| --- |
| 10 |
[Records](a) · [Data](b)

![Ten voters](img.png)

**Figure 1. Ten voters.** [Data](csv)
Another caption line.

A tied vote.[^1]

Then a recount.
<!--
## Hidden
-->
```
![Test](img)
```
"""
        blocks, breaks = reading_copy(text)
        self.assertEqual(blocks, [(7, 'The council voted (May 1, 2021).'),
                                  (10, 'The council voted again.'), (23, 'A tied vote.'),
                                  (25, 'Then a recount.')])
        self.assertEqual(breaks, [(9, 'heading'), (12, 'heading'), (13, 'table'), (18, 'figure')])
        gaps = list(boundaries(text))
        self.assertEqual(gaps[0]['before'], blocks[0])
        self.assertEqual(gaps[0]['after'], blocks[1:3])
        self.assertEqual(gaps[-1]['after'], blocks[-2:])
        self.assertEqual(sum('carries across' in w for w in scan(text, 'en')), 4)

    def test_sources_cannot_supply_the_ending(self):
        text = ('# Who voted?\nThe council voted.\n\nThe council met.\n\n'
                'Students went home.\n\n[Data](csv) · [Appendix](url)')
        self.assertFalse(any('ending' in flag for flag in scan(text, 'en')))
        self.assertEqual(reading_copy('Images ![chart](a) remain.')[0], [(1, 'Images remain.')])

    def test_boundary_near_an_edge(self):
        text = '![Légende](img)\n\nLe vote.\n## Suite\nLe vote.\n\n| Fin |'
        first, middle, last = boundaries(text)
        self.assertIsNone(first['before'])
        self.assertEqual(middle['after'], [(5, 'Le vote.')])
        self.assertEqual(last['after'], [])
        self.assertTrue(any('fr 3, 4, 5 — Quelle question' in w for w in scan(text, 'fr')))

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
