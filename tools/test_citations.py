import unittest
from check_citations import render, verify_citations


class CitationTest(unittest.TestCase):
    def setUp(self):
        self.row = dict(publisher='Agency', title='Report', label='Agency, 2024',
                        locator='printed p. 7 (PDF p. 12)', excerpt='evidence',
                        sha256='a'*64, url='https://example.org/a(2).pdf')
        self.rows = {'a':self.row}

    def test_numbers(self):
        self.assertEqual(render('{{a}}', self.rows),
                         '([Agency, 2024, p. 7](https://example.org/a%282%29.pdf#page=12))')
        self.row.update(pin='para. 21')
        with self.assertRaises(ValueError):
            render('{{a}}', self.rows)

    def test_integrity(self):
        for marker in ('{{a,a}}','{{no}}','{{a, }}'):
            with self.assertRaises(ValueError):
                render(marker, self.rows)
        self.row.update(excerpt='')
        with self.assertRaises(ValueError):
            render('{{a}}', self.rows)

    def test_edition(self):
        templates = dict(en='Here {{a}}', fr='Ici {{a}}')
        drafts = {lang:render(text,self.rows) for lang,text in templates.items()}
        registers = dict.fromkeys(templates, self.rows)
        verify_citations(templates, registers, drafts)
        drafts['fr'] = drafts['fr'].replace('p. 7','p. 12')
        with self.assertRaises(ValueError):
            verify_citations(templates, registers, drafts)
        templates['fr'] = '\nIci {{a}}'
        drafts['fr'] = render(templates['fr'],self.rows)
        with self.assertRaises(ValueError):
            verify_citations(templates, registers, drafts)

class NarrativeTest(unittest.TestCase):
    def test_structure(self):
        from check_structure import validate_narrative
        good = '# Q?\n## Introduction\nWhy?\n## Who?\nEvidence.\n## Conclusion\nAnswer.'
        validate_narrative(good)
        for text in (good.replace('Who?', 'Abstract'), good.replace('Evidence.', ''),
                     good.replace('Conclusion','Results'),good.replace('Evidence.','![Chart](pic)')):
            with self.assertRaises(ValueError):
                validate_narrative(text)

    def test_citation_is_not_a_sentence_fragment(self):
        from check_readability import prose
        text = ('[Readers](page) voted. ([Town, 2021, p. 11](https://example.org/) · '
                '[Mayor, 2022](https://example.org/new))\n\n<details>\n<summary>Record</summary>\n\n'
                '*I checked the vote. [Details](page)*\n\n</details>')
        self.assertEqual(list(prose(text)), [(1, 'Readers voted.'), (6, 'I checked the vote.')])
