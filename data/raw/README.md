# Raw data

Original files as downloaded from official Saudi sources. They are kept unchanged; only the file names were changed so that each file shows its source and year (the NCPD downloads have coded names with no year in them).

| Folder | Source | Files |
|---|---|---|
| `ncpd_exports/` | [National Center for Palms and Dates (NCPD) – Statistics](https://ncpd.gov.sa/ar/statistics), annual date-export files | `ncpd_date_exports_2016.xlsx` … `ncpd_date_exports_2025.xlsx` (10 files) |
| `ncpd_palms/` | NCPD – "Palms and Farms of the Kingdom" files | 2016, 2017, 2018, 2019, 2021, 2023, 2024 (7 files; NCPD did not publish 2020 or 2022) |
| `gastat/` | [General Authority for Statistics (GASTAT) – Agricultural Statistics 2024](https://www.stats.gov.sa/en/statistics-tabs/-/categories/124583?category=124583&tab=436312) | `gastat_agricultural_statistics_2024_en.xlsx` (sheets 5-1 to 5-4 are used) |

The self-sufficiency figures (119% in 2023, 121% in 2024) and per-capita supply come from the GASTAT [Food Security Statistics 2024](https://www.stats.gov.sa/documents/20117/2435281/Food%2BSecurity%2BStatistics%2B2024%2BEN.pdf/77e7f7ec-e9e1-b025-e5ef-252d45a41ead?t=1765430075174) report (PDF, not stored here). They were typed into `data/processed/food_security_kpi.csv` by hand.
