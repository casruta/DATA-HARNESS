import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from check_release import check, claim, fingerprints
from test_statistics import sample


class Release(unittest.TestCase):
    def test_review_required(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = sample()
            rows = [claim('example', a, dict(a, year=2025), small_base=500)]
            (root / 'claims.json').write_text(json.dumps(rows))
            (root / 'headlines.txt').write_text(rows[0]['headline'], encoding='utf8')
            review = dict(reviewed_files=fingerprints(root, ['headlines.txt']), decisions={})
            (root / 'review.json').write_text(json.dumps(review))
            with self.assertRaises(ValueError):
                check(root, rows)
            review['decisions']['example'] = {'small baseline': 'Displayed both rates'}
            (root / 'review.json').write_text(json.dumps(review))
            check(root, rows)
            (root / 'headlines.txt').write_text('Unsupported new line\n' + rows[0]['headline'], encoding='utf8')
            with self.assertRaises(ValueError):
                check(root, rows)
