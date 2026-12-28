"""Read published CSVs or use clean inputs from the dashboard."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('transaction_number date department_family entity expense_type expense_area '
          'supplier amount description supplier_postcode').split()

def monthly_file(path):
    try:
        df = pd.read_csv(path, dtype='string', encoding='utf-8-sig')
    except UnicodeDecodeError:
        df = pd.read_csv(path, dtype='string', encoding='cp1252')
    df.columns = df.columns.str.lower().str.strip().str.replace(r'\s+', '_',regex=True)
    missing = set(FIELDS) - set(df.columns)
    if missing:
        raise ValueError(f'{path.name} missing {sorted(missing)}')
    return df[FIELDS].assign(source_file=path.name)

def load(root=ROOT):
    files = sorted((root/'data/raw').glob('*.csv'))
    if files:
        if len(files)!=24:
            raise ValueError('Place exactly 24 monthly files in data/raw or leave it empty.')
        return pd.concat([monthly_file(f) for f in files], ignore_index=True)
    from pbixray import PBIXRay
    print('Using the bundled Power BI snapshot and retaining its duplicate markers.')
    model = PBIXRay(str(root/'dashboard/SpendIQ.pbix'))
    df = model.get_table('expenditure').sort_values('record_id').rename(columns={'transaction_date':'date'})
    return df[FIELDS+['source_file','potential_duplicate']].reset_index(drop=True)
