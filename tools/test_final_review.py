"""Synthetic reviews only. No release workflow generates reader answers or approvals."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_final_review import FILENAME, fingerprint, opening, template, verify_final
from check_release import check, claim, fingerprints
from test_statistics import sample


ESSAY = """# Did attendance change?

## Introduction

We counted entries. <!-- Private note -->

## Who returned?

The library counted 120 entries.

## Conclusion

A visitor could enter twice.
"""


PLAN = dict(start='The library changed its hours.', finish='The counter counts entries.',
            discoveries='Visitors may enter twice.', cuts='Leave out opening ceremonies.')


def example(text, chosen, *, protect=False, writer='Author'):
    record = template(text, protect)
    record['writer'] = writer
    record['plan'] = PLAN.copy()
    for row in record['paragraphs']:
        row.update(inherit='Library hours', add='Door counts', why_now='Establish the unit.',
                   next='Repeat visits', edit='Keep the count beside its definition.')
    for gap in record['boundaries']:
        gap.update(question='What did we count?', answer='The register lists door entries.')
    record['editor'].update(name='Copy editor', weakness='The unit was ambiguous.',
                            original='More people visited.', sentence_edit='More visits were logged.',
                            alternative=chosen,
                            choice='alternative', reason='The counter measures entries.')
    record['critic'].update(name='Critic', misreading='Every entry is a new visitor.',
                            response='A visitor can enter twice.')
    reading = record['readings'][0]
    reading.update(reader='First reader', verifier='Verifier', evidence='Door log, row A.',
                   expected='120 entries in week two.', interpretation='accurate', decision='pass')
    reading['opening'].update(question='Did counts change?', finding='The library counted entries.',
                              number='No count yet.', limits='People can return.',
                              difficulty='No difficulty with the unit.')
    reading['full'].update(finding='There were 120 entries.', limits='No unique count.',
                           change='The total is now clear.', lost_thread='The count kept me oriented.',
                           examples='One visitor can account for two entries.', cuts='Keep both visits.',
                           transitions='The comparison follows the count.', ending='I reconsidered the unit.')
    return record


class FinalReview(unittest.TestCase):
    def setUp(self):
        self.record = example(ESSAY, 'The library counted 120 entries.', protect=True)
        self.reading = self.record['readings'][0]

    def check(self, text=ESSAY):
        verify_final({'en': text}, {'en': self.record})

    def test_blind_opening(self):
        self.assertEqual(opening(ESSAY), '# Did attendance change?\n\nWe counted entries.\n')
        for title in ('Key Findings', 'Faits saillants'):
            report = ESSAY.replace('## Who returned?', f'## {title}\n\n- 120 entries.\n\n## Data')
            packet = opening('---\nreviewer: Secret\n---\n' + report)
            self.assertIn('- 120 entries.', packet)
            for leak in ('Secret', 'Private note', 'The library', 'twice'):
                self.assertNotIn(leak, packet)
        with self.assertRaisesRegex(ValueError, 'Introduction'):
            opening('No title or sections.')

    def test_exact_edition_set(self):
        self.check()
        other = ESSAY.replace('120', '125')
        drafts = {'en': ESSAY, 'fr': other}
        pair = dict(en=self.record, fr=example(other, '125 entries.'))
        verify_final(drafts, pair)
        for records in ({'en': self.record}, dict(pair, fr=self.record), dict(pair, extra={})):
            with self.subTest(keys=records.keys()), self.assertRaises(ValueError):
                verify_final(drafts, records)

    def test_distinct_edit_required_even_when_keeping_original(self):
        editor = self.record['editor']
        editor.update(choice='original', original=editor['alternative'], alternative='120 visits.')
        self.check()
        for change in (dict(alternative=' THE library counted 120 entries. '), dict(reason=''),
                       dict(choice='accept'), dict(original='We counted entries.')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_final({'en': ESSAY}, {'en': dict(self.record, editor=editor | change)})

    def test_locked_intro_stays_locked_when_draft_hash_is_renewed(self):
        changed = ESSAY.replace('We counted', 'We estimated')
        self.reading['sha256'] = fingerprint(changed)
        with self.assertRaisesRegex(ValueError, 'Protected introduction'):
            self.check(changed)

    def test_missing_work(self):
        for path in ('writer', 'editor.weakness', 'editor.sentence_edit', 'plan.cuts', 'full.examples',
                     'full.lost_thread', 'full.transitions', 'full.cuts', 'full.ending', 'critic.response',
                     'reader', 'opening.question',
                     'opening.number', 'opening.difficulty', 'full.change', 'verifier', 'evidence',
                     'expected', 'decision'):
            data = deepcopy(self.record)
            where = data if path.split('.')[0] in data else data['readings'][0]
            if '.' in path:
                key, field = path.split('.')
                where = where[key]
            else:
                field = path
            where[field] = 'pending'
            with self.subTest(path=path), self.assertRaises(ValueError):
                verify_final({'en': ESSAY}, {'en': data})
        with self.assertRaises(ValueError):
            verify_final({'en': ESSAY}, {'en': template(ESSAY)})

    def test_coverage_and_order(self):
        for key, field in [('paragraphs', 'why_now'), ('boundaries', 'answer')]:
            rows = self.record[key]
            for bad in [rows[1:], rows[::-1], [dict(rows[0], line=1)] + rows[1:],
                        [rows[0] | {field: 'pending'}] + rows[1:]]:
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    verify_final({'en': ESSAY}, {'en': self.record | {key: bad}})
        self.record['boundaries'][0]['kind'] = 'table'
        with self.assertRaisesRegex(ValueError, 'boundaries'):
            self.check()

    def test_structural_edit_needs_current_text(self):
        modified = ESSAY.replace('twice', 'again')
        self.reading['sha256'] = fingerprint(modified)
        with self.assertRaisesRegex(ValueError, 'structural edit'):
            self.check(modified)

    def test_sentence_edit_may_win(self):
        editor = self.record['editor']
        editor.update(choice='sentence_edit', sentence_edit=editor['alternative'],
                      alternative='The library counted repeat entries.')
        self.check()
        editor['alternative'] = editor['sentence_edit']
        with self.assertRaisesRegex(ValueError, 'distinct'):
            self.check()

    def test_independence(self):
        for role, name in [('reader', ' Copy  EDITOR '), ('reader', 'Verifier'),
                           ('verifier', 'Author'), ('verifier', 'Critic')]:
            with self.subTest(role=role, name=name), self.assertRaises(ValueError):
                verify_final({'en': ESSAY}, {'en': dict(self.record, readings=[self.reading | {role: name}])})
        self.record['editor']['name'] = 'author'
        with self.assertRaisesRegex(ValueError, 'separate'):
            self.check()

    def test_stale(self):
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.check(ESSAY.replace('twice', 'again'))

    def test_pass_cannot_override_misreading(self):
        self.reading['interpretation'] = 'misleading'
        with self.assertRaisesRegex(ValueError, 'material'):
            self.check()

    def test_fix_requires_another_reader_and_version(self):
        issue = dict(passage='120 visitors.', problem='People can return.',
                     correction='Count entries.', status='corrected')
        first = dict(self.reading, issues=[issue])
        self.record['readings'] = [first]
        with self.assertRaisesRegex(ValueError, 'new reading'):
            self.check()
        first.update(interpretation='misleading', decision='revise')
        self.record['readings'].append(self.reading)
        with self.assertRaisesRegex(ValueError, 'different draft'):
            self.check()
        first['sha256'] = fingerprint('120 visitors.')
        with self.assertRaisesRegex(ValueError, 'fresh reader'):
            self.check()
        self.reading['reader'] = 'Another reader'
        self.check()
        issue['status'] = 'open'
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            self.check()

    def test_article_release(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = sample()
            rows = [claim('example', a, dict(a, year=2025))]
            (root/'claims.json').write_text(json.dumps(rows))
            (root/'headlines.txt').write_text(rows[0]['headline'])
            (root/'article.md').write_text(ESSAY)
            files = fingerprints(root, ['article.md', 'headlines.txt'])
            review = dict(reviewed_files=files, decisions={})
            (root/'review.json').write_text(json.dumps(review))
            with self.assertRaisesRegex(ValueError, FILENAME):
                check(root, rows)
            (root/FILENAME).write_text(json.dumps({'en': self.record}))
            files.update(fingerprints(root, [FILENAME]))
            (root/'review.json').write_text(json.dumps(review))
            check(root, rows)
            (root/'article.fr.md').write_text('Une traduction.')
            with self.assertRaisesRegex(ValueError, 'edition'):
                check(root, rows)
