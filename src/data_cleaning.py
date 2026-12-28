"""Validate business fields and preserve possible duplicate lines."""
import pandas as pd
import numpy as np
from .data_collection import FIELDS

def clean(frame):
    df = frame.copy()
    if 'potential_duplicate' not in df:
        for key in FIELDS:
            df[key] = df[key].str.strip().replace('',pd.NA)
        df = df.dropna(subset=FIELDS,how='all').copy()
        df['date'] = pd.to_datetime(df.date,format='%d/%m/%Y')
        values = df.amount.str.replace('[£,]','',regex=True).str.replace(r'^\((.*)\)$',r'-\1',regex=True)
        df['amount'] = pd.to_numeric(values).astype(float)
        df['potential_duplicate'] = df.duplicated(FIELDS,keep=False)
    df['date'] = pd.to_datetime(df.date)
    df['amount'] = df.amount.astype(float)
    if df.date.isna().any() or not np.isfinite(df.amount).all():
        raise ValueError('Investigate rows with missing or invalid dates or amounts.')
    for key in ['supplier','expense_type','expense_area','description','supplier_postcode']:
        df[key] = df[key].astype('string').str.strip().fillna('UNKNOWN')
    for key in ['supplier','expense_type']:
        df[key] = df[key].str.replace(r'\s+', ' ', regex=True).str.upper()
    return df.reset_index(drop=True)
