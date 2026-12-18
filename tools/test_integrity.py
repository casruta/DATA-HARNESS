"""Exercise full research checks against isolated copies of the synthetic study."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from check_claims import claim
from check_release import check as release, fingerprints
from check_research import EXTRA, NAMES, check, read
from test_statistics import sample


@unittest.skipUnless(importlib.util.find_spec('jsonschema'), 'optional research JSON dependency')
class Integrity(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.study = copytree(Path(__file__).parent / 'fixtures/research', self.root / 'research')

    def edit(self, name, modify):
        path = self.study / (name + '.json')
        data = read(path)
        modify(data)
        path.write_text(json.dumps(data), encoding='utf8')

    def fails(self, pattern, **kwargs):
        with self.assertRaisesRegex(ValueError, pattern):
            check(self.study, **kwargs)

    def test_packet_without_results(self):
        for name in ('findings', 'challenge', 'robustness', 'review'):
            (self.study / (name + '.json')).unlink()
        packet = check(self.study, packet=True)
        self.assertEqual(len(packet['sources']), 2)
        self.assertEqual(len(packet['documents']), 1)
        self.assertNotIn('verdict', json.dumps(packet))
        self.assertNotIn('proposition', json.dumps(packet))

    def test_withheld_reason_and_evidence_preserved(self):
        brief = check(self.study, brief=True)
        self.assertEqual(brief['limitations'][0]['contrary'], ['S2'])
        self.assertNotIn('statement', brief['limitations'][0])
        self.assertEqual(brief['documents'], 1)
        self.assertEqual(brief['origins'], 1)
        self.assertEqual(len(brief['challenges']), 2)
        self.assertEqual(len(brief['sensitivity']), 2)

    def test_invented_independence(self):
        self.edit('evidence', lambda d: d['records'][1].update(origin_id='other'))
        self.fails('one document')

    def test_wrong_hash(self):
        self.edit('evidence', lambda d: d['records'][0].update(sha256='0'*64))
        self.fails('inventory')

    def test_edited_source(self):
        (self.study / 'log.txt').write_text('Changed source', encoding='utf8')
        self.fails('Changed research file')

    def test_excerpt_not_in_record(self):
        self.edit('evidence', lambda d: d['records'][0].update(excerpt='It fell by 30%.'))
        self.fails('excerpt missing', preflight=True)

    def test_excerpt_from_different_row(self):
        self.edit('evidence', lambda d: d['records'][0].update(excerpt=d['records'][1]['excerpt']))
        self.fails('inputs changed')

    def test_outside_study(self):
        self.edit('provenance', lambda d: d['original_plan'].update(path='../design.json'))
        self.fails('Invalid research file')

    def test_swapped_citations(self):
        def swap(d):
            a, b = d['findings']
            a['supporting'], b['contrary'] = b['contrary'], a['supporting']
        self.edit('findings', swap)
        self.fails('challenged links', preflight=True)

    def test_reuse_withheld_text(self):
        self.edit('findings', lambda d: d['findings'][0].update(statement=d['findings'][1]['statement']))
        self.fails('withheld statement', preflight=True)

    def test_edited_claim_after_review(self):
        self.edit('findings', lambda d: d['findings'][0].update(statement='Entries rose by 100.'))
        self.fails('inputs changed')

    def test_changed_design(self):
        self.edit('design', lambda d: d.update(purpose='exploration'))
        self.fails('without an amendment')

    def test_dropped_question_and_records(self):
        self.edit('design', lambda d: d['tests'].pop())
        self.edit('findings', lambda d: d['findings'].pop())
        self.edit('evidence', lambda d: d['records'].pop())
        self.fails('Retain original tests')

    def test_dated_amendment(self):
        self.edit('design', lambda d: d.update(purpose='exploration', amendments=[
            dict(date='2026-01-11', reason='Coverage gap', change='Narrowed scope', effect='Exploratory only')]))
        check(self.study, preflight=True)
        self.fails('inputs changed')

    def test_previous_study(self):
        old = copytree(self.study, self.root / 'old')
        self.edit('findings', lambda d: d['findings'][0].update(statement='20 additional entries.'))
        self.fails('previous findings', previous=old, preflight=True)
        previous = self.study / 'previous.json'
        previous.write_bytes((old / 'findings.json').read_bytes())
        ref = dict(path='previous.json', sha256=sha256(previous.read_bytes()).hexdigest())
        self.edit('provenance', lambda d: d['history'].append(
            dict(previous_findings=ref, reason='Clarify phrasing', effect='No change in count')))
        check(self.study, previous=old, preflight=True)

    def test_unperformed_work(self):
        self.edit('design', lambda d: d.update(robustness='Not run', independent_check='Not done'))
        self.fails('Incomplete research')

    def test_coverage(self):
        self.edit('discovery', lambda d: d['searches'][0].update(included=['S1']))
        self.fails('Screening')

    def test_challenge_search(self):
        self.edit('challenge', lambda d: d['challenges'][0].update(contrary_searches=['missing']))
        self.fails('unknown search')

    def test_missing_sensitivity(self):
        self.edit('robustness', lambda d: d['checks'].pop())
        self.fails('Robustness coverage')

    def test_unreported_reversal(self):
        self.edit('robustness', lambda d: d['checks'][0].update(
            estimates=dict(primary=2, alternative=-1, unit='entries', material_change=1)))
        self.fails('sign reversal')
        self.edit('robustness', lambda d: d['checks'][0].update(impact='reversal'))
        self.fails('unstable result')

    def test_material_change(self):
        self.edit('robustness', lambda d: d['checks'][0].update(
            estimates=dict(primary=2, alternative=4, unit='entries', material_change=1)))
        self.fails('material change')

    def test_insufficient_claim(self):
        self.edit('findings', lambda d: d['findings'][0].update(rating='insufficient'))
        self.fails('must be withheld')

    def test_strengthened_inference(self):
        self.edit('findings', lambda d: d['findings'][0].update(inference='contribution'))
        self.fails('mechanism')

    def test_independence(self):
        self.edit('review', lambda d: d.update(verifier=' Synthetic  AUTHOR '))
        self.fails('Independent verifier')

    def test_unresolved(self):
        self.edit('review', lambda d: d['results'][0].update(resolution='pending'))
        self.fails('Incomplete research')

    def test_causal_review_requires_more_checks(self):
        self.edit('design', lambda d: d.update(purpose='causal inference', amendments=[
            dict(date='2026-01-11', reason='Assess a causal claim', change='Review confounding',
                 effect='Run an additional sensitivity check.')]))
        self.fails('2 distinct')
        self.edit('robustness', lambda d: d['checks'].append(
            dict(d['checks'][0], variation='Exclude staff', alternative='No staff counted.')))
        signature = check(self.study, preflight=True)['inputs_sha256']
        self.edit('review', lambda d: d.update(inputs_sha256=signature))
        self.fails('distinct verifier')
        self.edit('review', lambda d: d.update(critic='Synthetic critic'))
        check(self.study)

    def test_no_downgrade(self):
        (self.study / 'review.json').unlink()
        self.assertEqual(check(self.study, draft=True)['status'], 'draft only')
        self.assertEqual(check(self.study, preflight=True)['status'], 'awaiting review')
        with self.assertRaises(FileNotFoundError):
            check(self.study)

    def test_unreviewed_claims(self):
        claims = [dict(id='C1', start=100, end=120, difference=20, percent=20)]
        self.fails('Unreviewed numerical claims', preflight=True, claims=claims)
        self.edit('findings', lambda d: d['findings'][1].update(claim_ids=['C1']))
        self.fails('Unreviewed numerical claims', preflight=True, claims=claims)

    def test_replication_and_release(self):
        a = dict(sample(), metric='entries', geography='A', unit='entries',
                 denominator='none', value=100, source='S1')
        claims = [claim('C1', a, dict(a, year=2020, value=120))]
        self.edit('findings', lambda d: d['findings'][0].update(claim_ids=['C1']))
        sig = check(self.study, preflight=True, claims=claims)['inputs_sha256']
        self.edit('review', lambda d: d.update(inputs_sha256=sig))
        self.fails('replication coverage', claims=claims)
        self.edit('review', lambda d: d['results'][0]['comparisons'].append(
            dict(claim_id='C1', start=100, end=115)))
        self.fails('replication disagrees', claims=claims)
        self.edit('review', lambda d: d['results'][0]['comparisons'][0].update(end=120))
        (self.root / 'claims.json').write_text(json.dumps(claims), encoding='utf8')
        (self.root / 'headlines.txt').write_text(claims[0]['headline'], encoding='utf8')
        paths = ['headlines.txt'] + [f'research/{n}.json' for n in (*NAMES, *EXTRA)]
        review = dict(reviewed_files=fingerprints(self.root, paths), decisions={})
        (self.root / 'review.json').write_text(json.dumps(review), encoding='utf8')
        release(self.root, claims)
        self.edit('review', lambda d: d.update(critic='Changed name'))
        with self.assertRaisesRegex(ValueError, 'Reviewed files changed'):
            release(self.root, claims)

    def test_temperature(self):
        for unit in ('°C', '℃', 'degrees Celsius', '°F'):
            a = dict(sample(), unit=unit, metric='temperature', denominator='none', value=5)
            with self.subTest(unit=unit), self.assertRaisesRegex(ValueError, 'absolute differences'):
                claim('temp', a, dict(a, year=2020, value=6))
