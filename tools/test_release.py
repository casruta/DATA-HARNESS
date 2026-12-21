import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from check_release import check, check_inventory, claim, fingerprints
from test_statistics import sample


class Release(unittest.TestCase):
    def test_block_unreviewed_articles(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = sample()
            rows = [claim('example', a, dict(a, year=2025))]
            (root / 'claims.json').write_text(json.dumps(rows))
            (root / 'headlines.txt').write_text(rows[0]['headline'], encoding='utf8')
            (root / 'article.md').write_text('# Example\n\nSpending fell 90%.\n', encoding='utf8')

            def run(names, **extra):
                review = dict(reviewed_files=fingerprints(root, names), decisions={}, **extra)
                (root / 'review.json').write_text(json.dumps(review))
                check(root, rows)

            with self.assertRaisesRegex(ValueError, 'article.md'):
                run(['headlines.txt'])
            with self.assertRaisesRegex(ValueError, 'headlines.txt'):
                run(['article.md'])
            run(['headlines.txt', 'article.md'])
            (root / 'article.fr.MD').write_text('# Exemple\n', encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'article.fr.MD'):
                run(['headlines.txt', 'article.md'])
            run(['headlines.txt', 'article.md'], excluded_files={'article.fr.MD': 'Unpublished draft'})

    def test_exclusions_need_reasons(self):
        with TemporaryDirectory() as tmp:
            files = {'headlines.txt': 'hash'}
            for name, reason in [('article.md', 'Draft'), ('README.md', 'Draft'), ('notes.md', ' ')]:
                with self.subTest(name), self.assertRaisesRegex(ValueError, name):
                    check_inventory(Path(tmp), dict(reviewed_files=files, excluded_files={name: reason}))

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
