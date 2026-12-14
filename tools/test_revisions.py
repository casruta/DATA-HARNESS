import unittest

from revisions import conclusion_change, coverage, revisions


class Revisions(unittest.TestCase):
    def test_observations(self):
        original = [dict(id='A', year=2020, value='', flag='M'),
                    dict(id='B', year=2020, value=None, flag='')]
        new = [dict(id='C', year=2020, value=None, flag=''),
               dict(id='A', year=2020, value='0', flag='T')]
        diff = revisions(original, new, ['id', 'year'], ['value', 'flag'])
        self.assertEqual(diff[0], dict(key=('A', 2020), field='value',
                                      before='', after='0', kind='revised'))
        self.assertEqual(diff[1]['after'], 'T')
        self.assertEqual([r['kind'] for r in diff[2:]], ['removed'] * 2 + ['added'] * 2)
        self.assertEqual(revisions(original, original[::-1], ['id'], ['value']), [])

    def test_invalid_observations(self):
        row = dict(id='A', value=0)
        for bad in [[row, row], [{}], [dict(row, id=' ')], [dict(row, value=float('nan'))]]:
            with self.assertRaises(ValueError):
                revisions([row], bad, ['id'], ['value'])

    def test_fixed_frame(self):
        with self.assertRaises(ValueError):
            coverage({True: 1}, {1: 1})
        weights = {'north': 3, 'south': 1}
        self.assertEqual(coverage({'north': 0, 'south': -4}, weights)['mean'], -1)
        for sample in [{'south': 0}, {'south': 0, 'north': None}]:
            self.assertEqual(coverage(sample, weights),
                             dict(mean=None, fraction=0.25, missing=['north']))
        for values, frame in [({'extra': 1}, weights), ({}, {}), ({}, {'north': 0}),
                              ({'south': 'nan'}, weights)]:
            with self.assertRaises(ValueError):
                coverage(values, frame)

    def test_conclusions(self):
        old = dict(estimate=2, lower=1, upper=4, geography='A')
        self.assertIn("material", conclusion_change(dict(old, estimate=0.2), dict(old, estimate=0.3), material=0.1)["flags"])
        new = dict(estimate=-1, lower=-2, upper=0, geography='B')
        self.assertEqual(conclusion_change(old, new, material=3)['flags'],
                         ['direction', 'interval_support', 'material', 'changed:geography'])
        self.assertEqual(conclusion_change(old, dict(old, lower=0))['flags'], ['interval_support'])
        self.assertFalse(conclusion_change(old, old)['review'])
        self.assertEqual(conclusion_change(old, dict(old, estimate=2.001), material=1)['flags'],
                         ['revised'])
        self.assertEqual(conclusion_change(old, None)['flags'], ['removed'])
        self.assertEqual(conclusion_change(None, old)['flags'], ['added'])
        for invalid in [{}, dict(old, lower=5), dict(old, estimate=float('inf'))]:
            with self.assertRaises(ValueError):
                conclusion_change(old, invalid)
