# Saudi Dates Project — Data Preparation Notes

## Sources
| File | Source | Coverage |
|---|---|---|
| `exports_clean.csv` | NCPD – annual date-export Excel files (10 files) | 2016–2025, 1,928 rows, 158 countries in total |
| `khalas_sukkari_by_region.csv` | GASTAT – Agricultural Statistics 2024, sheets 5-3, 5-4 | 13 regions × 2023–2024 × (Khalas / Yellow Sukkari), 52 rows |
| `data/interim/production_regions.csv` (intermediate, not committed) | GASTAT – Agricultural Statistics 2024, sheets 5-1, 5-3, 5-4 | 13 regions × 2023–2024 × (All / Khalas / Yellow Sukkari) |
| `data/interim/production_varieties.csv` (intermediate, not committed) | GASTAT – Agricultural Statistics 2024, sheet 5-2 | 20 varieties × 2023–2024 (national level only) |
| `palms_regions_2016_2024.csv` | NCPD – "Palms and Farms of the Kingdom" (yearly Excel files) | 13 regions × 2016, 2017, 2018, 2021, 2023, 2024 (78 rows) |
| `palms_varieties_2017_2024.csv` | NCPD – same files, varieties sheet | ~20 varieties × 2017, 2018, 2021, 2023, 2024 (100 rows) |
| `palm_farms_by_size_2019.csv` | NCPD – 2019 file (farm counts only) | 13 regions × 7 farm-size classes (91 rows) |
| `food_security_kpi.csv` | GASTAT – Food Security Statistics 2024 | Dates self-sufficiency: 121% (2024), 119% (2023); per-capita supply |

## Cleaning steps — exports
1. **Different layouts:** 2016–2020 had 5 blank rows above the header; 2025 had a different column order. The header row was detected automatically and columns were read by position (the 2024 file also mislabels its country columns).
2. **Missing English names (2025):** filled from the Arabic→English pairs found in 2016–2024, after normalizing the Arabic text (removed tatweel, unified أ/إ/آ→ا, ى→ي, ة→ه, removed spaces). 2 names were mapped by hand (Réunion, DR Congo).
3. **Duplicate spellings:** merged variants such as "KINGDOM OF BAHRAIN"/"BAHRAIN", "U.S.A", "BOSNIA & HERZEGOVINA"; one Arabic and one English name kept per country.
4. **ISO-3 codes** added so Tableau can map every country (all 1,928 rows matched; checked by hand).
5. **HS code dropped:** in 2025 it is corrupted (sequential 08041010, 08041011… from a mistaken drag-fill in Excel). Product type taken from the description instead.
6. **Product categories unified:** the classification changed in 2021 (Stored/Other → Pressed/Other dried), so two consistent groups are used: `Fresh (Rutab)` and `Dried & Pressed`.
7. Aggregated to one row per year × country × product. **Yearly totals unchanged** (2025 = 1,938,047,196 SAR, the same figure NCPD publishes).
8. **Outlier flag:** 55 tiny shipments (samples/gifts) have unrealistic unit prices (outside 1–100 SAR/kg). Flagged in `price_outlier`, not deleted. They make up 0.03% of value; exclude them only from price-per-kg charts.

## Cleaning steps — production
1. Wide tables with 3-row headers reshaped into long format (one row per region/variety × year).
2. "Total" and "Source" rows removed (Tableau calculates totals itself). Sums checked against the sheet's own Total: 37,565,146 trees, 1,922,932.53 t (2024).
3. Arabic region names and ISO 3166-2 codes added (SA-01 … SA-14).
4. Derived fields: `fruitful_pct`, `ton_per_fruitful_tree`, `share_pct`.
5. **Limitation:** sheet 5-2 is national-level only, despite its title. Only Khalas and Sukkari can be broken down by region.

## Cleaning steps — NCPD palms & farms (2016–2024)
1. **Seven files, five layouts.** Each year was read with its own reader; header rows were skipped by detecting the first numeric row. File years were identified by their NCPD file id, since the file names don't contain the year.
2. **What each year contains:**
   | Year | Trees & fruitful | Production | Sold | Other |
   |---|---|---|---|---|
   | 2016 | ✓ | ✗ | ✗ | area by irrigation (surface / drip); governorate sheets (not used) |
   | 2017 | ✓ | ✓ | varieties only | cultivated area |
   | 2018, 2021 | ✓ | ✓ | ✓ | — |
   | 2019 | ✗ | ✗ | ✗ | number of farms by size only → `palm_farms_by_size_2019.csv` |
   | 2023, 2024 | ✓ | ✓ | ✗ | — |
   **2020 and 2022 are not published by NCPD.** Line charts must not imply continuous yearly data (use markers on each point and a note).
3. **Translation error fixed:** in 2017, 2018 and 2021 the English column labels Segae (صقعي) as "Ajwa" and Ajwa (عجوة) as "Segae". English names were therefore assigned from the **Arabic** name.
4. Region names mapped to the same English names and ISO codes as `production_regions.csv`, so filters work across sources.
5. **Validation:** every year's sum of regions and varieties matches the file's own Total row. 2023 and 2024 match GASTAT exactly (0 difference), confirming the two sources are consistent.
6. **Variety list changed in 2023:** Barni was split into Barni + Barni Al Madina, and Red Sukkari, Maktomi, Nabtat Ali, Nabtat Seif, Shagra and Sullaj were replaced by Safawi, Beidh, Medjool, Rabeaa and Rushodia (column `classification`). Compare Khalas, Sukkari, Barhi, Sefri, Ajwa etc. over time, but **not** Barni or "Other".
7. **Break in the series between 2021 and 2023:** the national total is smooth (36.1M → 37.2M trees), but some regions jump in ways that are unlikely in two years (Al-Jouf −40%, Makkah −34%, Qassim +25%, Madinah +23%). This most likely reflects a change in survey method. Use regional trends with caution and mention it in the report.

## Column dictionary
**exports_clean.csv:** `year` (temporal) · `country_en`, `country_ar` (categorical/geographic) · `iso3` (geographic) · `continent` (categorical) · `gcc` (boolean) · `product` (categorical) · `value_sar`, `weight_kg`, `weight_ton`, `sar_per_kg` (quantitative) · `price_outlier` (boolean)

**khalas_sukkari_by_region.csv** (and the intermediate production_regions.csv): `year` · `region`, `region_ar`, `iso_3166_2` (geographic) · `variety` · `trees`, `fruitful_trees`, `production_ton`, `fruitful_pct`, `ton_per_fruitful_tree` (quantitative)

**production_varieties.csv:** `year` · `variety` · `trees`, `fruitful_trees`, `production_ton`, `share_pct`

**palms_regions_2016_2024.csv:** `year` · `region`, `region_ar`, `iso_3166_2` · `trees`, `fruitful_trees`, `production_ton`, `sold_ton`, `fruitful_pct`, `kg_per_fruitful_tree`, `cultivated_area` (2017), `area_surface_irrigation`, `area_drip_irrigation` (2016). Empty = not published that year.

**palms_varieties_2017_2024.csv:** `year` · `variety`, `variety_ar` · `trees`, `fruitful_trees`, `production_ton`, `sold_ton`, `share_pct`, `kg_per_fruitful_tree` · `classification`

**palm_farms_by_size_2019.csv:** `year` · `region`, `region_ar` · `farm_size_palms` (ordinal: <500 … 10000+), `size_order` · `farms`

**food_security_kpi.csv:** `year` · `self_sufficiency_pct` · `per_capita_kg` · `source`

## Reproduce
Run from the repository root:
```
pip install -r requirements.txt
python scripts/load_raw.py data/raw/ncpd_exports
python scripts/clean_exports.py
python scripts/clean_production.py data/raw/gastat/gastat_agricultural_statistics_2024_en.xlsx
python scripts/clean_palms.py data/raw/ncpd_palms
```
Outputs are written to `data/processed/` (intermediate files to `data/interim/`, which is not committed).
`food_security_kpi.csv` is not produced by a script: its two values were transcribed by hand from the GASTAT Food Security Statistics 2024 report.
