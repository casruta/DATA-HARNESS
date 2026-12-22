"""Rebuild the tables, claims and chart from the clean data.

Run from the harness root with: python examples/alberta-rent/build.py
In a project that keeps the harness in docs/, the script uses docs/ instead.
"""
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
HARNESS = HERE / 'docs' if (HERE / 'docs').is_dir() else HERE.parents[1]
sys.path.insert(0, str(HARNESS / 'tools'))
from check_claims import claim  # noqa: E402

START, END = 2015, 2025
SERIES = {
    'rent': dict(metric='Rent component of the Consumer Price Index', unit='index, 2002=100',
                 period_basis='annual average', coverage='rented dwellings'),
    'all-items': dict(metric='All-items Consumer Price Index', unit='index, 2002=100',
                      period_basis='annual average', coverage='all consumer products in the basket'),
    'population': dict(metric='Population', unit='persons',
                       period_basis='July 1 of each year', coverage='all ages and genders'),
}


def load(name):
    with (HERE / 'data' / name / 'data.csv').open(encoding='utf-8', newline='') as stream:
        rows = {int(row['ref_date']): float(row['value']) for row in csv.DictReader(stream)}
    if sorted(rows) != list(range(2010, END + 1)):
        raise SystemExit(f'{name}: expected one value for each year from 2010 to {END}')
    return rows


def growth(name, start, end):
    return 100 * (DATA[name][end] / DATA[name][start] - 1)


def observation(name, year):
    # Statistics Canada calls the 2024 and 2025 population estimates "updated postcensal".
    status = 'revised' if name == 'population' and year >= 2024 else 'observed'
    value = DATA[name][year]
    return dict(SERIES[name], geography='Alberta', denominator='none', prices='none', year=year,
                status=status, source=f'data/{name}/data.csv, ref_date={year}',
                value=int(value) if name == 'population' else value)


def table(name, header, rows):
    with (HERE / 'tables' / name).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def compare(start, end):
    rent, people = growth('rent', start, end), growth('population', start, end)
    return [start, end, f'{rent:.1f}', f'{people:.1f}', 'rent' if rent > people else 'population']


def draw():
    years = range(START, END + 1)
    lines = [('rent', 'Rent prices', '#1A3A6E', '-', 'o', 6),
             ('population', 'Population', '#B23F15', '--', 's', -6)]
    with plt.style.context(HARNESS / 'styles' / 'velocity.mplstyle'):
        fig, ax = plt.subplots()
        fig.get_layout_engine().set(h_pad=0.13)
        fig.suptitle('Rent prices and population in Alberta', x=0.03, ha='left')
        ax.set_title('Change since 2015, in percent', fontsize=11.52, fontweight='normal',
                     color='#5E5F66')
        ax.axhline(0, color='#5E5F66', linewidth=1)
        for name, label, colour, stroke, marker, nudge in lines:
            values = [growth(name, START, year) for year in years]
            ax.plot(years, values, color=colour, linestyle=stroke, marker=marker)
            ax.annotate(f'{label}\n+{values[-1]:.1f}%', (END, values[-1]), xytext=(9, nudge),
                        textcoords='offset points', va='center', fontsize=10.8,
                        bbox=dict(facecolor='#F7F4ED', edgecolor='none', pad=1))
        ax.set_xlim(START - 0.3, END + 2.7)
        ax.set_ylim(-5, 30)
        ax.set_xticks(range(START, END + 1, 2))
        ax.set_yticks(range(0, 31, 10), ['0%', '+10%', '+20%', '+30%'])
        fig.supxlabel('Source: Statistics Canada, 18-10-0005-01 (rent index,\n'
                      'annual average) and 17-10-0005-01 (July 1 population)',
                      x=0.03, ha='left', fontsize=9.36, fontfamily='monospace', color='#5E5F66')
        fig.savefig(HERE / 'figures' / 'rent-population.png', metadata={'Software': None})
        plt.close(fig)


DATA = {name: load(name) for name in SERIES}

if __name__ == '__main__':
    table('growth-since-2015.csv',
          ['year', 'rent_index', 'population', 'all_items_index', 'rent_change_percent',
           'population_change_percent', 'all_items_change_percent'],
          [[year, DATA['rent'][year], int(DATA['population'][year]), DATA['all-items'][year],
            *(f'{growth(name, START, year):.1f}' for name in ('rent', 'population', 'all-items'))]
           for year in range(START, END + 1)])
    header = ['start', 'end', 'rent_change_percent', 'population_change_percent', 'faster']
    table('by-start-year.csv', header, [compare(year, END) for year in range(2010, 2021)])
    table('by-end-year.csv', header, [compare(START, year) for year in range(START + 1, END + 1)])
    pairs = [dict(key=f'{name}-{start}-{end}', a=observation(name, start), b=observation(name, end))
             for name, start, end in [('rent', 2015, 2025), ('population', 2015, 2025),
                                      ('all-items', 2015, 2025), ('rent', 2015, 2023),
                                      ('population', 2015, 2023), ('rent', 2019, 2025),
                                      ('population', 2019, 2025), ('rent', 2015, 2021),
                                      ('rent', 2015, 2024), ('rent', 2021, 2022),
                                      ('rent', 2022, 2023), ('rent', 2023, 2024),
                                      ('rent', 2024, 2025)]]
    claims = [claim(**pair) for pair in pairs]
    for name, content in [('observations.json', pairs), ('claims.json', claims)]:
        (HERE / name).write_text(json.dumps(content, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (HERE / 'headlines.txt').write_text(''.join(c['headline'] + '\n' for c in claims), encoding='utf-8')
    draw()
