import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from decimal import Decimal
import pandas as pd
from pbixray import PBIXRay
from src.data_collection import ROOT, monthly_file
from src.data_cleaning import clean
from src.database import payload

class TestSpend(unittest.TestCase):
    def test_csv(self):
        header = 'Department family,Entity,Date,Expense type,Expense area,Supplier,Transaction number,Amount,Description,Supplier Postcode'
        row = 'HMRC,H,02/04/2024,IT,Office,Example,0003,"(£1,003.40)",A – B,AA'
        with TemporaryDirectory() as folder:
            for encoding in ('utf-8-sig','cp1252'):
                file = Path(folder)/'example.csv'
                file.write_text(header+'\n'+row+'\n'+row+'\n'+','*9,encoding=encoding)
                data = clean(monthly_file(file))
                self.assertEqual(len(data),2)
                self.assertEqual(data.amount.iloc[0],-1003.40)
                self.assertTrue(data.potential_duplicate.all())
                self.assertEqual(data.transaction_number.iloc[0],'0003')
                file.write_text('date,amount\ninvalid,0')
                with self.assertRaises(ValueError):
                    monthly_file(file)

    def test_snapshot(self):
        data = payload()
        self.assertEqual(data.shape,(24066,24))
        self.assertEqual(sum(data.amount),Decimal('4706779328.03'))
        self.assertEqual(data.final_anomaly.sum(),558)
        self.assertEqual(data.risk_level.isin(['High','Critical']).sum(),342)
        self.assertEqual(data.category_anomaly.isna().sum(),1925)
        self.assertEqual(data.potential_duplicate.sum(),136)
        flagged = data.loc[data.final_anomaly.eq(1),'amount']
        self.assertEqual(sum(flagged.abs()),Decimal('981544516.28'))
        model = PBIXRay(str(ROOT/'dashboard/SpendIQ.pbix'))
        original = model.get_table('expenditure').sort_values('record_id').reset_index(drop=True)
        for key in ['transaction_number','source_file','iqr_anomaly','zscore_anomaly',
                    'category_anomaly','isolation_anomaly','final_anomaly','risk_level']:
            pd.testing.assert_series_equal(data[key].fillna(-1) if key=='category_anomaly' else data[key],
                original[key].fillna(-1) if key=='category_anomaly' else original[key],check_dtype=False)

if __name__=='__main__':
    unittest.main()
