"""Alberta CPI Rent vs July 1 population, from the original zips. Run from the project root."""
import csv, io, zipfile
from decimal import Decimal as D
P='evidence/raw/2026-12-22-fe0199629d63/17100005-eng.zip'
C='evidence/raw/2026-12-22-9b52900a2fc2/18100005-eng.zip'
OUT='work/check/'
def load(z, member, want, uom):
    out={}
    with zipfile.ZipFile(z) as a, a.open(member) as f:
        for r in csv.DictReader(io.TextIOWrapper(f,'utf-8-sig',newline='')):
            if all(r[k]==v for k,v in want.items()):
                y=int(r['REF_DATE'])
                assert y not in out, ('duplicate',y)
                assert (r['UOM'],r['SCALAR_FACTOR'],r['STATUS'],r['SYMBOL'],r['TERMINATED'])==(uom,'units','','',''), r
                out[y]=D(r['VALUE'])
    assert set(range(2010,2026))<=set(out)
    return out
pop=load(P,'17100005.csv',{'GEO':'Alberta','Gender':'Total - gender','Age group':'All ages'},'Persons')
cpi=lambda p:load(C,'18100005.csv',{'GEO':'Alberta','Products and product groups':p},'2002=100')
rent,allit=cpi('Rent'),cpi('All-items')
pct=lambda s,a,b:(s[b]/s[a]-1)*100
H=D('0.05')
def row(a,b):
    r,p=pct(rent,a,b),pct(pop,a,b)
    lo=((rent[b]-H)/(rent[a]+H)-1)*100; hi=((rent[b]+H)/(rent[a]-H)-1)*100
    return [a,b,rent[a],rent[b],pop[a],pop[b],f'{r:.3f}',f'{p:.3f}',f'{r-p:.3f}',
            'rent' if r>p else 'population' if p>r else 'equal', f'{lo:.3f}',f'{hi:.3f}',
            'yes' if (lo>p)==(hi>p) else 'no']
head=['start','end','rent_start','rent_end','pop_start','pop_end','rent_pct','pop_pct','gap_points','faster','rent_pct_low_rounding','rent_pct_high_rounding','sign_robust_to_rounding']
def save(n,h,rows):
    with open(OUT+n,'w',newline='') as f:
        w=csv.writer(f); w.writerow(h); w.writerows(rows)
    print(n); [print(*x) for x in [h]+rows]
save('by_start_year.csv',head,[row(y,2025) for y in range(2010,2021)])
save('by_end_year.csv',head,[row(2015,y) for y in range(2016,2026)])
be=pop[2015]*rent[2025]/rent[2015]
save('headline.csv',['measure','value'],[
 ['rent_pct_2015_2025',f'{pct(rent,2015,2025):.3f}'],['pop_pct_2015_2025',f'{pct(pop,2015,2025):.3f}'],
 ['gap_points',f'{pct(rent,2015,2025)-pct(pop,2015,2025):.3f}'],
 ['all_items_pct_2015_2025',f'{pct(allit,2015,2025):.3f}'],
 ['break_even_pop_2025',f'{be:.1f}'],['actual_pop_2025',pop[2025]],
 ['break_even_minus_actual',f'{be-pop[2025]:.1f}'],['break_even_above_actual_pct',f'{(be/pop[2025]-1)*100:.3f}'],
 ['rent_relative_to_all_items_pct',f'{((rent[2025]/rent[2015])/(allit[2025]/allit[2015])-1)*100:.3f}']])
