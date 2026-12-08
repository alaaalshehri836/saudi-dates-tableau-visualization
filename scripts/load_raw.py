"""Step 1: read the 10 NCPD export files into one raw table (no cleaning yet).
Usage (from repo root): python scripts/load_raw.py data/raw/ncpd_exports
"""
import glob, os, sys, openpyxl, pandas as pd

def read_export(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    # header row = first row that contains "Value" (2016-2020 have 5 blank rows on top)
    h = next(i for i, r in enumerate(rows) if any(v and 'Value' in str(v) for v in r))
    data = [r for r in rows[h + 1:] if any(v is not None for v in r)]
    if len(rows[h]) == 8:   # 2016-2024 layout (2024 mislabels the country columns, so read by position)
        cols = ['year', 'hs', 'desc_ar', 'desc_en', 'country_ar', 'country_en', 'value_sar', 'weight_kg']
        df = pd.DataFrame([r[:8] for r in data], columns=cols)
    else:                   # 2025 layout: no English country, different column order
        cols = ['year', 'hs', 'country_ar', 'desc_ar', 'desc_en', 'value_sar', 'weight_kg']
        df = pd.DataFrame([r[:7] for r in data], columns=cols); df['country_en'] = None
    df['source_file'] = path.split('/')[-1]
    return df

def load_all(folder):
    files = sorted(glob.glob(folder + '/*.xlsx'))
    return pd.concat([read_export(f) for f in files], ignore_index=True)

if __name__ == '__main__':
    df = load_all(sys.argv[1])
    os.makedirs('data/interim', exist_ok=True); df.to_pickle('data/interim/raw_exports.pkl'); print(df.shape)
