import unittest
from check_statistics import compare, reconcile


def sample():
    return dict(metric='common assault', geography='Edmonton', unit='incidents per 100,000',
                denominator='residents', prices='none', coverage='police reports',
                period_basis='calendar', year=2019, status='observed', source='example.csv',
                numerator=4138, population=1023307, scale=100000, value=404.38, rounding=.005)


class Validation(unittest.TestCase):
    def test_context(self):
        a = sample()
        b = dict(a, year=2025, numerator=5641, population=1238295, value=455.55)
        self.assertAlmostEqual(compare(a, b)[0]['difference'], 51.17)
        for key, value in dict(geography='Alberta', unit='incidents', prices='2025 CAD',
                               denominator='none', year=2018, population=0, scale=100,
                               status='suppressed', value=5641, coverage='survey').items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare(a, dict(b, **{key: value}))
        self.assertIn('small baseline', compare(a, b, small_base=500)[1])

    def test_parts(self):
        reconcile([('a', 1), ('b', 2)], 3)
        for parts in [[('a', 1), ('a', 2)], [('a', 2)]]:
            with self.assertRaises(ValueError):
                reconcile(parts, 3)
