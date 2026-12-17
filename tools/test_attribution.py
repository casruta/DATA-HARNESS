from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_readability import analyze, attribution_flags


QUESTION = 'A group of who, or a group of what?'
OPENING = ('I found the clearest evidence that a group stopped a proposal '
           'at Ostrander Point, Clyde River and Kincardine.')


class Attribution(unittest.TestCase):
    def test_responsibility_paragraph(self):
        last = ('Elsewhere, a group could influence a ruling while the final '
                'decision rested with someone else.')
        text = (f'## Responsibility for the 14 outcomes\n\n**{OPENING}** '
                'Two appeals ended in orders cancelling approvals. '
                f'At Kincardine, the developer honoured a community vote. {last}')
        self.assertEqual([f for f in analyze(text)['flags'] if f['issue'] == QUESTION],
                         [dict(line=3, issue=QUESTION, text=s) for s in (OPENING, last)])

    def test_labels_and_wrapped_claims(self):
        for text in ['### A group won', '| Project | Three groups won a hearing. |',
                     '![A group stopped the proposal](plot.png)',
                     '**Figure 1.** A local group appealed.',
                     '- At Energy East, three [organizations](source) won a hearing.',
                     'A\n**group** of residents opposed construction.',
                     'The court heard [a group](source).']:
            with self.subTest(text=text):
                self.assertEqual([f['issue'] for f in attribution_flags(text)], [QUESTION])

    def test_french(self):
        for text in ['Un groupe a contesté le permis.', 'Trois organismes ont fait appel.']:
            self.assertEqual([f['issue'] for f in attribution_flags(text)],
                             ['Un groupe de qui ou de quoi ?'])

    def test_named_actor_measurements_and_quoted_material(self):
        text = """The Prince Edward County Field Naturalists appealed. The group won.
A group called River Watch filed a brief. I compared a group of 30 respondents.
The study found an association between temperature and rainfall.
“A group appealed. A group won.” « Un groupe a gagné. » "A group appealed."
> A group appealed.
`A group appealed.`
~~~
A group appealed.
~~~
```
A group appealed.
```
"""
        self.assertEqual(list(attribution_flags(text)), [])

    def test_excerpt_preserves_quotation(self):
        text = '“They won.” A group filed an appeal.'
        self.assertEqual(list(attribution_flags(text))[0]['text'], text)

    def test_decision_makers_in_english_and_french(self):
        for opening, prompt in [
            ('I identified 14 proposals that stopped between November 2015 and December 2026.',
             'Who made the decision?'),
            ('I found that three applications were rejected.', 'Who made the decision?'),
            ('J’ai recensé 14 projets qui ont pris fin entre novembre 2015 et décembre 2026.',
             'Qui a pris la décision ?'),
            ("J'ai relevé deux demandes qui ont été refusées.", 'Qui a pris la décision ?'),
        ]:
            with self.subTest(opening=opening):
                flag, = attribution_flags(f'## Abstract\n\n**{opening}** Ministers refused six.')
                self.assertEqual((flag['line'], flag['text']), (3, opening))
                self.assertIn(prompt, flag['issue'])

    def test_methods_direct_findings_and_quotations(self):
        for text in ('I examined 17 disputes. I counted each project once.',
                     'I identified 14 proposals for further study.',
                     'I found no evidence that protesters caused the withdrawal.',
                     'Ministers refused six proposals. Developers withdrew five.',
                     'J’ai recensé dix projets pour mon analyse.',
                     'Les promoteurs ont retiré leurs demandes.',
                     '“I found three projects that stopped.”'):
            self.assertEqual(list(attribution_flags(text)), [], text)

    def test_draft_command(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'draft.md'
            command = [sys.executable, '-B', str(Path(__file__).with_name('check_readability.py')),
                       '--check-attribution', str(path)]
            path.write_text(OPENING, encoding='utf8')
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn(f'{path}:1: {QUESTION} {OPENING}', result.stdout)
            path.write_text('I identified 14 proposals that stopped.', encoding='utf8')
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Who made the decision?', result.stdout)
            self.assertNotIn(QUESTION, result.stdout)
            path.write_text('The Prince Edward County Field Naturalists appealed.', encoding='utf8')
            subprocess.run(command, check=True)
