# Saudi Dates: From Local Production to Global Markets & Food Security

An interactive **Tableau** project that follows Saudi dates from the farm to export markets. It is built on official Saudi open data from the National Center for Palms and Dates (NCPD) and the General Authority for Statistics (GASTAT).

Group project for **DS3302 – Data Visualization** (December 2026). This repository documents the full project, and separates my own work (data pipeline and production map) from my teammates' work.

![Overview dashboard](images/overview_dashboard.jpg)

---

## Project Overview

Dates are one of Saudi Arabia's main crops and a growing non-oil export, linked to Vision 2030's goals of economic diversification and food security. The project combines production, export and food-security data into one Tableau Story with coordinated, interactive views.

**Main question:** How do Saudi Arabia's date-production patterns and export performance show the sector's role in agriculture and food security?

## Project Objectives

- Show **where** dates are produced in Saudi Arabia, and whether production is concentrated or evenly spread.
- Show whether regions **specialise** in particular varieties (Khalas vs Yellow Sukkari).
- Compare **regional production and palm productivity**.
- Show **where Saudi dates are exported**, and how market concentration changed over time.
- Track **export value and price per kilogram** from 2016 to 2025.
- Summarise the **self-sufficiency rate** as a food-security indicator.

## Dataset Description

All data comes from official Saudi sources. The 18 original Excel files are in [`data/raw/`](data/raw/), and the cleaned files used in Tableau are in [`data/processed/`](data/processed/).

| Processed file | Source | Rows | Content | Used in Tableau |
|---|---|---|---|---|
| `exports_clean.csv` | NCPD | 1,928 | Exports by year, destination country (158 in total) and product type, 2016–2025 | Yes |
| `palms_regions_2016_2024.csv` | NCPD | 78 | Trees, fruitful trees and production by region (13 regions × 6 published years) | Yes |
| `khalas_sukkari_by_region.csv` | GASTAT | 52 | Khalas and Yellow Sukkari production by region, 2023–2024 | Yes |
| `food_security_kpi.csv` | GASTAT | 2 | Date self-sufficiency (%) and per-capita supply, 2023–2024 | Yes |
| `palms_varieties_2017_2024.csv` | NCPD | 100 | Trees and production by variety (national level) | Prepared, not used |
| `palm_farms_by_size_2019.csv` | NCPD | 91 | Number of farms by farm size, 2019 | Prepared, not used |

The data covers four types: **temporal** (year), **geographic** (region, country, continent), **categorical** (variety, product type, GCC membership) and **quantitative** (production, trees, export value and weight, price per kg, self-sufficiency).

## Data Collection

- Downloaded **10 annual export files** (2016–2025) and **7 "Palms and Farms of the Kingdom" files** from the [NCPD statistics portal](https://ncpd.gov.sa/ar/statistics).
- Downloaded the **Agricultural Statistics 2024** workbook from GASTAT (sheets 5-1 to 5-4: palms and production by region and by variety).
- Took the self-sufficiency figures from the GASTAT **Food Security Statistics 2024** report.
- Checked each source against the project's requirements (at least 100 records, at least three data types) before building any chart.

## Data Cleaning & Preprocessing

The raw files were cleaned with Python (pandas, openpyxl). Full details are in [`docs/DATA_NOTES.md`](docs/DATA_NOTES.md).

**Export files (NCPD, 10 files)**
- **Different layouts:** some years have blank rows above the header, and 2025 has a different column order. The header row is detected automatically, and columns are read by position.
- **Missing English country names in 2025:** filled from the Arabic–English pairs in 2016–2024, after normalising the Arabic text (tatweel, hamza forms, taa marbuta). Two names were mapped by hand.
- **Duplicate spellings:** merged variants such as "KINGDOM OF BAHRAIN" / "BAHRAIN" and "U.S.A" / "UNITED STATES".
- **ISO-3 codes and continents** added, so Tableau can place every destination (all rows matched).
- **Corrupted HS-code column in 2025** (sequential values from an Excel drag-fill): dropped. Product type was taken from the description instead.
- **Product categories changed in 2021:** unified into *Fresh (Rutab)* and *Dried & Pressed*.
- **Price outliers:** 55 tiny shipments (0.03% of value) with unit prices outside 1–100 SAR/kg were **flagged, not deleted**.

**Palm files (NCPD, 7 files)**
- Five different layouts across seven years, so each year has its own reader.
- **Translation error in the source:** in 2017, 2018 and 2021 the English labels of Ajwa and Segae are swapped. English names were therefore assigned from the Arabic names.
- Documented gaps: NCPD did not publish 2020 or 2022, the 2016 file has no production, and the 2019 file has farm counts only. **Missing years were not estimated.**

**GASTAT workbook**
- Wide tables with multi-row headers were reshaped into long format (one row per region and year).

**Validation**
- Every total was checked against the source file's own total row.
- The 2025 export total (SAR 1,938,047,196) matches the figure NCPD publishes.
- NCPD and GASTAT production figures for 2023 and 2024 match exactly.

## Data Preparation

- **One file per level of detail** (country, region, variety). Joining them would repeat values and inflate totals.
- **Region names and ISO 3166-2 codes unified** across NCPD and GASTAT, so filters and actions work across sources.
- **Derived fields** added: price per kg, fruitful-tree %, kg per fruitful tree, variety share.
- A [data guide](docs/DATA_NOTES.md) explaining every file, column and cleaning step was written for the team.

### Reproduce

```bash
pip install -r requirements.txt
python scripts/load_raw.py data/raw/ncpd_exports
python scripts/clean_exports.py
python scripts/clean_production.py data/raw/gastat/gastat_agricultural_statistics_2024_en.xlsx
python scripts/clean_palms.py data/raw/ncpd_palms
```

Running these scripts reproduces the processed files **byte for byte**, including the four CSVs embedded in the Tableau workbook.

## Tableau Visualization

The workbook ([`tableau/Saudi-Dates-Visualization.twbx`](tableau/Saudi-Dates-Visualization.twbx), Tableau Desktop 2026.2) contains six worksheets, three dashboards and a six-point Story: *Overview → Local Production → Global Trade → Food Security*.

### Production Map and Variety by Region (my visualization)

![Production map and variety by region](images/production_map_and_variety.jpg)

**Production Map**
- A choropleth map of Saudi regions, filtered to **2024**.
- **Colour:** a sequential single-hue scale encodes production in tons; darker means more production.
- **Labels:** only regions producing at least 200,000 tons are labelled with their share, to avoid overlapping text in small regions.
- **Tooltips:** production, number of trees, % fruitful trees and kg per fruitful tree.

**Variety by Region**
- A horizontal stacked bar chart showing the share of Khalas and Yellow Sukkari in each region's production.
- **Linked by a filter action:** selecting a region on the map filters the bar chart (overview first, details on demand).

**Calculated fields**

| Field | Formula | Purpose |
|---|---|---|
| `Country` | `"Saudi Arabia"` | Places the regions inside Saudi Arabia for geocoding |
| `Map Label` | `IF SUM([production_ton]) >= 200000 THEN ATTR([region]) + CHAR(10) + STR(ROUND(SUM([production_ton]) / TOTAL(SUM([production_ton])) * 100, 1)) + "%" END` | Labels the main regions with their share of national production |
| `Share of Region` | `SUM([production_ton (khalas_sukkari_by_region.csv)]) / SUM([production_ton])` | Variety share within each region, combining the two related tables |

The palm and variety tables are connected with a Tableau **relationship** on `region` and `year`, not a join, so regional totals are not duplicated.

### Teammates' visualizations

| | |
|---|---|
| ![Regional production](images/regional_production_bar.png) **Regional production and palm productivity**: bar chart, colour = kg per fruitful tree | ![Export destinations](images/export_destinations_treemap.png) **Export destinations**: treemap by country and continent, with a Top-5 market-share indicator |
| ![Export value vs price](images/export_value_vs_price.png) **Export value vs price per kg**: dual-axis line chart, 2016–2025 | ![Food security KPI](images/food_security_kpi.png) **Self-sufficiency KPI**: 121% in 2024 vs 119% in 2023 |

## My Contributions

I led the **data phase** of the project and built its **first visualization**:

- **Data collection:** identified and downloaded the 18 source files from NCPD and GASTAT, and checked them against the project requirements.
- **Data cleaning & preprocessing:** built the Python pipeline in [`scripts/`](scripts/) that standardises the files, fixes source errors (corrupted HS codes, swapped variety labels, inconsistent country names), flags outliers and documents gaps.
- **Data preparation & validation:** produced the cleaned CSV files used by the whole team, validated every total against official figures, and wrote the [data guide](docs/DATA_NOTES.md) for my teammates.
- **Production Map + Variety by Region:** designed the choropleth map, the linked stacked bar chart, the three calculated fields, the table relationship and the region-click filter action (Dashboard 1).
- **Report:** wrote the Introduction and Data Overview section (data sources, cleaning and limitations).

The Python scripts were written with the help of an AI coding assistant (Claude), under my direction and review.

**Teammates' work (not mine):** Layan Shawbaq – export value and price chart; Bayader Al-Faifi – export-destination treemap and market-concentration fields; Maather Al-Harthi – regional production and productivity chart; Dorar Al-Sharif – food-security KPI, overview dashboard, Story assembly and report compilation.

## Tools & Technologies

- **Python 3**: pandas, openpyxl, pycountry, pycountry-convert
- **Tableau Desktop 2026.2**: calculated fields, table calculations, LOD expressions, relationships, dashboard filter actions, Story
- **Data sources**: NCPD Statistics Portal, GASTAT Agricultural Statistics 2024, GASTAT Food Security Statistics 2024

## Project Results & Insights

**Local production (2024)**
- Production is **concentrated**: Qassim (30.4%), Riyadh (23.8%), Madinah (18.0%) and Eastern Region (13.6%) produce **86%** of Saudi dates (1.92 million tons in total).
- **Regions specialise:** Yellow Sukkari is 62.86% of Qassim's production, while Khalas is 78.65% of the Eastern Region's and 57.35% of Riyadh's.
- The number of palm trees rose from 28.6 million (2016) to 37.6 million (2024).

**Global trade**
- Export value grew **3.3 times**, from SAR 584 million (2016) to SAR 1.94 billion (2025). Exported weight grew from 135,881 to 407,661 tons.
- Importing countries increased from 111 to 127. The UAE is the largest market (31.1% in 2025).
- The top-5 market share fell from 58.7% to 52.7%: export markets are becoming **more diversified**.

**Food security**
- Date self-sufficiency rose from **119% (2023) to 121% (2024)**: production covers domestic demand with a surplus.

**Limitations:** NCPD palm data is missing for 2020 and 2022 (and 2019 has farm counts only); some regional figures jump between 2021 and 2023, likely due to a change in survey method; and variety-by-region data covers only Khalas and Yellow Sukkari for 2023–2024.

## Repository Structure

```
├── data/
│   ├── raw/            # 18 original Excel files (NCPD, GASTAT) + source notes
│   └── processed/      # cleaned CSV files (4 used in Tableau)
├── docs/DATA_NOTES.md  # data guide: sources, cleaning steps, column dictionary
├── images/             # dashboard and chart screenshots
├── scripts/            # Python cleaning pipeline
├── tableau/            # Tableau packaged workbook (.twbx)
└── requirements.txt
```

## Sources

- National Center for Palms and Dates (NCPD) – [Statistics portal](https://ncpd.gov.sa/ar/statistics)
- General Authority for Statistics (GASTAT) – [Agricultural Statistics](https://www.stats.gov.sa/en/statistics-tabs/-/categories/124583?category=124583&tab=436312)
- GASTAT – [Food Security Statistics 2024](https://www.stats.gov.sa/documents/20117/2435281/Food%2BSecurity%2BStatistics%2B2024%2BEN.pdf/77e7f7ec-e9e1-b025-e5ef-252d45a41ead?t=1765430075174)
