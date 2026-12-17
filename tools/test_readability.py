import json
import unittest

from check_readability import analyze


class Readability(unittest.TestCase):
    def test_figure(self):
        report = analyze('# Heading\n\n**Figure 2. How far was each year from 2019?** '
                         'The rate rose 7.2%. [Data](data.csv) · [Prices](cpi.csv)')
        self.assertEqual(report['sentences'], 2)
        self.assertEqual(report['flags'][0]['line'], 3)
        self.assertIn('comparison', report['flags'][0]['issue'])
        self.assertFalse(analyze('The rate fell by 7.2% from 2019 to 2025.')['flags'])

    def test_prose_only(self):
        data = analyze('# ABC\n| a | b |\n![Plot](file)\n```\nword\n```')
        self.assertEqual(data['words'], 0)
        self.assertIsNone(data['grade_level'])
        json.dumps(data, allow_nan=False)

    def test_scores(self):
        data = analyze('The cat\nsat down.')
        self.assertEqual(data['sentences'], 1)
        self.assertEqual(data['flesch_ease'], 118.2)
        self.assertEqual(data['grade_level'], -2.2)

    def test_single_author_voice(self):
        def voice(text):
            return [f for f in analyze(text)['flags'] if 'author voice' in f['issue']]

        self.assertFalse(voice('I checked my estimates against US records.'))
        self.assertFalse(voice('The court granted permission. [Source](https://example.org/we)'))
        self.assertEqual(len(voice('We checked our totals. The error surprised us.')), 2)
        self.assertEqual(len(voice('We’ve compared the samples.')), 1)

    def test_advisories(self):
        data = analyze('- Changes in crime.\n- EPS ' + 'and ' * 31 + 'more.')
        self.assertEqual(len(data['flags']), 3)
        self.assertFalse(analyze('Edmonton Police Service (EPS) reported fewer cases. EPS repeated the count.')['flags'])
