"""Check the complete sequence and attempted shortcuts on synthetic research."""
import importlib.util
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from check_composition import check_release_composition, run, save
from check_final_review import FILENAME
from composition import FILES
from research_integrity import SCHEMAS, TEMPLATES, digest, read
from test_final_review import PLAN, example


def sentence(**changes):
    line = dict(text='Branch A, the library with longer hours, counted 120 entries in week two.',
                subject='Branch A', purpose='Give the second count.', relationship='opening',
                inherited_information='The question about longer hours.', new_information='120 entries.',
                requires=[], kind='claim', finding_ids=['F1'], evidence_ids=['S1'],
                introductions=[dict(entity_id='A', description='the library with longer hours')],
                opens=[], resolves=[])
    return dict(line, **changes)


def approval(status):
    return dict(sha256=status['pending_sha256'], continuity='Connects the count with the question.',
                accuracy=True, clarity=True, meaning=True, word_choice=True, tone=True, rhythm=True,
                familiarity=True, redundancy=True)


@unittest.skipUnless(importlib.util.find_spec('jsonschema'), 'optional research JSON dependency')
class Composition(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        study = copytree(Path(__file__).parent / 'fixtures/research', self.root / 'research')
        self.folder = self.root / 'composition'
        self.folder.mkdir()
        self.question = read(study / 'design.json')['question']
        self.plan = dict(version=1, study_id='example', writer='Synthetic writer', manuscript='article.md',
                         title=self.question, argument='Compare door entries and distinguish people.',
                         continuity=PLAN.copy(), assumed_knowledge=[], entities=[dict(id='A', names=['Branch A'])],
                         sections=[dict(id='one', heading='Entries', purpose='Count visits.',
                                        paragraphs=[dict(id='p1', purpose='Report entries.',
                                                         bridge='Open with the measured count.'),
                                                    dict(id='p2', purpose='Explain the change.',
                                                         bridge='Compare weeks.')]),
                                   dict(id='two', heading='Limits', purpose='Interpret the count.',
                                        paragraphs=[dict(id='p3', purpose='Answer the question.',
                                                         bridge='Separate people from entries.')])])
        save(self.folder / 'narrative_plan.json', self.plan)
        self.do('init')

    def do(self, action, data=None, **kwargs):
        self.state = run(self.root, action, data, **kwargs)
        return self.state

    def fails(self, match, action, data=None, **kwargs):
        with self.assertRaisesRegex(ValueError, match):
            run(self.root, action, data, **kwargs)

    def add(self, line):
        return self.do('accept', approval(self.do('propose', line)))

    def close(self, by='Synthetic editor', **kwargs):
        self.do('review', dict(self.state['next_review'], decision='pass', by=by,
                               notes='Count and population remain distinct.', **kwargs))

    def second(self):
        return sentence(text='That was 20 more entries than Branch A counted the week before.',
                        relationship='comparison', requires=['S1'], introductions=[],
                        inherited_information='The second count.', new_information='20 additional entries.')

    def complete(self):
        self.add(sentence())
        self.close()
        self.add(self.second())
        self.close()
        self.close()
        self.add(sentence(text='A visitor can enter twice, so the counts cannot tell us how many people came.',
                          kind='context', finding_ids=[], evidence_ids=['S2'], relationship='qualification',
                          requires=['S2'], introductions=[], new_information='Repeat visits counted.',
                          resolves=[self.question]))
        self.close()
        self.close()
        self.close()
        self.article = self.root / self.plan['manuscript']
        self.article.write_text(run(self.root, 'render'), encoding='utf8')

    def reader(self, by='Synthetic reader'):
        self.close(by, retelling='Entries rose at one branch.', limits='Visitors may return.',
                   first_difficulty='I understood the unit at the end.', resolution='Keep the caveat.')
        save(self.root / FILENAME, {'en': example(self.article.read_text(), sentence()['text'],
                                                 writer=self.plan['writer'])})

    def test_independent_final_reading(self):
        self.complete()
        self.reader()
        record = read(self.root / FILENAME)
        record['en']['readings'][0]['reader'] = 'Synthetic reader'
        save(self.root / FILENAME, record)
        self.fails('fresh reader', 'check')

    def test_retains_continuity_plan(self):
        self.complete()
        self.reader()
        record = read(self.root / FILENAME)
        record['en']['plan']['finish'] = 'A different conclusion.'
        save(self.root / FILENAME, record)
        self.fails('narrative plan', 'check')

    def test_schemas(self):
        from jsonschema import Draft202012Validator
        for name in (*FILES, 'writing_workflow'):
            Draft202012Validator.check_schema(read(SCHEMAS / (name + '.schema.json')))
        self.assertEqual(read(TEMPLATES / 'sentence_register.json')['accepted'], [])

    def test_context(self):
        self.add(sentence())
        context = self.do('context')
        self.assertEqual(context['previous_sentence']['id'], 'S1')
        self.assertIn('120 entries', context['manuscript'])
        self.assertEqual(context['following_paragraph']['id'], 'p2')
        self.assertEqual(context['writing_brief']['workflow']['unit'], 'sentence')
        self.assertIn('S1', context['evidence'])
        self.assertIn('challenges', context['writing_brief'])

    def test_pending_does_not_teach(self):
        result = self.do('propose', sentence())
        self.assertEqual(result['reader_state']['introduced_entities'], [])
        self.fails('discard', 'propose', sentence())
        self.fails('current sentence', 'accept', dict(approval(result), sha256='0'*64))
        self.fails('sentence_register', 'accept', dict(approval(result), clarity=False))
        self.fails('open review', 'review', {})
        self.do('discard')
        self.fails('Propose', 'accept', approval(result))
        self.assertEqual(self.add(sentence())['reader_state']['introduced_entities'][0]['entity_id'], 'A')

    def test_multiple_sentences(self):
        self.fails('one complete', 'propose', sentence(text='One. Two.'))
        self.fails('one complete', 'propose', sentence(text='An unfinished thought'))
        self.fails('one sentence record', 'propose', [sentence()])
        self.add(sentence(text=sentence()['text']+' ([Log, 2026, p. 1](https://example.org/))'))

    def test_first_mention_and_sources(self):
        self.fails('Introduce A', 'propose', sentence(introductions=[]))
        self.fails('explanation', 'propose', sentence(introductions=[dict(entity_id='A', description='missing')]))
        self.fails('Source the context', 'propose', sentence(kind='context', finding_ids=[], evidence_ids=[]))
        self.fails('Unknown evidence', 'propose', sentence(evidence_ids=['S3']))
        self.fails('withheld', 'propose', sentence(finding_ids=['F2']))
        self.fails('supporting passage', 'propose', sentence(evidence_ids=['S2']))
        self.fails('Unrelated', 'propose', sentence(evidence_ids=['S1','S2']))

    def test_assumed_entity(self):
        self.plan['entities'][0]['assumed_reason'] = 'The trustees manage this branch.'
        save(self.folder / 'narrative_plan.json', self.plan)
        self.add(sentence(introductions=[]))

    def test_order(self):
        self.fails('context', 'propose', sentence(requires=['S2']))
        self.fails('opening', 'propose', self.second())
        self.add(sentence())
        self.fails('prior context', 'propose', dict(self.second(), requires=[]))
        self.fails('Resolve only', 'propose', dict(self.second(), resolves=['Never asked']))
        self.add(self.second())
        self.fails('preceding sentence', 'propose', self.second())

    def test_boundary(self):
        self.add(sentence())
        wrong = dict(self.state['next_review'], id='p2', by='Editor', notes='Checked boundaries.', decision='pass')
        self.fails('out-of-order', 'review', wrong)
        self.close()
        self.add(self.second())
        self.close()
        self.fails('Review or discard', 'propose', self.second())
        self.assertEqual(self.state['next_review']['scope'], 'section')

    def test_questions(self):
        self.add(sentence())
        self.close()
        self.add(self.second())
        self.close()
        self.close()
        self.add(dict(self.second(), requires=['S2']))
        self.close()
        with self.assertRaisesRegex(ValueError, 'remaining questions'):
            self.close()

    def test_review_and_text(self):
        self.complete()
        self.fails('independent reading', 'check')
        with self.assertRaisesRegex(ValueError, 'editorial_review'):
            self.close('Synthetic reader')
        for by in ('  SYNTHETIC   WRITER ', 'Synthetic editor', 'Synthetic author', 'Synthetic reviewer'):
            with self.assertRaisesRegex(ValueError, 'independent reader'):
                self.reader(by)
        self.reader()
        self.assertEqual(self.do('check')['accepted'], 3)
        self.article.write_text(self.article.read_text()+'Another claim.\n')
        self.fails('differs from accepted', 'check')

    def test_release(self):
        reviewed = {'research/design.json':'hash', 'article.md':'hash'}
        with self.assertRaisesRegex(ValueError, 'composition records'):
            check_release_composition(self.root, reviewed, [])
        self.complete()
        self.reader()
        reviewed.update({f'composition/{n}.json':'hash' for n in FILES})
        with self.assertRaisesRegex(ValueError, FILENAME):
            check_release_composition(self.root, reviewed, [])
        reviewed[FILENAME] = 'hash'
        check_release_composition(self.root, reviewed, [])
        del reviewed['article.md']
        with self.assertRaisesRegex(ValueError, 'composed manuscript'):
            check_release_composition(self.root, reviewed, [])

    def test_reopen(self):
        self.complete()
        self.reader()
        self.fails('Explain', 'reopen', 'S2')
        status = self.do('reopen','S2',reason='Correct the comparison.')
        self.assertEqual(status['accepted'],1)
        self.assertEqual(status['paragraph']['id'],'p2')
        self.assertEqual(status['reader_state']['open_questions'],[self.question])
        self.assertEqual(len(read(self.folder/'editorial_review.json')['reviews']),1)
        archive = read(Path(status['archive']))
        self.assertEqual(len(archive['sentences']),2)
        self.assertEqual(read(self.folder/'sentence_register.json')['revisions'][0]['archive_sha256'],
                         digest(archive))
        self.fails('Finish the composition', 'check')
        self.add(self.second())

    def test_edit_after_acceptance(self):
        self.add(sentence())
        file = self.folder / 'sentence_register.json'
        data = read(file)
        data['accepted'][0]['sentence']['text'] = 'The figures changed.'
        save(file,data)
        self.fails('Stale sentence', 'context')
        self.do('reopen','S1',reason='Rebuild the text.')
        self.add(sentence())

    def test_changed_input(self):
        self.add(sentence())
        file = self.root / 'research/evidence.json'
        data = read(file)
        data['records'][0]['locator'] = 'Row B'
        save(file, data)
        self.fails('Stale sentence', 'context')

    def test_reader_state_mismatch(self):
        self.add(sentence())
        file = self.folder / 'reader_state.json'
        data = read(file)
        data['knowledge'] = []
        save(file, data)
        self.fails('Reader state differs', 'context')

    def test_forms_leave_reviews_blank(self):
        line = self.state['forms']['propose']
        self.assertEqual(line.keys(), sentence().keys())
        pending = self.do('propose', sentence())
        self.assertIsNone(pending['forms']['accept']['accuracy'])
        self.fails('sentence_register', 'accept', pending['forms']['accept'])
        status = self.do('accept', approval(pending))
        self.assertEqual(status['forms']['propose']['requires'], ['S1'])
        self.assertEqual(status['forms']['review']['decision'], '')

    def test_changed_archive(self):
        self.add(sentence())
        status = self.do('reopen', 'S1', reason='Revise opening.')
        archive = Path(status['archive'])
        data = read(archive)
        data['sentences'] = []
        save(archive, data)
        self.fails('history changed', 'context')

    def test_article_title_and_presentation(self):
        self.plan['sections'][0]['paragraphs'][0].update(topic='Visits', bullet=True,
                                                          before=['| Week |', '| --- |', '| 2 |'])
        save(self.folder / 'narrative_plan.json', self.plan)
        self.add(sentence())
        self.assertIn('### Visits\n\n| Week |\n| --- |\n| 2 |\n\n- Branch A', self.do('render'))

    def test_cannot_bypass_register(self):
        self.plan['sections'][0]['paragraphs'][0].update(before=['Here is unreviewed prose.'])
        save(self.folder / 'narrative_plan.json', self.plan)
        self.fails('Markdown images', 'context')

    def test_name_prompt_before_acceptance(self):
        self.plan['entities'] = []
        save(self.folder / 'narrative_plan.json', self.plan)
        status = self.do('propose', sentence(introductions=[]))
        self.assertTrue(any('Branch' in warning for warning in status['warnings']))

    def test_continuity_warning_before_acceptance(self):
        self.add(sentence())
        status = self.do('propose', dict(self.second(), text='The comparison warrants caution.'))
        self.assertTrue(any('previous sentence' in warning for warning in status['warnings']))
