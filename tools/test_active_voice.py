from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_readability import active_voice_flags, analyze


class ActiveVoice(unittest.TestCase):
    def test_actions_in_prose_and_labels(self):
        for line in ('The approval was overturned by the court.',
                     'The decision has been made.',
                     'Some periods can be excluded.',
                     '**The review was**\n[restarted](source).',
                     '## How the grants were calculated',
                     '| Application | The permit was not issued. |',
                     '![The data were collected in June.](plot.png)'):
            with self.subTest(line=line):
                flag, = active_voice_flags('Intro.\n\n' + line)
                self.assertEqual(flag['line'], 3)
                self.assertIn('Who did what?', flag['issue'])
                self.assertIn(flag, analyze('Intro.\n\n' + line)['flags'])

    def test_french(self):
        for line in ('Les demandes ont été refusées.', 'Le rapport sera publié.',
                     'La décision a été prise en juin.', 'Certaines périodes peuvent être exclues.'):
            with self.subTest(line=line):
                flag, = active_voice_flags(line)
                self.assertIn('Qui a fait quoi', flag['issue'])

    def test_active_verbs_names_states_and_quotations(self):
        text = """I compared both years. Spending fell. The estimate was lower.
The court overturned the permit. Oléoduc Énergie Est Ltée a déposé la demande.
La proportion est passée de 26 % à 49 %. Les membres se sont récusés.
Le projet est entré en service. La Nation s’est opposée à la demande.
“The permit was cancelled.” « Le permis a été annulé. »
> The report was published.

`The permit was cancelled.`
~~~
The court was asked.
~~~
"""
        self.assertEqual(list(active_voice_flags(text)), [])

    def test_voice_review_is_advisory_and_keeps_group_check(self):
        with TemporaryDirectory() as tmp:
            report = Path(tmp) / 'draft.md'
            command = [sys.executable, '-B', str(Path(__file__).with_name('check_readability.py')),
                       '--check-active-voice', '--check-attribution', str(report)]
            for actor, code in [('the tribunal', 0), ('a group', 1)]:
                report.write_text(f'The review was requested by {actor}.', encoding='utf8')
                result = subprocess.run(command, text=True, capture_output=True)
                self.assertEqual(result.returncode, code)
                self.assertIn('Who did what?', result.stdout)
                self.assertEqual('A group of who' in result.stdout, bool(code))
