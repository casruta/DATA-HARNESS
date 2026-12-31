import csv
import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

import dataset
from check_sources import check as check_register
from dataset import DataError, clean, download, explain, load, parse_number, read_json, register

DATA = '''"REF_DATE","GEO","UOM","SCALAR_FACTOR","COORDINATE","VALUE","STATUS"
"2021","Alberta","Persons","units","1.10","4,000",""
"2022","Alberta","Persons","units","1.10","4,500","r"
"2023","Alberta","Persons","units","1.10","","x"
"2021","Canada","Persons","units","1.1","38000",""
"2022","Canada","Persons","units","1.1","38000",""
'''
METADATA = '''Cube Title,Product Id
"Population estimates",17100005

Symbol Legend
Description,Symbol
"suppressed to meet confidentiality",x
revised,r

Note ID,Note
1,"Estimates are for July 1."
2,"The category "Men+", which includes boys, has
no break. See <a href="https://www.statcan.gc.ca/x">the guide</a>."

"Correction ID","Correction Date","Correction Note"
'''


class Response(io.BytesIO):
    def __init__(self, data, url, headers=()):
        super().__init__(data)
        self.url, self.headers = url, Message()
        for name, value in dict(headers).items():
            self.headers[name] = value

    def geturl(self):
        return self.url


def statcan_zip():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr('17100005.csv', '\ufeff' + DATA)
        archive.writestr('17100005_MetaData.csv', METADATA)
    return buffer.getvalue()


class DatasetTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def fetch(self, data, source='https://open.alberta.ca/table.csv', final=None, headers=()):
        with patch.object(dataset, 'open_url', lambda url: Response(data, final or url, headers)):
            return download(source, self.root / 'evidence/raw')

    def clean_text(self, text, name='in.csv', **options):
        source = self.root / name
        source.write_bytes(text if isinstance(text, bytes) else text.encode())
        log = clean(source, self.root / 'clean', **options)
        with (self.root / 'clean/data.csv').open(encoding='utf-8', newline='') as stream:
            return log, list(csv.DictReader(stream))


class DownloadTests(DatasetTests):
    def test_keeps_original_and_records_origin(self):
        folder, state = self.fetch(b'a,b\n1,2\n')
        record = read_json(folder / 'download.json')
        self.assertEqual((state, (folder / 'table.csv').read_bytes()), ('new', b'a,b\n1,2\n'))
        self.assertEqual(record['url'], 'https://open.alberta.ca/table.csv')

    def test_revision_is_saved_beside_the_earlier_copy(self):
        first, _ = self.fetch(b'a\n1\n')
        self.assertEqual(self.fetch(b'a\n1\n'), (first, 'unchanged'))
        second, state = self.fetch(b'a\n2\n')
        self.assertEqual(state, 'revised')
        self.assertEqual((first / 'table.csv').read_bytes(), b'a\n1\n')
        self.assertNotEqual(first, second)

    def test_statcan_table_number(self):
        for text in ('17-10-0005-01', '17-10-0005', '17100005'):
            self.assertEqual(dataset.resolve(text), dataset.STATCAN.format('17100005'))

    def test_rejects_unusable_downloads(self):
        cases = [dict(data=b'<!DOCTYPE html><p>Not found'), dict(data=b''),
                 dict(data=b'a', headers={'Content-Length': '9'}),
                 dict(data=b'a', source='http://open.alberta.ca/t.csv'), dict(data=b'a', source='t.csv')]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(DataError):
                self.fetch(**case)
        self.assertEqual(list((self.root / 'evidence/raw').iterdir()), [])

    def test_retries_only_server_errors(self):
        def error(code):
            return HTTPError('https://open.alberta.ca/t.csv', code, 'Error', {}, None)
        for replies, calls in (([error(500), 'page'], 2), ([error(500)] * 3, 3), ([error(404)], 1)):
            with patch.object(dataset, 'build_opener') as opener, patch.object(dataset.time, 'sleep'):
                opener.return_value.open.side_effect = replies
                if replies[-1] == 'page':
                    self.assertEqual(dataset.open_url('https://open.alberta.ca/t.csv'), 'page')
                else:
                    with self.assertRaises(HTTPError):
                        dataset.open_url('https://open.alberta.ca/t.csv')
                self.assertEqual(opener.return_value.open.call_count, calls)

    def test_redirect_must_stay_on_https(self):
        with self.assertRaises(DataError):
            dataset.HttpsOnly().redirect_request(None, None, 302, '', {}, 'http://example.com/')

    def test_file_name_stays_in_its_folder(self):
        folder, _ = self.fetch(b'a\n1\n', source='https://open.alberta.ca/x/..%2F..%2Fup.csv')
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ['download.json', 'up.csv'])


class SearchTests(DatasetTests):
    def answer(self, url):
        def cube(number, title, archived='2'):
            return dict(productId=number, cubeTitleEn=title, archived=archived, releaseTime='2026-01-01T00',
                        cubeStartDate='2020-01-01', cubeEndDate='2025-01-01')

        def package(title, *links, **other):
            return dict(title=title, metadata_modified='2026-02-01', organization=dict(title='Housing'),
                        resources=[dict(format=k, url=u) for k, u in links], **other)
        shared = ('CSV', 'https://open.alberta.ca/shared.csv')
        if url == dataset.STATCAN_LIST:
            data = [cube(46100092, 'Asking rent prices'), cube(18100121, 'Farm rent', '1'), cube(17100005, 'Births')]
        else:
            federal = [package('Average rent', shared, jurisdiction='federal'),
                       package('Rent in Ontario', ('CSV', 'https://o.ca/r.csv'), jurisdiction='provincial')]
            local = [package('Rents by town', shared), package('Rent report', ('PDF', 'https://open.alberta.ca/r.pdf')),
                     package('Rental costs', ('XLSX', 'https://open.alberta.ca/Rent Costs.xlsx'))]
            data = dict(result=dict(results=federal if url.startswith(dataset.OPEN_CANADA) else local))
        return Response(json.dumps(data).encode(), url)

    def test_ranks_and_filters_matches(self):
        with patch.object(dataset, 'open_url', self.answer):
            items, total, failed = dataset.search('Alberta rents data')
        titles = [i['title'] for i in items]
        self.assertEqual(set(titles), {'Asking rent prices', 'Farm rent', 'Rents by town', 'Rental costs'})
        self.assertEqual((titles[-1], total, failed), ('Farm rent', 4, []))
        text = dataset.show_results(items, total, failed)
        self.assertIn('download 46-10-0092', text)
        self.assertIn('Rent%20Costs.xlsx', text)

    def test_reports_a_catalogue_that_fails(self):
        def partial(url):
            if url.startswith(dataset.OPEN_ALBERTA):
                raise OSError('offline')
            return self.answer(url)
        with patch.object(dataset, 'open_url', partial):
            self.assertIn('Not searched: Open Alberta', dataset.show_results(*dataset.search('rent')))
        with patch.object(dataset, 'open_url', side_effect=OSError('offline')), \
                self.assertRaisesRegex(DataError, 'No catalogue answered'):
            dataset.search('rent')

    def test_needs_a_topic(self):
        with self.assertRaisesRegex(DataError, 'Name a topic'):
            dataset.search('Alberta data')

    def test_names_files_from_headers(self):
        url = 'https://open.alberta.ca/export/Average Rent/csvs'
        folder, _ = self.fetch(b'a\n1\n', source=url, headers={'Content-Type': 'text/csv'})
        self.assertTrue((folder / 'csvs.csv').is_file())
        folder, _ = self.fetch(b'a\n2\n', source=url, headers={'Content-Disposition': 'attachment; filename="../r.csv"'})
        self.assertTrue((folder / 'r.csv').is_file())


class CleanTests(DatasetTests):
    def test_numbers(self):
        for text, expected in {'1,234.50': ('1234.50', ''), '(12)': ('-12', ''), '−3': ('-3', ''),
                               '$1,000': ('1000', '$'), '-$5': ('-5', '$'), '12.5%': ('12.5', '%'),
                               '1 234': ('1234', ''), '007': ('007', '')}.items():
            self.assertEqual(parse_number(text), expected, text)
        for text in ('', '-', '1,23', '12E', '2023-24', '1.2.3', '(-3)'):
            self.assertIsNone(parse_number(text), text)
        self.assertEqual(parse_number('1 234,5', True), ('1234.5', ''))

    def test_symbols_stay_separate_from_zero(self):
        log, rows = self.clean_text('Year,Amount\n2021,0\n2022,x\n2023,..\n')
        self.assertEqual([r['amount'] for r in rows], ['0', '', ''])
        self.assertEqual([r['amount_symbol'] for r in rows], ['', 'x', '..'])
        self.assertTrue(any('not zero' in line for line in log['check']))

    def test_mixed_columns_are_flagged_not_guessed(self):
        log, rows = self.clean_text('a,b\n1,$5\n2,6%\n3e?,7\n')
        self.assertEqual([r['a'] for r in rows], ['1', '2', '3e?'])
        self.assertEqual([r['b'] for r in rows], ['$5', '6%', '7'])
        self.assertEqual(len(log['check']), 2)

    def test_headers_blank_rows_and_filters(self):
        log, rows = self.clean_text('Title,,\n Area ,Area,Total $\nAB, x ,1\n,,\nBC,y,2\nNote,,\n',
                                    header_row=2, last_row=5, where=['total=1'])
        self.assertEqual(rows, [{'area': 'AB', 'area_2': 'x', 'total': '1'}])
        self.assertEqual((log['rows_read'], log['rows_written']), (2, 1))

    def test_range_of_periods(self):
        text = 'month,v\n2014-12,1\n2015-01,2\n2016-12,3\n2017-01,4\n'
        log, rows = self.clean_text(text, between=['month', '2015', '2016'])
        self.assertEqual(([r['v'] for r in rows], log['check']), (['2', '3'], []))
        log, rows = self.clean_text(text, between=['month', '2016-06', '2020'])
        self.assertEqual([r['v'] for r in rows], ['3', '4'])
        self.assertIn('these rows cover 2016-12 to 2017-01', log['check'][0])
        for low, high in (('2016', '2015'), ('2018', '2019'), ('soon', '2019'), ('2015-01-01', '2016')):
            with self.subTest(low=low), self.assertRaises(DataError):
                self.clean_text(text, between=['month', low, high])

    def test_footnote_row_stops_cleaning(self):
        with self.assertRaisesRegex(DataError, 'line 3'):
            self.clean_text('a,b\n1,2\nSource: Alberta\n')

    def test_padded_footnotes_are_flagged(self):
        log, _ = self.clean_text('Town,Units,Rate\nBanff,1,2\nBassano*,3,4\n* Few units,,\n')
        self.assertIn('Row numbers 4 have text in one cell only', log['check'][0])
        self.assertTrue(any('such as * Few' in f or 'Bassano*' in f for f in log['check']))

    def test_years_to_rows(self):
        text = 'Code,2023/2024,2024/2025\n10,5,--\n20,7,8\n'
        log, rows = self.clean_text(text, years_to_rows=True, key=['code', 'period'])
        self.assertEqual([(r['code'], r['period'], r['value']) for r in rows],
                         [('10', '2023/2024', '5'), ('10', '2024/2025', ''),
                          ('20', '2023/2024', '7'), ('20', '2024/2025', '8')])
        self.assertEqual(log['rows_read'], 2)
        self.assertIn('increase of 1 ', explain(self.root / 'clean', value='value', period='period', group=['code']))

    def test_duplicates_and_keys(self):
        text = 'year,v\n2021,1\n2021,1\n2021,2\n'
        log, rows = self.clean_text(text, key=['year'])
        self.assertEqual((len(rows), len(log['check'])), (3, 2))
        _, rows = self.clean_text(text, drop_duplicates=True)
        self.assertEqual(len(rows), 2)

    def test_encoding_and_delimiter(self):
        _, rows = self.clean_text('Région;Taux\nQuébec;1,5\n'.encode('cp1252'), decimal_comma=True)
        self.assertEqual(rows, [{'région': 'Québec', 'taux': '1.5'}])

    def test_workbook(self):
        from openpyxl import Workbook
        book = Workbook()
        book.active.append(['Year', 'Rate'])
        book.active.append([2021, 0.125])
        book.active['B2'].number_format = '0.0%'
        book.create_sheet('Other')
        path = self.root / 'book.xlsx'
        book.save(path)
        with self.assertRaisesRegex(DataError, '--sheet'):
            clean(path, self.root / 'clean')
        log = clean(path, self.root / 'clean', sheet='Sheet')
        self.assertEqual((self.root / 'clean/data.csv').read_text(), 'year,rate\n2021,12.5\n')
        self.assertEqual(log['columns'][1]['unit_mark'], '%')

    def test_workbook_percent_signs(self):
        from openpyxl import Workbook
        # A plain % multiplies by 100. A quoted or escaped one is only printed, and _% is only a space.
        cases = [('0.0%', 0.125, '12.5%'), ('0.0%;[Red]-0.0%', -0.125, '-12.5%'), ('0.0"%"', 12.5, '12.5%'),
                 (r'0.0\%', 12.5, '12.5%'), ('0.0_%', 12.5, '12.5'), ('0.0%_)', 0.125, '12.5%'),
                 ('"100% basis" 0.0', 12.5, '12.5')]
        book = Workbook()
        for row, (style, value, _) in enumerate(cases, 1):
            book.active.cell(row, 1, value).number_format = style
        path = self.root / 'book.xlsx'
        book.save(path)
        rows, _ = load(path)
        self.assertEqual([cells for _, cells in rows], [[text] for _, _, text in cases])

    def test_original_is_protected(self):
        source = self.root / 'data.csv'
        source.write_text('a\n1\n')
        with self.assertRaises(DataError):
            clean(source, self.root)
        self.assertEqual(source.read_text(), 'a\n1\n')


class ExplainTests(DatasetTests):
    def statcan(self, **options):
        folder, _ = self.fetch(statcan_zip(), source='17-10-0005-01')
        clean(folder / '17100005-eng.zip', self.root / 'clean', **options)
        return self.root / 'clean'

    def test_uses_publisher_metadata(self):
        text = explain(self.statcan())
        for expected in ('# Population estimates', 'has 5 rows and 7 columns', '2021 to 2023',
                         '`x` appears 1 time: suppressed to meet confidentiality', 'Estimates are for July 1.'):
            self.assertIn(expected, text)
        self.assertIn('1.10', (self.root / 'clean/data.csv').read_text())

    def test_keeps_notes_with_stray_quotes(self):
        text = explain(self.statcan())
        self.assertIn('2. The category "Men+", which includes boys, has no break. '
                      'See the guide (https://www.statcan.gc.ca/x).\n', text)
        self.assertNotIn('Correction', text)

    def test_compares_first_and_last(self):
        text = explain(self.statcan(), value='value', period='ref_date', group=['geo'])
        self.assertIn('**Alberta:** 4,000 Persons in 2021 and 4,500 Persons in 2022, '
                      'an increase of 500 Persons (12.5%).', text)
        self.assertIn('No value for 2023.', text)
        self.assertIn('no difference between the two', text)

    def test_percent_and_zero_base(self):
        self.clean_text('year,rate\n2021,5%\n2022,7%\n')
        text = explain(self.root / 'clean', value='rate', period='year')
        self.assertIn('an increase of 2 percentage points.', text)
        self.clean_text('year,n\n2021,0\n2022,7\n')
        self.assertIn('no percent change', explain(self.root / 'clean', value='n', period='year'))

    def test_index_units_read_as_points(self):
        self.clean_text('year,uom,n\n2021,2002=100,120\n2022,2002=100,150\n')
        text = explain(self.root / 'clean', value='n', period='year')
        self.assertIn('an increase of 30 index points (25.0%).', text)
        self.assertIn('The index is set so that 2002=100.', text)

    def test_refuses_ambiguous_comparisons(self):
        folder = self.statcan()
        with self.assertRaisesRegex(DataError, 'More than one'):
            explain(folder, value='value', period='ref_date')
        self.clean_text('year,uom,n\n2021,Dollars,1\n2022,Persons,7\n')
        with self.assertRaisesRegex(DataError, 'different units'):
            explain(folder, value='n', period='year')

    def test_refuses_edited_data(self):
        folder = self.statcan()
        (folder / 'data.csv').write_text('a\n1\n')
        with self.assertRaisesRegex(DataError, 'changed after cleaning'):
            explain(folder)


class RegisterTests(DatasetTests):
    details = dict(id='ab1', release='2024', period='2021', geography='Alberta', measure='Spending',
                   unit='CAD', scale='units', status='actual', locator='row 1')

    def test_row_passes_the_source_check(self):
        folder, _ = self.fetch(b'a\n1\n')
        path = self.root / 'evidence/sources.csv'
        register(folder, path, publisher='Government of Alberta', **self.details)
        self.assertEqual(check_register(path), [])
        before = path.read_bytes()
        with self.assertRaisesRegex(DataError, 'duplicate id'):
            register(folder, path, publisher='Government of Alberta', **self.details)
        self.assertEqual(path.read_bytes(), before)

    def test_unknown_publisher(self):
        folder, _ = self.fetch(b'a\n1\n', source='https://notalberta.ca/t.csv')
        with self.assertRaisesRegex(DataError, '--jurisdiction'):
            register(folder, self.root / 'evidence/sources.csv', publisher='P', **self.details)


class CommandTests(DatasetTests):
    def test_clean_accepts_a_download_folder(self):
        folder, _ = self.fetch(statcan_zip(), source='17-10-0005-01')
        output = io.StringIO()
        with redirect_stdout(output):
            dataset.main(['clean', str(folder), '--output', str(self.root / 'c'), '--where', 'GEO=Alberta'])
            dataset.main(['explain', str(self.root / 'c')])
        self.assertIn('Wrote 3 rows', output.getvalue())


if __name__ == '__main__':
    unittest.main()
