"""Optional MySQL import. Leave pre-existing rows untouched."""
from decimal import Decimal
from getpass import getpass
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from .data_collection import ROOT, FIELDS

def payload():
    data = pd.read_csv(ROOT/'data/processed/final_spend_analytics.csv',
                       dtype={'transaction_number':'string','amount':'string'})
    cols = FIELDS + ('transaction_type spend_category potential_duplicate iqr_anomaly '
                     'zscore_anomaly category_anomaly isolation_anomaly isolation_score '
                     'methods_evaluated anomaly_score risk_level final_anomaly anomaly_reason source_file').split()
    df = data[cols].rename(columns={'date':'transaction_date'})
    df['transaction_date'] = pd.to_datetime(df.transaction_date).dt.date
    df['amount'] = df.amount.map(lambda a: Decimal(a).quantize(Decimal('0.01')))
    return df

def load_empty_table(df, username):
    url = URL.create('mysql+pymysql', username=username, password=getpass('MySQL password: '),
                     host='localhost', port=3306, database='spendiq')
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            if connection.scalar(text('SELECT COUNT(*) FROM expenditure')):
                raise ValueError('Existing rows found. Import cancelled.')
            df.to_sql('expenditure',connection,if_exists='append',index=False,chunksize=1000)
            count, total = connection.execute(text('SELECT COUNT(*),SUM(amount) FROM expenditure')).one()
            if count != len(df) or total != sum(df.amount):
                raise ValueError('Reconciliation failed. Rolling back.')
            return count, total
    finally:
        engine.dispose()
