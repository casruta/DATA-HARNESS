import unittest

from series import holm, trend


class SeriesTests(unittest.TestCase):
    def test_holm(self):
        self.assertEqual(holm([.02, .01, .6, .01]), [.04, .04, .6, .04])
        self.assertEqual(holm([.75, .7]), [1, 1])
        for invalid in ([], [-1], [True], [1.01], [float('nan')]):
            with self.assertRaises(ValueError):
                holm(invalid)

    def test_validation(self):
        rows = list(enumerate(range(10), 2000))
        for invalid in [rows[:7], rows + rows[:1], rows[:5] + rows[6:],
                        rows + [(2010.5, 1)], rows + [(2010, None)],
                        rows + [(2010, False)], rows + [(2010, float('inf'))]]:
            with self.assertRaises(ValueError):
                trend(invalid)
        for settings in [dict(block=0), dict(block=6), dict(block=True), dict(draws=5)]:
            with self.assertRaises(ValueError):
                trend(rows, **settings)

    def test_constant_and_linear(self):
        steady = trend(dict.fromkeys(range(20), 5))
        self.assertEqual((steady['low'], steady['high'], steady['ties'], steady['p']), (0, 0, 19, 1))
        falling = trend(enumerate(range(20, 0, -1), 1950))
        for k in ['per_decade', 'sen_per_decade', 'low', 'high', 'omit_min', 'omit_max']:
            self.assertAlmostEqual(falling[k], -10)
        self.assertEqual((falling['down'], falling['up'], falling['end']), (19, 0, 1969))
        self.assertFalse(falling['reversal'])

    def test_influential_year_and_gap(self):
        rows = dict(enumerate([0, 1, 2, 3, 4, 5, 6, -30, 8], 2000))
        result = trend(rows)
        self.assertEqual(result['influential_year'], 2007)
        self.assertTrue(result['reversal'])
        self.assertAlmostEqual(result['omit_max'], 10)
        self.assertEqual(result['sen_per_decade'], 10)
        self.assertAlmostEqual(result['per_decade'], -8.5)
        self.assertEqual(result, trend(reversed(list(rows.items()))))
        self.assertLess(result['low'], result['high'])

    def test_interval_respects_units(self):
        y = [2, 3, 1, 6, 3, 10, 12, 8, 9, 15, 10]
        a = trend(enumerate(y), block=3)
        b = trend(enumerate([10 - 2 * v for v in y]), block=3)
        self.assertAlmostEqual(b['low'], -2 * a['high'])
        self.assertAlmostEqual(b['high'], -2 * a['low'])
        self.assertEqual(b['p'], a['p'])
