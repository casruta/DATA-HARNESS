import unittest
from metrics import change, constant_dollars, ratio, window


class Measures(unittest.TestCase):
    def test_eps(self):
        self.assertAlmostEqual(change(450897450, 608717000)['percent'], 35.001207, places=5)
        self.assertAlmostEqual(change(404.38, 455.55)['percent'], 12.654, places=3)
        self.assertEqual(ratio(20, 40000, 100000), 50)
        self.assertEqual(constant_dollars(80, 100, 125), 100)

    def test_bases(self):
        self.assertIsNone(change(0, 3)['percent'])
        self.assertIsNone(change(-1, 2)['percent'])
        for value in [0, -1, 'nan', 'inf', '']:
            with self.assertRaises(ValueError):
                ratio(1, value)

    def test_windows(self):
        series = {1: 3, 2: 5, 3: 6}
        self.assertEqual(window(series, [1, 2], [3])['percent'], 50)
        with self.assertRaises(KeyError):
            window(series, [1], [4])
        with self.assertRaises(ValueError):
            window(series, [1, 2], [2])
