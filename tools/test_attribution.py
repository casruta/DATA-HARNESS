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

    def test_draft_command(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'draft.md'
            command = [sys.executable, '-B', str(Path(__file__).with_name('check_readability.py')),
                       '--check-attribution', str(path)]
            path.write_text(OPENING, encoding='utf8')
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn(f'{path}:1: {QUESTION} {OPENING}', result.stdout)
            path.write_text('The Prince Edward County Field Naturalists appealed.', encoding='utf8')
            subprocess.run(command, check=True)
