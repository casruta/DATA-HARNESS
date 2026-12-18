import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_ai_writing import passages, review
from style_profile import build
from writing_style import sentences


def sample(topic, copies=4):
    line = f'I counted the {topic} requests in the first year and published the results.'
    return '\n\n'.join(' '.join([line] * copies) for _ in range(5))


def rules(text, lang='en'):
    return {prompt['rule']: prompt['lines'] for prompt in review(text, lang)['flags']}


class WritingStyle(unittest.TestCase):
    def test_transitions_localized_in_both_languages(self):
        for lang, draft in [
            ('en', 'Furthermore, expenses fell.\n\nMoreover, prices rose.\n\nIn addition, grants expired.'),
            ('fr', 'De plus, les dépenses ont baissé.\n\nEn outre, le prix a monté.\n\nPar ailleurs, le site a fermé.'),
        ]:
            self.assertEqual(rules(draft, lang)['generic_transitions'], [1, 3, 5])
            self.assertNotIn('generic_transitions', rules(draft.splitlines()[0], lang))

    def test_repeated_opening_within_one_paragraph(self):
        self.assertEqual(rules('The council rejected the fee. The council rejected the route. '
                               'The council rejected the plan.')['sentence_opening'], [1])

    def test_parallel_sentences_and_repeated_contrasts(self):
        self.assertEqual(rules('I checked the decision. I counted the cases. I examined the reasons.')['sentence_pattern'], [1])
        self.assertIn('sentence_pattern', rules('J’ai examiné les comptes. J’ai lu le bilan. J’ai vérifié les chiffres.', 'fr'))
        for lang, sentence in [('en', 'Not only a cost but also a risk. '),
                               ('fr', 'Non seulement un coût mais aussi un risque. ')]:
            self.assertIn('balanced_constructions', rules(sentence * 3, lang))

    def test_evidence_prompts_preserve_sources(self):
        for lang, sentence in [('en', 'These findings underscore a challenge.'),
                               ('fr', 'Ces résultats soulignent un problème.')]:
            self.assertIn('abstract_claim', rules(sentence, lang))
            for suffix in (' [Paper](source)', '\n[Data][identifier]', ' 27%'):
                self.assertNotIn('abstract_claim', rules(sentence + suffix, lang))
            self.assertIn('abstract_claim', rules(sentence + '\n\nSee [data](a).', lang))
        self.assertNotIn('abstract_claim', rules('The data cannot prove the appeal caused the decision.'))

    def test_rhythm_and_recurrence(self):
        steady = 'I counted the appeals in the next calendar year. '
        self.assertIn('sentence_rhythm', rules(steady * 5))
        self.assertNotIn('sentence_rhythm', rules(steady * 4))
        self.assertIn('paragraph_rhythm', rules(sample('nearby')))
        text = '\n\n'.join(name + ' recorded the same changes in the next calendar year.' for name in ('Anne', 'Bob', 'Clara'))
        self.assertEqual(rules(text)['recurring_phrase'], [1, 3, 5])
        names = 'I spoke with the Prince Edward County Field Naturalists in Ontario.\n\n' * 3
        self.assertNotIn('recurring_phrase', rules(names))

    def test_omissions_and_sentences(self):
        self.assertEqual(len(list(sentences('Dr. Roy found a 3.2% decline. Was it significant?'))), 2)
        text = '> This highlights a risk.\n\n“Moreover, this proves it.”\n\n## Disclosures\n\nThis proves it.'
        result = review(text, 'en')
        self.assertEqual(result['style']['words'], 0)
        self.assertEqual(result['flags'], [])
        self.assertNotIn('vocabulary_50_pct', review('Three words here.', 'en')['style']['metrics'])

    def test_profile_is_optional_and_anonymous(self):
        refs = [sample(name) for name in ('orchard', 'garden', 'river')]
        profile = build(refs, 'en', passages)
        self.assertNotIn('orchard', json.dumps(profile))
        self.assertEqual(review(refs[0], 'en')['profile']['status'], 'no_profile')
        self.assertEqual(review(refs[0], 'en', profile=profile)['profile']['status'], 'reference_sample')
        self.assertEqual(review('Short.', 'en', profile=profile)['profile']['status'], 'too_short')
        comparison = review(sample('shore', 8), 'en', profile=profile)['profile']
        self.assertTrue(comparison['comparisons']['words_per_paragraph']['review'])
        self.assertFalse(comparison['comparisons']['words_per_sentence']['review'])
        with self.assertRaisesRegex(ValueError, 'language'):
            review(refs[0], 'fr', profile=profile)
        next(iter(profile['references'].values()))['first_person_pct'] = float('nan')
        with self.assertRaisesRegex(ValueError, 'metric'):
            review(refs[0], 'en', profile=profile)

    def test_profile_rejects_unusable_references(self):
        a, b = sample('west'), sample('east')
        for bad in ([a, b], [a, b, '# Duplicate\n\n' + a], [a, b, 'Short text.'],
                    ['---\nauthorship: ai-assisted\n---\n' + sample('south'), a, b]):
            with self.assertRaises(ValueError):
                build(bad, 'en', passages)

    def test_profile_cli_needs_confirmation_and_protects_existing_files(self):
        with TemporaryDirectory() as folder:
            files = []
            for name in ('first', 'second', 'third'):
                path = Path(folder) / name
                path.write_text(sample(name), encoding='utf8')
                files.append(str(path))
            output = Path(folder) / 'private' / 'en.json'
            cmd = [sys.executable, '-B', str(Path(__file__).with_name('build_style_profile.py')),
                   '--language', 'en', '--output', str(output), *files]
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertFalse(output.exists())
            cmd.append('--confirm-independent')
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(len(json.loads(output.read_text())['references']), 3)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


class PangramImport(unittest.TestCase):
    draft = '## Titre\n\nÉté à Québec.\n\nUne phrase.'
    response = dict(stage='STAGE_SUCCESS', version='4.1', text='Été à Québec. Une phrase.',
                    windows=[dict(start_index=0, end_index=13, text='Été à Québec.',
                                  label='Human Written', confidence='High'),
                             dict(start_index=6, end_index=25, text='Québec. Une phrase.',
                                  label='AI-Assisted', confidence='Low')])

    def test_overlap_and_normalized_whitespace(self):
        output = review(self.draft, 'fr', pangram=self.response)
        self.assertEqual([w['lines'] for w in output['pangram']['windows']], [[3], [3, 5]])
        self.assertNotIn('Québec', json.dumps(output, ensure_ascii=False))

    def test_reject_stale_failed_or_invalid(self):
        window = self.response['windows'][0]
        for invalid in [dict(stage='STAGE_FAILED'), dict(text='Revised.'), dict(windows=[]),
                        dict(windows=[window | dict(end_index=80)]),
                        dict(windows=[window | dict(label='private content')])]:
            with self.assertRaises(ValueError):
                review(self.draft, 'fr', pangram=self.response | invalid)

    def test_cli_export_then_import(self):
        with TemporaryDirectory() as folder:
            draft = Path(folder) / 'draft.txt'
            result = Path(folder) / 'response.json'
            cmd = [sys.executable, '-B', str(Path(__file__).with_name('check_ai_writing.py')),
                   '--language', 'fr', '--json', '-']
            out = subprocess.check_output(cmd + ['--export-prose', str(draft)], input=self.draft.encode())
            self.assertEqual(draft.read_text(), 'Été à Québec.\n\nUne phrase.')
            self.assertNotIn('phrase.', out.decode())
            result.write_text(json.dumps(self.response))
            out = subprocess.check_output(cmd + ['--pangram-result', str(result)], input=self.draft.encode())
            self.assertEqual(json.loads(out)['pangram']['status'], 'imported')
