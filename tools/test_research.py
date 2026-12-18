import importlib.util
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from check_research import EXTRA, NAMES, SCHEMAS, TEMPLATES, check, check_release_files, read


@unittest.skipUnless(importlib.util.find_spec('jsonschema'), 'optional research JSON dependency')
class Research(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = copytree(Path(__file__).parent / 'fixtures/research', self.root / 'research')

    def edit(self, name, change):
        file = self.path / (name + '.json')
        data = read(file)
        change(data)
        file.write_text(json.dumps(data), encoding='utf8')

    def reject(self, name, change, expected):
        self.edit(name, change)
        with self.assertRaisesRegex(ValueError, expected):
            check(self.path)

    def test_schemas_and_example(self):
        from jsonschema import Draft202012Validator
        for n in (*NAMES, *EXTRA, 'writing'):
            Draft202012Validator.check_schema(read(SCHEMAS / f'{n}.schema.json'))
        self.assertEqual(check(self.path)['withheld'], ['F2'])

    def test_blank_starters(self):
        def blank(value):
            if isinstance(value, dict):
                return all(blank(v) for k, v in value.items() if k != 'version')
            if isinstance(value, list):
                return all(blank(v) for v in value)
            return value == ''

        for name in (*NAMES, *EXTRA):
            self.assertTrue(blank(read(TEMPLATES / f'{name}.json')), name)
        with self.assertRaisesRegex(ValueError, 'design.json'):
            check(TEMPLATES, plan_only=True)

    def test_same_guidance_different_studies(self):
        first = check(self.path, brief=True)
        self.assertIsNone(first['study']['motivation'])
        self.assertEqual([f['id'] for f in first['findings']], ['F1'])
        self.assertEqual(first['withheld_ids'], ['F2'])
        self.assertNotIn('Longer hours caused', json.dumps(first))
        other = dict(study_id='rainfall', question='What does the observation network cover?',
                     audience='Station operators', purpose='exploration',
                     motivation='Understand which dates and places have reliable measurements.')
        folder = self.root / 'second-study'
        folder.mkdir()
        plan = read(TEMPLATES / 'design.json')
        plan.update(other, planned_on='2026-01-10', prior_knowledge='Coverage unknown.',
                    method='Count readings by station and month.',
                    robustness='Repeat for stations with complete records.',
                    independent_check='Compare with the station inventory.')
        plan['scope'].update(population='Stations', geography='Region A', period='2025',
                             unit='Station month', inclusion='Open stations',
                             exclusion='Test stations', missing_data='Mark gaps as unknown.')
        plan['tests'][0].update(id='T1', proposition='Which months have readings?',
                                alternative='Readings may be duplicates.',
                                distinguishing_evidence='Unique timestamps.',
                                withhold_if='The station IDs are missing.')
        (folder / 'design.json').write_text(json.dumps(plan), encoding='utf8')
        second = check(folder, brief=True, plan_only=True)
        for key, value in other.items():
            self.assertEqual(second['study'][key], value)
        self.assertEqual(first['guidance'], second['guidance'])
        self.assertNotIn('findings', second)
        self.assertNotIn(first['study']['question'], json.dumps(second))
        self.assertNotIn(first['study']['audience'], json.dumps(second))
        self.assertNotIn('library', json.dumps(second).lower())
        self.assertEqual(first, check(self.path, brief=True))

    def test_empty_motivation(self):
        self.reject('design', lambda d: d.update(motivation='  '), 'motivation')

    def test_brief_respects_decisions(self):
        self.edit('findings', lambda d: d['findings'][0].update(verdict='qualified'))
        self.assertEqual(check(self.path, brief=True, draft=True)['findings'][0]['verdict'], 'qualified')
        self.edit('findings', lambda d: d['key_findings'].append('F2'))
        with self.assertRaisesRegex(ValueError, 'withheld'):
            check(self.path, brief=True)

    def test_plan_before_data(self):
        (self.path / 'evidence.json').unlink()
        self.assertEqual(check(self.path, plan_only=True)['tests'], 2)
        with self.assertRaises(FileNotFoundError):
            check(self.path)

    def test_invalid_date(self):
        self.reject('design', lambda d: d.update(planned_on='2026-02-30'), 'planned_on')

    def test_backdated_change(self):
        self.reject('design', lambda d: d['amendments'].append(
            dict(date='2025-01-01', reason='Earlier scope', change='Revised period')), 'Amendments')

    def test_missing_rule(self):
        self.reject('design', lambda d: d['tests'][0].pop('withhold_if'), 'withhold_if')

    def test_study(self):
        self.reject('evidence', lambda d: d.update(study_id='another'), 'Different study')

    def test_duplicate_source(self):
        self.reject('evidence', lambda d: d['records'][0].update(id='S2'), 'Duplicate')

    def test_duplicate_key(self):
        (self.path / 'design.json').write_text('{"id":1,"id":2}', encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            check(self.path)

    def test_missing_decision(self):
        self.reject('findings', lambda d: d['findings'].pop(), 'one decision')

    def test_missing_evidence(self):
        self.reject('findings', lambda d: d['findings'][0].update(supporting=['S5']), 'missing')

    def test_conflicting(self):
        self.reject('findings', lambda d: d['findings'][0].update(contrary=['S1']), 'conflicting')

    def test_unused_source(self):
        self.reject('findings', lambda d: d['findings'][1].update(contrary=[]), 'Unused')

    def test_unsupported(self):
        self.reject('findings', lambda d: d['findings'][0].update(supporting=[]), 'lacks supporting')

    def test_withheld(self):
        self.reject('findings', lambda d: d['conclusion'].append('F2'), 'withheld')

    def test_wrong_design(self):
        self.reject('findings', lambda d: d['findings'][0].update(
            inference='causal effect', counterfactual='Matched branches'), 'causal design')

    def test_counterfactual(self):
        self.edit('design', lambda d: d.update(purpose='causal inference'))
        self.reject('findings', lambda d: d['findings'][0].update(inference='causal effect'),
                    'counterfactual')

    def test_numeric_claim(self):
        self.edit('findings', lambda d: d['findings'][0].update(claim_ids=['C1']))
        with self.assertRaisesRegex(ValueError, 'numerical'):
            check(self.path)
        check(self.path, draft=True, claims=[{'id': 'C1'}])

    def test_release_coverage(self):
        with self.assertRaisesRegex(ValueError, 'reviewed_files'):
            check_release_files(self.root, {}, [])
        check_release_files(self.root, {f'research/{n}.json': 'hash' for n in (*NAMES, *EXTRA)}, [])
