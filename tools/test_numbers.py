from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_claims import claim
from check_numbers import number_flags
from check_release import check, fingerprints
from test_statistics import sample


def spending(**changes):
    return dict(sample(), metric='operating spending', unit='CAD', prices='current dollars',
                denominator='none', **changes)


SPENDING = claim('spending', dict(spending(), value=400e6), dict(spending(), year=2025, value=450e6))
RATE = claim('rate', sample(), dict(sample(), year=2025, value=455.55, numerator=5641, population=1238295))
VACANCY = claim('vacancy', dict(spending(), metric='vacancy', unit='%', prices='none', value=10),
                dict(spending(), metric='vacancy', unit='%', prices='none', year=2025, value=7))
REVENUE = claim('revenue', dict(spending(), metric='revenue', unit='CAD millions', value=450.9),
                dict(spending(), metric='revenue', unit='CAD millions', year=2025, value=608.7))
CLAIMS = [SPENDING, RATE, VACANCY, REVENUE]


def flagged(text):
    return [flag['number'] for flag in number_flags(text, CLAIMS)]


class Numbers(unittest.TestCase):
    def test_supported_numbers(self):
        for text in (
                'Spending rose 12.5% from $400 million in 2019 to $450 million in 2025.',
                'A 13 per cent increase, or $50 million more.',
                'The rate rose from 404.38 to 455.55 per 100,000 residents.',
                'The population was nearly 1.24 million, or 1,238,295 people.',
                'Vacancy fell 3 percentage points, from 10% to 7%.',
                'Vacancy fell 30% and stayed between 7 and 10%.',
                'Revenue reached $608.7 million, up about 35%.',
                '| Spending | 400.0 | 450.0 | 12.5 |',
                'Les dépenses ont augmenté de 12,5 % pour atteindre 450\u00a0000\u00a0000 $.'):
            with self.subTest(text):
                self.assertEqual(flagged(text), [])

    def test_unsupported_numbers(self):
        for text, expected in (
                ('Spending fell 90%.', ['90%']),
                ('Spending rose 12.6%.', ['12.6%']),
                ('Spending reached $450 billion.', ['$450 billion']),
                ('Spending rose $400 million.', ['$400 million']),
                ('Vacancy fell 3%.', ['3%']),
                ('Spending rose 0%.', ['0%']),
                ('| Spending | 400.0 | 99.9 |', ['99.9']),
                ('![Spending fell 80%](chart.png)', ['80%']),
                ('Les dépenses ont baissé de 90 %.', ['90 %'])):
            with self.subTest(text):
                self.assertEqual(flagged(text), expected)

    def test_wrong_direction(self):
        for text in ('Spending fell 12.5%.', 'A 12.5% decline.', 'Spending changed −12.5%.'):
            with self.subTest(text):
                flag, = number_flags(text, CLAIMS[:1])
                self.assertIn('an increase', flag['issue'])
        flag, = number_flags('Vacancy rose 30%.', CLAIMS)
        self.assertIn('a decrease', flag['issue'])

    def test_dates_and_labels_are_not_findings(self):
        for text in ('Table 17-10-0005-01, Figure 12 and page 40.', 'On March 12, 2025 and 2025-03-12.',
                     'COVID-19 and CO2 in the 1990s, for 2019–20.', 'Of 5 cities, the 2nd grew.',
                     'On this chart, 0% means the same level as in 2015.', '12. A list item.', 'A footnote.[^17] A citation [18](notes.md).',
                     '<!--\n77% hidden\n-->', '`99%` and https://example.ca/88'):
            with self.subTest(text):
                self.assertEqual(flagged(text), [])

    def test_line_number_and_sentence(self):
        flag, = number_flags('# Title\n\n<!-- a\nb -->\nSpending rose 12.5%. It then fell 90%. Done.', CLAIMS)
        self.assertEqual((flag['line'], flag['text']), (5, 'It then fell 90%.'))


class ReleaseDirectory(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        a = dict(spending(), value=400e6)
        self.save('observations.json', [dict(key='spending', a=a, b=dict(a, year=2025, value=450e6))])
        self.save('claims.json', [SPENDING])
        (self.root / 'headlines.txt').write_text(SPENDING['headline'], encoding='utf8')
        (self.root / 'article.md').write_text('# Example\n\nSpending fell 90%.\n', encoding='utf8')
        self.review(['headlines.txt', 'article.md'])

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding='utf8')

    def review(self, names):
        self.save('review.json', dict(reviewed_files=fingerprints(self.root, names), decisions={}))

    def command(self, *args):
        script = Path(__file__).with_name('check_release.py')
        return subprocess.run([sys.executable, '-B', str(script), str(self.root), *args],
                              capture_output=True, text=True, encoding='utf8',
                              env={'PYTHONIOENCODING': 'utf8'})

    def test_warning_does_not_block(self):
        result = self.command()
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        self.assertIn('article.md:3: Warning: 90% matches no checked claim. Spending fell 90%.', result.stdout)

    def test_extra_headline_is_read(self):
        (self.root / 'headlines.txt').write_text(SPENDING['headline'] + '\nSpending fell 80%.', encoding='utf8')
        self.review(['headlines.txt', 'article.md'])
        with redirect_stdout(StringIO()) as output:
            check(self.root, [SPENDING])
        self.assertIn('headlines.txt:2: Warning: 80%', output.getvalue())

    def fails(self, *expected, args=()):
        result = self.command(*args)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('Traceback', result.stderr)
        for text in expected:
            self.assertIn(text, result.stderr)

    def test_missing_files_are_named_together(self):
        (self.root / 'claims.json').unlink()
        (self.root / 'observations.json').unlink()
        self.fails('Missing from', 'claims.json', 'observations.json')

    def test_other_failures_are_readable(self):
        self.fails('File not found', 'old.json', args=('--previous', 'old.json'))
        (self.root / 'article.md').unlink()
        self.fails('Missing from', 'article.md')
        (self.root / 'claims.json').write_text('[', encoding='utf8')
        self.fails('claims.json is not valid JSON')
        self.root = self.root / 'nowhere'
        self.fails('Release directory not found')


if __name__ == '__main__':
    unittest.main()
