"""Step 3: reshape GASTAT palm sheets (wide, multi-row headers) into long tables.
Usage (from repo root): python scripts/clean_production.py data/raw/gastat/gastat_agricultural_statistics_2024_en.xlsx
"""
import sys, openpyxl, pandas as pd
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)

def read_palm_sheet(name, key):
    """Sheets 5-x: rows = region/variety, cols = [2023: trees, fruitful, prod][2024: same]. Data starts row 6."""
    out = []
    for r in wb[name].iter_rows(min_row=6, values_only=True):
        if r[0] is None or str(r[0]).startswith('Source') or str(r[0]).strip().lower() == 'total':
            continue  # skip footer + Total row (Tableau computes totals itself)
        for year, off in [(2023, 1), (2024, 4)]:
            out.append({key: str(r[0]).strip(), 'year': year, 'trees': r[off],
                        'fruitful_trees': r[off + 1], 'production_ton': round(r[off + 2], 2)})
    return pd.DataFrame(out)

REG = {  # English name -> (Arabic name, ISO 3166-2 code)
 'Riyadh': ('الرياض', 'SA-01'), 'Makkah': ('مكة المكرمة', 'SA-02'), 'Madinah': ('المدينة المنورة', 'SA-03'),
 'Eastern Region': ('المنطقة الشرقية', 'SA-04'), 'Qassim': ('القصيم', 'SA-05'), 'Hail': ('حائل', 'SA-06'),
 'Tabuk': ('تبوك', 'SA-07'), 'Northern Borders': ('الحدود الشمالية', 'SA-08'), 'Jazan': ('جازان', 'SA-09'),
 'Najran': ('نجران', 'SA-10'), 'Al-Baha': ('الباحة', 'SA-11'), 'Al-Jouf': ('الجوف', 'SA-12'), 'Aseer': ('عسير', 'SA-14')}

# table A: region level -> All varieties + Khalas + Yellow Sukkari (for map + region drill-down)
parts = []
for sheet, var in [('5-1', 'All varieties'), ('5-3', 'Khalas'), ('5-4', 'Yellow Sukkari')]:
    d = read_palm_sheet(sheet, 'region'); d['variety'] = var; parts.append(d)
reg = pd.concat(parts, ignore_index=True)
reg['region_ar'] = reg['region'].map(lambda x: REG[x][0]); reg['iso_3166_2'] = reg['region'].map(lambda x: REG[x][1])
reg['fruitful_pct'] = (reg.fruitful_trees / reg.trees * 100).round(1)
reg['ton_per_fruitful_tree'] = (reg.production_ton / reg.fruitful_trees).round(4)
reg = reg[['year', 'region', 'region_ar', 'iso_3166_2', 'variety', 'trees', 'fruitful_trees', 'production_ton', 'fruitful_pct', 'ton_per_fruitful_tree']]

# table B: national level by variety (the sheet is national only despite its title)
var = read_palm_sheet('5-2', 'variety')
var['variety'] = var['variety'].replace({'rushodia': 'Rushodia', 'Majhool (Medjool)': 'Medjool'})
var['share_pct'] = (var.production_ton / var.groupby('year').production_ton.transform('sum') * 100).round(2)

import os; os.makedirs('data/interim', exist_ok=True)
reg.to_csv('data/interim/production_regions.csv', index=False, encoding='utf-8-sig')
var.to_csv('data/interim/production_varieties.csv', index=False, encoding='utf-8-sig')
# file used in Tableau: Khalas and Yellow Sukkari rows only (variety-by-region detail)
reg[reg.variety != 'All varieties'].to_csv('data/processed/khalas_sukkari_by_region.csv', index=False, encoding='utf-8-sig')
# checks vs. the sheet's own Total row (2024: 37,565,146 trees, 1,922,932.53 t)
a = reg[(reg.variety == 'All varieties') & (reg.year == 2024)]
print('regions 2024:', a.trees.sum(), round(a.production_ton.sum(), 2), '| varieties 2024:', var[var.year == 2024].production_ton.sum().round(2))
print(len(reg), 'region rows,', len(var), 'variety rows')
