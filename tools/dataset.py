"""Search for, download, clean, explain and register a dataset. Run any step on its own.

The original download is never edited. Cleaning writes a new CSV and a log of every change.
"""
import argparse
import csv
import hashlib
import html
import io
import json
import re
import shlex
import shutil
import sys
import tempfile
import time
import zipfile
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from check_sources import FIELDS, check as check_register

STATCAN = 'https://www150.statcan.gc.ca/n1/tbl/csv/{}-eng.zip'
STATCAN_LIST = 'https://www150.statcan.gc.ca/t1/wds/rest/getAllCubesListLite'
OPEN_ALBERTA = 'https://open.alberta.ca/api/3/action/package_search'
OPEN_CANADA = 'https://open.canada.ca/data/api/3/action/package_search'
# Words that don't narrow a topic, and places that Statistics Canada leaves out of its table titles.
FILLER = set('a about an and at by data dataset datasets for from in of on or statistics stats table tables the to with'.split())
PLACES = set('alberta canada canadian albertan provincial province provinces federal national'.split())
# Symbols that agencies print in place of a number. None of them means zero.
MISSING = {'..', '...', 'x', 'f', 'n/a', 'na', 'n.a.', '-', '--', '−', '–', '—', 'null', '*'}
NUMBER = re.compile(r'[+-]?(\d{1,3}(,\d{3})+|\d+)?(\.\d+)?')
PERIOD = re.compile(r'\d{4}([-/]\d{2}([-/]\d{2})?|[-/]\d{4})?')


class DataError(ValueError):
    """A problem the person running the command can act on."""


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def read_json(path):
    if not path.is_file():
        raise DataError(f'Missing file: {path}')
    return json.loads(path.read_text(encoding='utf-8'))


# Download

class HttpsOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require_https(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def require_https(url):
    parts = urlsplit(url)
    if parts.scheme != 'https' or not parts.hostname or parts.username is not None:
        raise DataError(f'Expected an HTTPS address without a user name: {url}')


def open_url(url):
    request = Request(url, headers={'User-Agent': 'data-harness'})
    for wait in (1, 3, None):
        try:
            return build_opener(HttpsOnly).open(request, timeout=60)
        except HTTPError as error:
            # Government portals sometimes fail for a moment. Other errors won't clear by asking again.
            if error.code not in {500, 502, 503, 504} or wait is None:
                raise
            time.sleep(wait)


def tidy_url(url):
    """Encode spaces and accents that some catalogues leave in their links."""
    return quote(url, safe="%/:?#[]@!$&'()*+,;=~")


def file_name(url, headers):
    """Name the saved file, using the server's own name or type when the link has no usable ending."""
    options = [unquote(urlsplit(url).path).rsplit('/', 1)[-1], headers.get_filename() or '']
    kinds = {'text/csv': '.csv', 'application/zip': '.zip',
             'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx'}
    options = [re.sub(r'[^\w.-]', '_', o.replace('\\', '/').rsplit('/', 1)[-1]).lstrip('.') for o in options]
    for option in options:
        if Path(option).suffix:
            return option
    return (options[0] or 'download') + kinds.get(headers.get_content_type(), '')


def resolve(source):
    """Turn a Statistics Canada table number into its full-table address. Pass URLs through."""
    if re.fullmatch(r'\d{2}-?\d{2}-?\d{4}(-?\d{2})?', source):
        return STATCAN.format(source.replace('-', '')[:8])
    require_https(source)
    return tidy_url(source)


def download(source, raw):
    """Save the original bytes in a folder named by date and hash. Never replace an earlier copy."""
    url = resolve(source)
    raw.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=raw, prefix='.partial-') as folder:
        partial = Path(folder) / 'download'
        try:
            with open_url(url) as response, partial.open('wb') as target:
                shutil.copyfileobj(response, target)
                final, headers = response.geturl(), response.headers
        except URLError as error:
            raise DataError(f'Could not download {url}: {error}') from error
        except OSError as error:
            raise DataError(f'The download of {url} stopped early: {error}') from error
        size = partial.stat().st_size
        expected = headers.get('Content-Length')
        if not size or (expected and not headers.get('Content-Encoding') and int(expected) != size):
            raise DataError(f'Incomplete download of {url}: received {size} of {expected or "?"} bytes')
        name = file_name(final, headers)
        with partial.open('rb') as stream:
            start = stream.read(512).lstrip(b'\xef\xbb\xbf \t\r\n').lower()
        if start.startswith((b'<!doctype html', b'<html')) and not name.endswith(('.html', '.htm')):
            raise DataError(f'{url} returned a web page, not a data file. Use the direct file link.')
        sha = digest(partial)
        earlier = []
        for record in sorted(raw.glob('*/download.json')):
            saved = read_json(record)
            if saved['url'] == url:
                earlier.append(saved)
                if saved['sha256'] == sha and digest(record.parent / saved['file']) == sha:
                    return record.parent, 'unchanged'
        today = date.today().isoformat()
        folder = raw / f'{today}-{sha[:12]}'
        folder.mkdir(exist_ok=True)
        partial.replace(folder / name)
    write_json(folder / 'download.json', dict(
        url=url, final_url=final, file=name, bytes=size, sha256=sha, retrieved=today,
        retrieved_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        last_modified=headers.get('Last-Modified'), content_type=headers.get('Content-Type')))
    return folder, 'revised' if earlier else 'new'


# Search

def words(text):
    return re.findall(r'\w+', text.lower())


def stem(word):
    """Drop a plural ending, so that rents finds rent and rental."""
    if len(word) > 4 and word.endswith('ies'):
        return word[:-3]
    return word[:-1] if len(word) > 3 and word.endswith('s') and not word.endswith('ss') else word


def matches(terms, text):
    found = words(text)
    return sum(any(word.startswith(term) for word in found) for term in terms)


def fetch_json(url):
    try:
        with open_url(url) as response:
            return json.load(response)
    except (OSError, ValueError) as error:
        raise DataError(f'no answer that could be read ({error})') from error


def statcan_tables(topic):
    for cube in fetch_json(STATCAN_LIST):
        number = str(cube['productId'])
        yield dict(title=cube['cubeTitleEn'], about='', publisher='Statistics Canada',
                   updated=(cube.get('releaseTime') or '')[:10], archived=str(cube.get('archived')) == '1',
                   covers=f'{(cube.get("cubeStartDate") or "?")[:4]} to {(cube.get("cubeEndDate") or "?")[:4]}',
                   files=[(f'{number[:2]}-{number[2:4]}-{number[4:]}', STATCAN.format(number))])


def catalogue(address, topic):
    query = urlencode(dict(q=' '.join(topic), fq='res_format:(CSV OR XLSX)', rows=100))
    for item in fetch_json(f'{address}?{query}')['result']['results']:
        # Open Government Canada also lists other provinces, which the source register doesn't accept.
        if item.get('jurisdiction') not in (None, 'federal') and 'alberta' not in str(item.get('organization')).lower():
            continue
        files = []
        for file in item.get('resources', []):
            language = file.get('language') or ['en']
            kind = (file.get('format') or '').upper()
            if kind in {'CSV', 'XLSX'} and 'en' in language and (file.get('url') or '').startswith('https://'):
                files.append((kind, tidy_url(file['url'])))
        if files:
            title = item.get('title') or item['name']
            yield dict(title=title, about=item.get('notes') or '',
                       publisher=((item.get('organization') or {}).get('title') or 'Unknown').split(' | ')[0],
                       updated=(item.get('metadata_modified') or '')[:10],
                       archived=title.lower().startswith('[archived]'), covers='', files=files)


def search(query, limit=10):
    """Return the best matches from three official catalogues, and the catalogues that failed."""
    asked = [w for w in dict.fromkeys(words(query)) if w not in FILLER]
    topic = [w for w in asked if w not in PLACES]
    if not topic:
        raise DataError('Name a topic to search for, such as "Alberta rent" or "school enrolment"')
    terms, places = [stem(w) for w in topic], [w for w in asked if w in PLACES]
    sources = {'Statistics Canada': lambda: statcan_tables(topic),
               'Open Alberta': lambda: catalogue(OPEN_ALBERTA, topic),
               'Open Government Canada': lambda: catalogue(OPEN_CANADA, topic)}
    ranked, failed, seen = [], [], set()
    for name, find in sources.items():
        try:
            items = list(find())
        except (DataError, KeyError, TypeError) as error:
            failed.append(f'{name}: {error}')
            continue
        for item in items:
            title, anywhere = matches(terms, item['title']), matches(terms, item['title'] + ' ' + item['about'])
            urls = {url for _, url in item['files']}
            # A portal can list the same file as another one, so keep the first listing.
            if anywhere * 2 < len(terms) or urls & seen:
                continue
            seen |= urls
            local = matches(places, ' '.join([item['title'], item['publisher'], name]))
            ranked.append(((not item['archived'], title + anywhere, local, item['updated']), dict(item, catalogue=name)))
    if len(failed) == len(sources):
        raise DataError('No catalogue answered.\n' + '\n'.join(failed))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in ranked[:limit]], len(ranked), failed


def show_results(items, total, failed):
    """List each match with the text to pass to download. Titles are the publisher's words."""
    lines = [f'Showing {len(items)} of {total} matches.' if items else
             'No matches with a CSV or Excel file. Try fewer words or another word for the topic.']
    for n, item in enumerate(items, 1):
        facts = [item['publisher'], item['catalogue'], item['covers'], f'updated {item["updated"]}' if item['updated'] else '',
                 'archived, no longer updated' if item['archived'] else '']
        lines += ['', f'{n}. ' + ' '.join(item['title'].split()),
                  '   ' + ' | '.join(dict.fromkeys(' '.join(f.split()) for f in facts if f))]
        for label, url in item['files'][:3]:
            lines.append(f'   download {label}' if url.startswith('https://www150.statcan.gc.ca/n1/tbl/')
                         and '-' in label else f'   download {shlex.quote(url)}')
        if len(item['files']) > 3:
            lines.append(f'   and {len(item["files"]) - 3} more files')
    return '\n'.join(lines + [f'\nNot searched: {f}' for f in failed])


# Read

def decode(data):
    try:
        return data.decode('utf-8-sig'), 'utf-8'
    except UnicodeDecodeError:
        return data.decode('cp1252', errors='strict'), 'cp1252'


def zip_member(archive, member):
    names = [n for n in archive.namelist() if n.lower().endswith(('.csv', '.tsv', '.txt'))]
    if member:
        if member not in archive.namelist():
            raise DataError(f'{member} is not in the zip file. It holds: {", ".join(archive.namelist())}')
        return member
    data = [n for n in names if 'metadata' not in n.lower()]
    if len(data) != 1:
        raise DataError(f'Choose a file with --member. The zip file holds: {", ".join(archive.namelist())}')
    return data[0]


def load(path, *, member=None, sheet=None, delimiter=None):
    """Return rows of text as (line number, cells) and a note of how the file was read."""
    if not path.is_file():
        raise DataError(f'Missing file: {path}')
    suffix, how = path.suffix.lower(), {}
    if suffix in {'.xlsx', '.xlsm'}:
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            if sheet is None and len(book.sheetnames) > 1:
                raise DataError(f'Choose a sheet with --sheet: {", ".join(book.sheetnames)}')
            if sheet is not None and sheet not in book.sheetnames:
                raise DataError(f'No sheet named {sheet}. Choose from: {", ".join(book.sheetnames)}')
            page = book[sheet or book.sheetnames[0]]
            rows = [(i, [cell_text(cell) for cell in row]) for i, row in enumerate(page.iter_rows(), 1)]
            return rows, dict(sheet=page.title)
        finally:
            book.close()
    if suffix == '.zip':
        with zipfile.ZipFile(path) as archive:
            name = zip_member(archive, member)
            data, how['member'] = archive.read(name), name
    elif suffix in {'.csv', '.tsv', '.txt'}:
        data = path.read_bytes()
    else:
        raise DataError(f'Cannot clean {suffix or "a file without an extension"}. '
                        'Use CSV, TSV, XLSX or a zip file of CSVs. For a PDF, see TOOL_SELECTION.md.')
    text, how['encoding'] = decode(data)
    if delimiter is None:
        sample = '\n'.join(text.splitlines()[:20])
        delimiter = max(',;\t|', key=sample.count)
    how['delimiter'] = delimiter
    reader = csv.reader(io.StringIO(text, newline=''), delimiter=delimiter, strict=True)
    try:
        return [(reader.line_num, row) for row in reader], how
    except csv.Error as error:
        raise DataError(f'{path.name}, line {reader.line_num}: {error}') from error


# The parts of an Excel number format that print or space text without changing the number.
FORMAT_TEXT = re.compile(r'"([^"]*)"|\\(.)|[_*].|\[[^]]*\]')


def number_text(value, style):
    """Write a workbook number with the percent sign that its reader sees."""
    if '%' in FORMAT_TEXT.sub('', style):  # Excel stores a cell that reads 12.5% as 0.125.
        scaled = f'{Decimal(str(value)) * 100:f}'
        return (scaled.rstrip('0').rstrip('.') if '.' in scaled else scaled) + '%'
    # A quoted or escaped sign is only printed, so the stored number is already 12.5.
    printed = any((quoted or escaped).strip() == '%' for quoted, escaped in FORMAT_TEXT.findall(style))
    return str(value) + ('%' if printed else '')


def cell_text(cell):
    value = cell.value
    if value is None:
        return ''
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return number_text(value, cell.number_format or '')
    if isinstance(value, datetime):
        return (value.date() if value.time() == datetime.min.time() else value).isoformat()
    return str(value)


# Clean

def snake(names):
    result = []
    for position, name in enumerate(names, 1):
        base = re.sub(r'\W+', '_', name.strip().lower()).strip('_') or f'column_{position}'
        new, n = base, 2
        while new in result:
            new, n = f'{base}_{n}', n + 1
        result.append(new)
    return result


def parse_number(text, decimal_comma=False):
    """Return (plain number, unit mark) or None. Digits are kept as published, never rounded."""
    text = text.replace('−', '-')
    text = re.sub(r'(?<=\d)[\u00a0\u202f ](?=\d{3}(\D|$))', '' if decimal_comma else ',', text)
    negative = re.fullmatch(r'\((.+)\)', text)
    if negative:
        text = negative[1]
    mark = ''.join(m for m in '$%' if m in text)
    text = re.sub(r'^([+-]?)\s*\$\s*|\s*[$%]$', r'\1', text.strip()).strip()
    if decimal_comma:
        if '.' in text:
            return None
        text = text.replace(',', '.')
    if not re.search(r'\d', text) or not NUMBER.fullmatch(text) or (negative and text[0] in '+-'):
        return None
    return ('-' if negative else '') + text.replace(',', ''), mark


def clean(source, output, *, header_row=1, last_row=None, member=None, sheet=None, delimiter=None,
          where=(), between=None, columns=(), key=(), years_to_rows=False, drop_duplicates=False,
          decimal_comma=False):
    """Write data.csv and cleaning.json. Fix only what has one reading and flag the rest."""
    rows, how = load(source, member=member, sheet=sheet, delimiter=delimiter)
    if not 1 <= header_row <= len(rows):
        raise DataError(f'Row {header_row} is outside the file, which has {len(rows)} rows')
    original = [re.sub(r'\s+', ' ', h).strip() for h in rows[header_row - 1][1]]
    while original and not original[-1]:
        original.pop()
    if not original:
        raise DataError(f'Row {header_row} is empty. Give the row of column names with --header-row.')
    names, changes, flags = snake(original), [], []
    body, notes, blank, trimmed = [], [], 0, 0
    for line, cells in rows[header_row:last_row]:
        stripped = [c.strip() for c in cells]
        while len(stripped) > len(names) and not stripped[-1]:
            stripped.pop()
        if not any(stripped):
            blank += 1
            continue
        if len(stripped) != len(names):
            raise DataError(f'{source.name}, line {line}: {len(stripped)} cells under {len(names)} column '
                            'names. Set --header-row, or leave out footnotes with --last-row.')
        trimmed += sum(a != b for a, b in zip(cells, stripped))
        if len(names) > 2 and sum(map(bool, stripped)) == 1 and parse_number(max(stripped)) is None:
            notes.append(line)
        body.append(stripped)
    if blank:
        changes.append(f'Removed {blank} blank rows.')
    if trimmed:
        changes.append(f'Removed spaces around the text in {trimmed} cells.')
    if notes:
        flags.append(f'Row numbers {", ".join(map(str, notes[:5]))}{" and others" if len(notes) > 5 else ""} have text in '
                     'one cell only. They may be headings or footnotes. Leave out footnotes with --last-row.')
    read = len(body)
    if years_to_rows:
        years = [i for i, label in enumerate(original) if PERIOD.fullmatch(label)]
        if not years:
            raise DataError('No column is named after a year or date, so --years-to-rows has nothing to move')
        fixed = [i for i in range(len(names)) if i not in years]
        body = [[*(row[i] for i in fixed), original[y], row[y]] for row in body for y in years]
        original = [*(original[i] for i in fixed), 'Period', 'Value']
        names = snake(original)
        changes.append(f'Turned {len(years)} year columns into rows, in {names[-2]} and {names[-1]}.')

    def index(name):
        for options in (original, names):
            if options.count(name) == 1:
                return options.index(name)
        raise DataError(f'No single column named {name}. Choose from: {", ".join(names)}')

    for condition in where:
        name, equals, value = condition.partition('=')
        if not equals:
            raise DataError(f'Write the filter as COLUMN=VALUE: {condition}')
        at = index(name)
        body = [row for row in body if row[at] == value]
        if not body:
            raise DataError(f'No rows have {condition}')
        changes.append(f'Kept the {len(body)} rows where {names[at]} is "{value}".')
    if between:
        at = index(between[0])
        low, high = (bound.replace('/', '-') for bound in between[1:])
        dates = [row[at].replace('/', '-') for row in body]
        if not all(PERIOD.fullmatch(d) for d in [low, high, *dates]):
            raise DataError(f'--between needs dates such as 2015, 2015-03 or 2015-16, and {names[at]} must hold only dates')
        if min(map(len, dates)) < max(len(low), len(high)):
            raise DataError(f'{names[at]} is less precise than the range. Use dates like {dates[0]}.')
        if low > high:
            raise DataError(f'The range starts after it ends: {low} to {high}')
        # Comparing the first characters lets 2025 cover every month of 2025.
        inside = [low <= d[:len(low)] and d[:len(high)] <= high for d in dates]
        body = [row for row, keep_row in zip(body, inside) if keep_row]
        dates = [d for d, keep_row in zip(dates, inside) if keep_row]
        if not body:
            raise DataError(f'No rows have {names[at]} from {low} to {high}')
        changes.append(f'Kept the {len(body)} rows where {names[at]} is from {low} to {high}.')
        first, last = min(dates), max(dates)
        if first[:len(low)] > low or last[:len(high)] < high:
            flags.append(f'{names[at]}: you asked for {low} to {high}, but these rows cover {first} to {last}.')
    if not body:
        raise DataError('The file has column names but no data rows')
    keep = [index(c) for c in columns] or list(range(len(names)))
    if len(set(keep)) != len(keep):
        raise DataError('A column is listed twice in --columns')
    key_names = [names[index(k)] for k in key]
    left_out = [names[i] for i in range(len(names)) if i not in keep]
    if set(key_names) & set(left_out):
        raise DataError('Include every --key column in --columns')
    if left_out:
        changes.append('Left out these columns: ' + ', '.join(left_out) + '.')
    names, original = [names[i] for i in keep], [original[i] for i in keep]
    body = [[row[i] for i in keep] for row in body]

    seen = Counter(map(tuple, body))
    repeats = len(body) - len(seen)
    if repeats and drop_duplicates:
        body = [list(row) for row in seen]
        changes.append(f'Removed {repeats} repeated rows.')
    elif repeats:
        flags.append(f'{repeats} rows repeat another row exactly. Check the source, '
                     'then use --drop-duplicates if they are errors.')

    details, table = [], []
    for name, label, values in zip(names, original, map(list, zip(*body))):
        parsed = [parse_number(v, decimal_comma) for v in values]
        symbols = Counter(v for v, p in zip(values, parsed) if p is None and v.lower() in MISSING)
        words = [v for v, p in zip(values, parsed) if v and p is None and v.lower() not in MISSING]
        numbers = [p for p in parsed if p]
        marks = {mark for _, mark in numbers}
        info = dict(name=name, original=label, type='text', symbols={}, unit_mark='')
        if numbers and not words and len(marks) == 1:
            info.update(type='number', symbols=dict(symbols), unit_mark=marks.pop())
            new = [p[0] if p else '' for p in parsed]
            rewritten = sum(p is not None and p[0] != v for v, p in zip(values, parsed))
            if rewritten:
                mark = f' The {info["unit_mark"]} sign is recorded in the log.' if info['unit_mark'] else ''
                changes.append(f'{name}: wrote {rewritten} numbers without separators, signs or brackets.{mark}')
            table.append((name, new))
            if empty := values.count(''):
                flags.append(f'{name}: {empty} of {len(values)} cells are blank in the source. Do not read them as zero.')
            if symbols:
                note = snake([*names, f'{name} symbol'])[-1]
                table.append((note, [v if v and p is None else '' for v, p in zip(values, parsed)]))
                info['symbol_column'] = note
                listed = ', '.join(f'"{s}" ({n})' for s, n in symbols.items())
                changes.append(f'{name}: moved symbols that are not numbers to {note}: {listed}.')
                flags.append(f'{name}: look up what {listed} means in the source. The cells are blank, not zero.')
        else:
            if numbers and (len(numbers) > len(words) or not words):
                reason = (f'some cells are not numbers, such as {", ".join(repr(w) for w in list(dict.fromkeys(words))[:3])}'
                          if words else 'the numbers carry different unit signs')
                flags.append(f'{name}: left as text because {reason}.')
            starred = {v for v in values if v.endswith('*') and v.lower() not in MISSING}
            if starred:
                flags.append(f'{name}: {len(starred)} names end in *, such as {min(starred)}. Look up the mark, '
                             'because the same name without it counts as a different group.')
            table.append((name, values))
        details.append(info)

    header = [name for name, _ in table]
    final = [dict(zip(header, row)) for row in zip(*(values for _, values in table))]
    if key_names:
        counts = Counter(tuple(row[k] for k in key_names) for row in final)
        clashes = [k for k, n in counts.items() if n > 1]
        if clashes:
            flags.append(f'{len(clashes)} combinations of {", ".join(key_names)} appear more than once, '
                         f'such as {" / ".join(clashes[0])}.')
    target = output / 'data.csv'
    if source.resolve().parent == output.resolve():
        raise DataError('Write the clean data to a different folder from the original')
    output.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=header, lineterminator='\n')
        writer.writeheader()
        writer.writerows(final)
    log = dict(source=str(source), source_sha256=digest(source), read_as=how,
               options=dict(header_row=header_row, last_row=last_row, where=list(where),
                            between=list(between or []),
                            columns=list(columns), key=key_names, years_to_rows=years_to_rows, drop_duplicates=drop_duplicates,
                            decimal_comma=decimal_comma),
               rows_read=read, rows_written=len(final), columns=details,
               changes=changes, check=flags, output_sha256=digest(target))
    write_json(output / 'cleaning.json', log)
    return log


# Explain

def plain(text):
    """Turn a publisher's note into one line of text, keeping the address of each link."""
    text = re.sub(r'(?is)<a\s[^>]*?href="?([^">\s]+)[^>]*>(.*?)</a>', r'\2 (\1)', text.replace('""', '"'))
    return ' '.join(html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', text)).split())


def statcan_metadata(source):
    """Read the title, symbols and notes that Statistics Canada packs beside a full table."""
    if source.suffix.lower() != '.zip' or not source.is_file():
        return {}
    with zipfile.ZipFile(source) as archive:
        names = [n for n in archive.namelist() if n.lower().endswith('metadata.csv')]
        if len(names) != 1:
            return {}
        text = decode(archive.read(names[0]))[0].replace('\r\n', '\n')
    # Notes can hold quotation marks that break CSV rules, so read them up to the start of the next note.
    text, _, notes = text.partition('Note ID')
    notes = notes.partition('"Correction ID"')[0]
    found, header = dict(symbols={}, notes=[plain(n) for n in re.findall(
        r'(?ms)^\d+,"?(.*?)"?\s*(?=^\d+,"|\Z)', notes)]), []
    rows = csv.reader(io.StringIO(text, newline=''))
    for row in rows:
        cells = [c.strip() for c in row]
        if not any(cells):
            header = []
        elif not header or header == ['Symbol Legend']:  # A title line sits above this section's names
            header = [c for c in cells if c] if len([c for c in cells if c]) == 1 else cells
        else:
            item = dict(zip(header, cells))
            if item.get('Cube Title') and 'title' not in found:
                found['title'] = item['Cube Title']
            elif item.get('Symbol') and item.get('Description'):
                found['symbols'][item['Symbol']] = item['Description']
    return found


def shown(value):
    return f'{Decimal(value):,}'


def table_cell(text):
    return re.sub(r'\s+', ' ', text).replace('|', '\\|')


def compare(rows, value, period, group, unit, percent):
    """State the first, last, highest and lowest value for each group, and nothing about causes."""
    series, periods = {}, {row[period] for row in rows}
    for row in rows:
        points = series.setdefault(tuple(row[g] for g in group), {})
        if row[value]:
            if row[period] in points:
                raise DataError(f'More than one {value} for {" / ".join([*(row[g] for g in group), row[period]])}. '
                                'Filter the data with clean --where, or add a column to --group.')
            points[row[period]] = Decimal(row[value])
    if not any(series.values()):
        raise DataError(f'{value} has no numbers to compare')
    if len(series) > 25:
        raise DataError(f'--group gives {len(series)} groups. Filter to 25 or fewer with clean --where.')
    if len({len(p) for p in periods}) != 1 or not all(PERIOD.fullmatch(p) for p in periods):
        raise DataError(f'{period} must hold dates in one format, such as 2024, 2024-03 or 2023-24')
    unit = f' {unit}' if unit else ''
    for names, points in series.items():
        if not points:
            yield f'**{" / ".join(names)}:** no values.'
            continue
        first, last = min(points), max(points)
        a, b = points[first], points[last]
        low, high = (f(points, key=lambda p: (points[p], p)) for f in (min, max))
        text = f'**{" / ".join(names) or value}:** '
        if first == last:
            yield text + f'{a:,}{unit} in {first}, the only period with a value.'
            continue
        difference = b - a
        if not difference:
            move = 'no difference between the two'
        else:
            move = f'{"an increase" if difference > 0 else "a decrease"} of {abs(difference):,}'
            move += ' percentage points' if percent else unit
            if not percent:
                move += (f' ({abs(difference) / a * 100:.1f}%)' if a > 0 else
                         ' (no percent change, because the first value is not above zero)')
        text += f'{a:,}{unit} in {first} and {b:,}{unit} in {last}, {move}. '
        text += f'The lowest value was {points[low]:,} in {low} and the highest was {points[high]:,} in {high}.'
        if missing := sorted(periods - points.keys()):
            text += f' No value for {", ".join(missing[:5])}{" and others" if len(missing) > 5 else ""}.'
        yield text


def explain(folder, *, value=None, period=None, group=(), unit=None):
    """Describe a cleaned dataset in Markdown, using only the data, its log and its metadata."""
    log = read_json(folder / 'cleaning.json')
    path = folder / 'data.csv'
    if not path.is_file():
        raise DataError(f'Missing file: {path}')
    if digest(path) != log['output_sha256']:
        raise DataError(f'{path} changed after cleaning. Run clean again so the log matches the data.')
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    source = Path(log['source'])
    meta = statcan_metadata(source) if source.is_file() and digest(source) == log['source_sha256'] else {}
    record = source.parent / 'download.json'
    origin = read_json(record) if record.is_file() else {}
    out = [f'# {meta.get("title") or source.name}', '',
           f'This table has {len(rows):,} rows and {len(log["columns"])} columns.']
    if origin:
        out[-1] += f' It was downloaded from <{origin["url"]}> on {origin["retrieved"]}.'

    info = {c['name']: c for c in log['columns']}
    if value or period or group:
        if not value or not period:
            raise DataError('Give both --value and --period to compare periods')
        for name in [value, period, *group]:
            if name not in info:
                raise DataError(f'No column named {name}. Choose from: {", ".join(info)}')
        if info[value]['type'] != 'number':
            raise DataError(f'{value} is text. See "check" in cleaning.json for the cells that are not numbers.')
        scale = ''
        if unit is None:
            units = {(r.get('uom', ''), r.get('scalar_factor', '')) for r in rows if r[value]}
            if len(units) > 1:
                raise DataError('The rows use different units. Filter to one unit with clean --where.')
            unit, scale = next(iter(units), ('', ''))
            unit = unit or {'$': 'dollars', '%': 'percent'}.get(info[value]['unit_mark'], '')
        percent = unit.strip().lower() in {'percent', 'percentage', '%', 'per cent'}
        scaled = f'{unit} ({scale})' if scale and scale.lower() != 'units' else unit
        base = unit if re.fullmatch(r'\S+=100', unit) else ''
        scaled = 'index points' if base else scaled
        out += ['', '## What the numbers show', '']
        out += [f'- {line}' for line in compare(rows, value, period, group, scaled, percent)]
        if base:
            out += ['', f'The index is set so that {base}.']
        out += ['', 'These sentences describe the numbers. They do not explain why the numbers changed.']

    out += ['', '## What each column holds', '',
            '| Column | Name in the source | Holds | Filled | Values |', '| --- | --- | --- | --- | --- |']
    for name, item in info.items():
        values = [r[name] for r in rows if r[name]]
        distinct = list(dict.fromkeys(values))
        if not values:
            summary = 'Empty'
        elif len(distinct) == 1:
            summary = f'Always {distinct[0]}'
        elif all(PERIOD.fullmatch(v) for v in values) and len({len(v) for v in values}) == 1 \
                and (item['type'] == 'text' or re.search(r'date|year|period', name)):
            summary = f'{min(values)} to {max(values)}'
        elif item['type'] == 'number':
            summary = f'{shown(min(values, key=Decimal))} to {shown(max(values, key=Decimal))}'
        else:
            summary = f'{len(distinct):,} different, such as {"; ".join(distinct[:3])}'
        out.append('| ' + ' | '.join(map(table_cell, [
            name, item['original'], item['type'].capitalize(), f'{len(values):,} of {len(rows):,}', summary])) + ' |')

    used = Counter()
    for name, item in info.items():
        used.update(item['symbols'])
        if name in {'status', 'symbol'}:
            used.update(r[name] for r in rows if r[name])
    if used:
        out += ['', '## Symbols', '']
        for symbol, count in used.items():
            meaning = meta.get('symbols', {}).get(symbol, 'not explained in the downloaded file')
            out.append(f'- `{symbol}` appears {count:,} {"time" if count == 1 else "times"}: {meaning}.')
    out += ['', '## Check before using', '']
    out += [f'- {flag}' for flag in log['check']] or ['- Cleaning raised no questions. Still compare a few values with the source.']
    out += ['', '## What cleaning changed', '']
    out += [f'- {change}' for change in log['changes']] or ['- Nothing.']
    if meta.get('notes'):
        out += ['', '## Notes from the publisher', '']
        out += [f'{n}. {note}' for n, note in enumerate(meta['notes'], 1)]
    return '\n'.join(out) + '\n'


# Register

def register(folder, path, **details):
    """Add a checked row to the source register, or leave the register as it was."""
    record = read_json(folder / 'download.json')
    host = urlsplit(record['final_url']).hostname or ''
    if not details.get('jurisdiction'):
        for code, domains in dict(AB=('alberta.ca',), CA=('gc.ca', 'canada.ca')).items():
            if any(host == d or host.endswith('.' + d) for d in domains):
                details['jurisdiction'] = code
    if not details.get('jurisdiction'):
        raise DataError(f'{host} is not a known Alberta or federal site. Confirm the publisher and give --jurisdiction.')
    if not details.get('publisher') and host.endswith('statcan.gc.ca'):
        details['publisher'] = 'Statistics Canada'
    if not details.get('publisher'):
        raise DataError('Name the publisher with --publisher')
    try:
        snapshot = (folder / record['file']).resolve().relative_to(path.parent.resolve())
    except ValueError as error:
        raise DataError(f'Keep downloads inside {path.parent}, beside the register') from error
    row = dict(details, url=record['url'], retrieved=record['retrieved'],
               snapshot=snapshot.as_posix(), sha256=record['sha256'])
    before = path.read_bytes() if path.exists() else None
    text = before.decode('utf-8-sig') if before else ''
    header = next(csv.reader([text.splitlines()[0]])) if text.strip() else FIELDS
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=header, lineterminator='\n', extrasaction='ignore')
    if not text.strip():
        writer.writeheader()
    elif not text.endswith('\n'):
        buffer.write('\n')
    writer.writerow(row)
    path.write_bytes((before or b'') + buffer.getvalue().encode('utf-8'))
    if errors := check_register(path):
        path.unlink() if before is None else path.write_bytes(before)
        raise DataError('The register was left as it was.\n' + '\n'.join(errors))


def parser():
    result = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = result.add_subparsers(dest='step', required=True)
    p = steps.add_parser('search', help='find official datasets about a topic')
    p.add_argument('topic', nargs='+', help='a few words, such as: Alberta rent')
    p.add_argument('--limit', type=int, default=10, help='number of matches to show, 10 by default')

    p = steps.add_parser('download', help='save an original file and a record of where it came from')
    p.add_argument('source', help='direct HTTPS file link, or a Statistics Canada table such as 17-10-0005-01')
    p.add_argument('--raw', type=Path, default=Path('evidence/raw'), help='default: evidence/raw')

    p = steps.add_parser('clean', help='write a tidy CSV and a log of every change')
    p.add_argument('source', type=Path, help='CSV, TSV, XLSX or zip file, or a download folder')
    p.add_argument('--output', type=Path, required=True, help='folder for data.csv and cleaning.json')
    p.add_argument('--where', action='append', default=[], metavar='COLUMN=VALUE', help='keep matching rows')
    p.add_argument('--between', nargs=3, metavar=('COLUMN', 'FIRST', 'LAST'),
                   help='keep a range of periods, including both ends, such as: REF_DATE 2015 2025')
    p.add_argument('--columns', nargs='+', default=[], help='keep only these columns')
    p.add_argument('--key', nargs='+', default=[], help='columns that should identify one row')
    p.add_argument('--years-to-rows', action='store_true', help='turn columns named 2023, 2024 and so on into rows')
    p.add_argument('--header-row', type=int, default=1, help='row that holds the column names')
    p.add_argument('--last-row', type=int, help='last row of data, to leave out footnotes')
    p.add_argument('--member', help='file to read inside a zip file')
    p.add_argument('--sheet', help='sheet to read in a workbook')
    p.add_argument('--delimiter', help='character between cells, if the guess is wrong')
    p.add_argument('--decimal-comma', action='store_true', help='read 1,5 as one and a half')
    p.add_argument('--drop-duplicates', action='store_true', help='remove rows that repeat exactly')

    p = steps.add_parser('explain', help='describe cleaned data in plain language')
    p.add_argument('folder', type=Path, help='folder written by clean')
    p.add_argument('--value', help='number column to compare over time')
    p.add_argument('--period', help='date column')
    p.add_argument('--group', nargs='+', default=[], help='columns that separate the series')
    p.add_argument('--unit', help='unit of the value, if the data does not say')
    p.add_argument('--output', type=Path, help='write to this file instead of the screen')

    p = steps.add_parser('register', help='add a download to the source register')
    p.add_argument('folder', type=Path, help='folder written by download')
    p.add_argument('--register', type=Path, default=Path('evidence/sources.csv'))
    for name in FIELDS:
        if name not in {'url', 'retrieved', 'snapshot', 'sha256'}:
            p.add_argument(f'--{name}', required=name not in {'jurisdiction', 'publisher'})
    return result


def main(arguments=None):
    args = vars(parser().parse_args(arguments))
    step = args.pop('step')
    if step == 'search':
        print(show_results(*search(' '.join(args['topic']), args['limit'])))
    elif step == 'download':
        folder, state = download(args['source'], args['raw'])
        print({'new': 'Saved', 'unchanged': 'Already saved, and the source has not changed:',
               'revised': 'The source changed. Kept the earlier copy and saved the new one:'}[state],
              folder / read_json(folder / 'download.json')['file'])
    elif step == 'clean':
        source = args.pop('source')
        if source.is_dir():
            source = source / read_json(source / 'download.json')['file']
        output = args.pop('output')
        log = clean(source, output, **args)
        print(f'Wrote {log["rows_written"]} rows to {output / "data.csv"}')
        for title, lines in (('Changed', log['changes']), ('Check', log['check'])):
            for line in lines:
                print(f'{title}: {line}')
    elif step == 'explain':
        output = args.pop('output')
        text = explain(args.pop('folder'), **args)
        if output:
            output.write_text(text, encoding='utf-8')
            print(f'Wrote {output}')
        else:
            print(text, end='')
    else:
        path = args.pop('register')
        register(args.pop('folder'), path, **args)
        print(f'Added {args["id"]} to {path}')


if __name__ == '__main__':
    try:
        main()
    except (DataError, OSError, UnicodeError, zipfile.BadZipFile) as problem:
        sys.exit(str(problem))
