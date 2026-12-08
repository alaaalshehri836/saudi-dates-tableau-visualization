"""Step 2: clean + unify the raw export table -> data/processed/exports_clean.csv
Usage (from repo root): python scripts/clean_exports.py
"""
import re, pandas as pd, pycountry

df = pd.read_pickle('data/interim/raw_exports.pkl')

# --- 1. types: year as int, value/weight as numbers; drop the HS code (corrupted in 2025)
df['year'] = df['year'].astype(int)
df['value_sar'] = pd.to_numeric(df['value_sar'], errors='coerce')
df['weight_kg'] = pd.to_numeric(df['weight_kg'], errors='coerce')

# --- 2. normalize Arabic country names (tatweel, hamza forms, taa marbuta, spaces)
def norm_ar(s):
    s = str(s).replace('ـ', '')
    s = re.sub('[أإآ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', '', s).strip()
df['ar_key'] = df['country_ar'].map(norm_ar)

# --- 3. standardize English names (same country written several ways)
EN_FIX = {'KINGDOM OF BAHRAIN': 'BAHRAIN', 'STATE OF KUWAIT': 'KUWAIT', 'STATE OF QATAR': 'QATAR',
          'SULTANATE OF OMAN': 'OMAN', 'REPUBLIC OF YEMEN': 'YEMEN', 'U.S.A': 'UNITED STATES',
          'BOSNIA & HERZEGOVINA': 'BOSNIA AND HERZEGOVINA', 'TRINIDAD & TOBAGO': 'TRINIDAD AND TOBAGO',
          'REPUBLIC OF KOSOVO': 'KOSOVO', 'MACEDONIA': 'NORTH MACEDONIA', 'SWAZILAND': 'ESWATINI',
          'CONGO, THE DEMOCRATIC REPUBLIC': 'DR CONGO', 'BRUNEI DARUSSALAM': 'BRUNEI'}
df['country_en'] = df['country_en'].str.strip().replace(EN_FIX)

# --- 4. fill English names for 2025 using the Arabic->English pairs seen in 2016-2024
known = (df.dropna(subset=['country_en']).groupby('ar_key')['country_en']
           .agg(lambda s: s.mode()[0]).to_dict())
MANUAL_AR = {norm_ar('جزيرة ريونيون'): 'REUNION', norm_ar('جمهورية كونجو الديمقراطية'): 'DR CONGO'}  # only 2 names unmatched in 2025
df['country_en'] = df['country_en'].fillna(df['ar_key'].map({**known, **MANUAL_AR}))

# --- 5. ISO-3 codes so Tableau can place every country on the map
ISO_FIX = {'RUSSIAN FEDERATION': 'RUS', 'SOUTH KOREA': 'KOR', 'NORTH KOREA': 'PRK', 'SYRIA': 'SYR',
           'TAIWAN': 'TWN', 'TANZANIA': 'TZA', 'VIETNAM': 'VNM', 'VENEZUELA': 'VEN', 'MOLDOVA': 'MDA',
           'PALESTINE': 'PSE', 'KOSOVO': 'XKX', 'DR CONGO': 'COD', 'CONGO': 'COG', 'TURKEY': 'TUR',
           "COTE D'IVOIRE": 'CIV', 'BRUNEI': 'BRN', 'NETHERLANDS ANTILLES': 'ANT', 'CZECH REPUBLIC': 'CZE',
           'UNITED STATES': 'USA', 'IRAN': 'IRN', 'LAOS': 'LAO', 'BOLIVIA': 'BOL', 'CAPE VERDE': 'CPV'}
def iso3(name):
    if pd.isna(name): return None
    if name in ISO_FIX: return ISO_FIX[name]
    try: return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        try: return pycountry.countries.search_fuzzy(name)[0].alpha_3
        except LookupError: return None
df['iso3'] = df['country_en'].map(iso3)
df['country_en'] = df['country_en'].str.title()

# --- 6. unify product categories (HS 0804.10 split changed in 2021)
#   2016-2020: FRESH / STORED / OTHER     2021-2025: FRESH / PRESSED / OTHER DRIED
df['product'] = df['desc_en'].str.strip().map(lambda d: 'Fresh (Rutab)' if d == 'FRESH DATES' else 'Dried & Pressed')

# --- 7. one row per year x country x product; add region and tonnes
out = (df.groupby(['year', 'country_ar', 'ar_key', 'country_en', 'iso3', 'product'], dropna=False, as_index=False)
         [['value_sar', 'weight_kg']].sum())
# keep ONE Arabic + English name per ISO code (the most recent spelling), then re-aggregate
out = out.sort_values('year')
out['country_ar'] = out.groupby('iso3')['country_ar'].transform('last')
out['country_en'] = out.groupby('iso3')['country_en'].transform('last')
out = out.groupby(['year', 'country_ar', 'country_en', 'iso3', 'product'], as_index=False)[['value_sar', 'weight_kg']].sum()
out['weight_ton'] = (out['weight_kg'] / 1000).round(2)

print('rows', len(out), '| missing EN:', out.country_en.isna().sum(), '| missing ISO:', out.iso3.isna().sum())
print(out[out.country_en.isna()].country_ar.unique())
print(out[out.iso3.isna() & out.country_en.notna()].country_en.unique())

# --- 8. extra fields for Tableau: continent (filter), GCC flag, price per kg (SAR)
import pycountry_convert as pc
CONT = {'AF': 'Africa', 'AS': 'Asia', 'EU': 'Europe', 'NA': 'North America', 'SA': 'South America', 'OC': 'Oceania'}
def continent(iso):
    try: return CONT[pc.country_alpha2_to_continent_code(pycountry.countries.get(alpha_3=iso).alpha_2)]
    except Exception: return {'XKX': 'Europe', 'ANT': 'North America'}.get(iso)
out['continent'] = out['iso3'].map(continent)
out['gcc'] = out['iso3'].isin(['ARE', 'KWT', 'QAT', 'BHR', 'OMN'])
out['sar_per_kg'] = (out.value_sar / out.weight_kg).round(2)
# tiny shipments (samples/gifts) give absurd unit prices -> flag them, exclude only from price charts
out['price_outlier'] = ~out['sar_per_kg'].between(1, 100)
out = out[['year', 'country_en', 'country_ar', 'iso3', 'continent', 'gcc', 'product', 'value_sar', 'weight_kg', 'weight_ton', 'sar_per_kg', 'price_outlier']]
out.sort_values(['year', 'value_sar'], ascending=[True, False]).to_csv('data/processed/exports_clean.csv', index=False, encoding='utf-8-sig')
print('continent missing:', out.continent.isna().sum(), '| zero weight:', (out.weight_kg == 0).sum())
