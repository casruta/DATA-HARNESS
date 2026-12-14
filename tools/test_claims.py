import unittest
from check_claims import claim, verify, changes
from test_statistics import sample


class Claims(unittest.TestCase):
    def test_headlines(self):
        a = dict(sample(), metric='total operating spending', unit='CAD', prices='current dollars',
                 denominator='none', value=450897450)
        b = dict(a, year=2025, value=608717000)
        row = claim('eps', a, b)
        line = row['headline']
        verify([row], [row], line)
        for old, new in [('total', 'per person'), ('Edmonton', 'Alberta'), ('+', '-'),
                         ('35.0', '13.4'), ('current', 'constant'), ('2019', '2018')]:
            with self.assertRaises(ValueError):
                verify([row], [row], line.replace(old, new))
        updated = claim('eps', a, dict(b, value=400000000))
        self.assertTrue(next(changes([row], [updated]))['reversal'])
        with self.assertRaises(ValueError):
            verify([row], [updated], line)

    def test_rate(self):
        a = sample()
        row = claim('assault', a, dict(a, year=2025, value=455.55, numerator=5641, population=1238295))
        for line in ('Recorded assaults rose 36.3%', 'Spending caused crime to rise',
                     row['headline'].replace('12.7%', '51.17%')):
            with self.assertRaises(ValueError):
                verify([row], [row], line)
