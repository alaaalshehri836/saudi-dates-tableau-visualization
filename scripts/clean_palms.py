"""Step 4: NCPD 'Palms and Farms of the Kingdom' files (2016-2024) -> long, tidy CSVs.

Each year has a different layout, so every year gets its own small reader.
Usage (from repo root): python scripts/clean_palms.py data/raw/ncpd_palms
File names must end with the year, e.g. ncpd_palms_farms_2016.xlsx.
"""
import sys, glob, os, re, openpyxl, pandas as pd

# Arabic region -> English name used in production_regions.csv + ISO 3166-2
REGIONS = {'الرياض': ('Riyadh', 'SA-01'), 'مكة المكرمة': ('Makkah', 'SA-02'),
           'المدينة المنورة': ('Madinah', 'SA-03'), 'المنطقة الشرقية': ('Eastern Region', 'SA-04'),
           'القصيم': ('Qassim', 'SA-05'), 'حائل': ('Hail', 'SA-06'), 'تبوك': ('Tabuk', 'SA-07'),
           'الحدود الشماليه': ('Northern Borders', 'SA-08'), 'جازان': ('Jazan', 'SA-09'),
           'نجران': ('Najran', 'SA-10'), 'الباحة': ('Al-Baha', 'SA-11'), 'الجوف': ('Al-Jouf', 'SA-12'),
           'عسير': ('Aseer', 'SA-14')}

# Arabic variety -> English. Built from the ARABIC name on purpose: in 2017/2018/2021 the
# English column swaps Segae (صقعي) and Ajwa (عجوة). Names match production_varieties.csv.
VARIETIES = {'خلاص': 'Khalas', 'سكري أصفر': 'Yellow Sukkari', 'برني': 'Barni', 'برني المدينة': 'Barni Al Madina',
             'صفري': 'Sefri', 'حلوة': 'Hulwa', 'برحي': 'Barhi', 'صقعي': 'Segae', 'عجوة': 'Ajwa',
             'روثانة': 'Ruthana', 'سكري أحمر': 'Red Sukkari', 'خضري': 'Khodry', 'سري': 'Sari',
             'مكتومي': 'Maktomi', 'رزيز': 'Ruzeiz', 'نبتة علي': 'Nabtat Ali', 'نبتة سيف': 'Nabtat Seif',
             'شقراء': 'Shagra', 'سلج': 'Sullaj', 'شيشي': 'Shaishee', 'صفاوي': 'Safawi', 'بيض': 'Beidh',
             'مجهول (مجدول)': 'Medjool', 'ربيعة': 'Rabeaa', 'رشودية': 'Rushodia'}
OTHER = 'Other Types of Palm Trees'   # "أشجار النخيل الأخرى" / "أصناف تمور أخرى" / "... (توضح)"
TOTALS = ('الجملة', 'الإجمالي')


def rows(ws, start):
    """Non-empty data rows from row `start`, stopping at the Total row."""
    for r in ws.iter_rows(min_row=start, values_only=True):
        if r[0] is None: continue
        name = str(r[0]).strip()
        if name in TOTALS: break
        if not isinstance(r[1], (int, float)): continue   # header rows sit at different rows each year
        yield name, r


def read_regions(year, wb):
    out = []
    if year == 2016:   # trees, fruitful, area by irrigation (surface, drip) - no production
        for name, r in rows(wb.worksheets[0], 8):
            out.append(dict(region_ar=name, trees=r[1], fruitful_trees=r[2],
                            area_surface_irrigation=r[3], area_drip_irrigation=r[4]))
    elif year == 2017:  # area, trees, fruitful, production
        for name, r in rows(wb.worksheets[0], 2):
            out.append(dict(region_ar=name, cultivated_area=r[1], trees=r[2], fruitful_trees=r[3], production_ton=r[4]))
    elif year in (2018, 2021):  # trees, fruitful, production, sold
        for name, r in rows(wb.worksheets[0], 2):
            out.append(dict(region_ar=name, trees=r[1], fruitful_trees=r[2], production_ton=r[3], sold_ton=r[4]))
    elif year in (2023, 2024):  # trees, fruitful, production
        for name, r in rows(wb.worksheets[0], 2):
            out.append(dict(region_ar=name, trees=r[1], fruitful_trees=r[2], production_ton=r[3]))
    return out


def read_varieties(year, wb):
    if year in (2016, 2019): return []
    out = []
    for name, r in rows(wb.worksheets[1], 2):
        d = dict(variety_ar=name, variety=VARIETIES.get(name, OTHER if 'أخرى' in name else None),
                 trees=r[1], fruitful_trees=r[2], production_ton=r[3])
        if year in (2017, 2018, 2021): d['sold_ton'] = r[4]
        out.append(d)
    return out


def read_farms_2019(wb):
    """2019 file only has number of farms by farm size (number of palms)."""
    classes = ['<500', '500-999', '1000-1499', '1500-1999', '2000-4999', '5000-9999', '10000+']
    out = []
    for name, r in rows(wb.worksheets[0], 3):
        for i, c in enumerate(classes):
            out.append(dict(year=2019, region_ar=name, farm_size_palms=c, size_order=i + 1, farms=r[i + 1]))
    return out


def check_total(ws, start, col, value, label):
    """Compare our sum against the file's own Total row."""
    for r in ws.iter_rows(min_row=start, values_only=True):
        if r[0] and str(r[0]).strip() in TOTALS:
            assert abs(r[col] - value) < 1, f'{label}: {value} != total row {r[col]}'
            return


folder = sys.argv[1]
reg, var, farms = [], [], []
for path in glob.glob(os.path.join(folder, '*.xlsx')):
    m = re.search(r'(\d{4})\.xlsx$', path)
    if not m: continue
    year, wb = int(m.group(1)), openpyxl.load_workbook(path, data_only=True)
    if year == 2019:
        farms += read_farms_2019(wb); continue
    r = [dict(d, year=year) for d in read_regions(year, wb)]
    v = [dict(d, year=year) for d in read_varieties(year, wb)]
    check_total(wb.worksheets[0], 2, 1 if year != 2017 else 2, sum(d['trees'] for d in r), f'{year} regions')
    if v: check_total(wb.worksheets[1], 2, 1, sum(d['trees'] for d in v), f'{year} varieties')
    reg += r; var += v

# ---- regions time series
reg = pd.DataFrame(reg)
reg['region'] = reg.region_ar.map(lambda x: REGIONS[x][0]); reg['iso_3166_2'] = reg.region_ar.map(lambda x: REGIONS[x][1])
reg['region_ar'] = reg.region.map({'Riyadh': 'الرياض', 'Makkah': 'مكة المكرمة', 'Madinah': 'المدينة المنورة',
    'Eastern Region': 'المنطقة الشرقية', 'Qassim': 'القصيم', 'Hail': 'حائل', 'Tabuk': 'تبوك',
    'Northern Borders': 'الحدود الشمالية', 'Jazan': 'جازان', 'Najran': 'نجران', 'Al-Baha': 'الباحة',
    'Al-Jouf': 'الجوف', 'Aseer': 'عسير'})
reg['fruitful_pct'] = (reg.fruitful_trees / reg.trees * 100).round(1)
reg['kg_per_fruitful_tree'] = (reg.production_ton / reg.fruitful_trees * 1000).round(1)
reg['production_ton'] = reg.production_ton.round(2); reg['sold_ton'] = reg.sold_ton.round(2)
cols = ['year', 'region', 'region_ar', 'iso_3166_2', 'trees', 'fruitful_trees', 'production_ton', 'sold_ton',
        'fruitful_pct', 'kg_per_fruitful_tree', 'cultivated_area', 'area_surface_irrigation', 'area_drip_irrigation']
reg = reg[cols].sort_values(['year', 'region'])

# ---- varieties time series
var = pd.DataFrame(var)
assert var.variety.notna().all(), var[var.variety.isna()]
var['production_ton'] = var.production_ton.round(2); var['sold_ton'] = var.sold_ton.round(2)
var['share_pct'] = (var.production_ton / var.groupby('year').production_ton.transform('sum') * 100).round(2)
var['kg_per_fruitful_tree'] = (var.production_ton / var.fruitful_trees * 1000).round(1)
# classification changed in 2023 (Barni split into Barni + Barni Al Madina, 6 varieties replaced)
var['classification'] = var.year.map(lambda y: '2023+ list' if y >= 2023 else '2017-2021 list')
var = var[['year', 'variety', 'variety_ar', 'trees', 'fruitful_trees', 'production_ton', 'sold_ton',
           'share_pct', 'kg_per_fruitful_tree', 'classification']].sort_values(['year', 'production_ton'], ascending=[True, False])

# ---- farms 2019
farms = pd.DataFrame(farms)
farms['region'] = farms.region_ar.map(lambda x: REGIONS[x][0])
farms['region_ar'] = farms.region.map(dict(zip(reg.region, reg.region_ar)))
farms = farms[['year', 'region', 'region_ar', 'farm_size_palms', 'size_order', 'farms']]

os.makedirs('data/processed', exist_ok=True)
reg.to_csv('data/processed/palms_regions_2016_2024.csv', index=False, encoding='utf-8-sig')
var.to_csv('data/processed/palms_varieties_2017_2024.csv', index=False, encoding='utf-8-sig')
farms.to_csv('data/processed/palm_farms_by_size_2019.csv', index=False, encoding='utf-8-sig')
print(reg.groupby('year')[['trees', 'fruitful_trees', 'production_ton']].sum().round(0))
print(len(reg), 'region rows |', len(var), 'variety rows |', len(farms), 'farm rows')
