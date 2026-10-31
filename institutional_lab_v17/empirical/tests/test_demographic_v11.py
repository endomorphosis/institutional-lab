import copy,importlib.util,json,shutil,tempfile,unittest
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'v11'
spec=importlib.util.spec_from_file_location('demographic_v11',ROOT/'benchmark.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)

class ObservedDemographicTests(unittest.TestCase):
    def setUp(self):
        self.f=b.fertility((ROOT/'cdc_db571_source.html').read_bytes())
        self.l=b.life_table((ROOT/'cdc_lifetable_2023_Table01.xlsx').read_bytes())
    def test_source_hashes_and_normalized_bytes(self):
        self.assertEqual(b.reproduce(),json.loads((ROOT/'results.json').read_text()))
    def test_six_rates_match_prior_official_report(self):
        self.assertEqual(b.verify_cross_source_2024((ROOT/'cdc_db535_source.html').read_bytes(),self.f),6)
    def test_observed_coverage_and_units(self):
        self.assertEqual(len(self.f),16);self.assertEqual(len(self.l),101)
        self.assertEqual(self.f[0]['births_per_1000_females'],'0.2')
        self.assertEqual(self.l[0]['lx'],'100000')
    def test_temporal_holdout_arithmetic(self):
        result=b.analyze(self.f,self.l)['fertility']
        self.assertEqual(result['flat_training_mean'],'39.9875')
        self.assertEqual(result['age_profile_persistence_mse'],'4.38625')
        self.assertEqual(result['flat_profile_mse'],'1285.79265625')
    def test_holdout_does_not_change_training_baseline(self):
        altered=copy.deepcopy(self.f)
        for r in altered:
            if r['year']==2025:r['births_per_1000_females']=str(Decimal(r['births_per_1000_females'])+10)
        self.assertEqual(b.analyze(altered,self.l)['fertility']['flat_training_mean'],'39.9875')
    def test_rate_integral_is_not_individual_probability(self):
        r=b.analyze(self.f,self.l)
        self.assertEqual(r['fertility']['five_year_rate_sum_per_woman'],{'2024':'1.5995','2025':'1.5760'})
        self.assertEqual(r['fitted_abm_parameters'],[])
    def test_terminal_interval_is_open_ended(self):
        self.assertTrue(self.l[-1]['open_ended']);self.assertIsNone(self.l[-1]['age_end'])
        self.assertEqual(self.l[-1]['qx'],'1');self.assertEqual(self.l[-1]['Lx'],self.l[-1]['Tx'])
    def test_source_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)
            for p in ROOT.iterdir():
                if p.is_file():shutil.copy(p,target/p.name)
            (target/'cdc_db571_source.html').write_bytes(b'not the retained source')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):b.reproduce(target)
    def test_life_accounting_corruption_rejected(self):
        self.l[20]['dx']='99999'
        with self.assertRaisesRegex(ValueError,'accounting'):b.analyze(self.f,self.l)
    def test_survivorship_increase_rejected(self):
        self.l[1]['lx']='100001'
        with self.assertRaisesRegex(ValueError,'must not increase'):b.analyze(self.f,self.l)
    def test_negative_and_nonfinite_rates_rejected(self):
        for s in ('NaN','Infinity','-1'):
            with self.assertRaises(ValueError):b.numeric(s)
    def test_missing_or_duplicate_table_rejected(self):
        with self.assertRaises(ValueError):b.fertility(b'<html></html>')
        raw=(ROOT/'cdc_db571_source.html').read_bytes()
        with self.assertRaises(ValueError):b.fertility(raw+raw)
    def test_superscript_does_not_corrupt_leading_digit(self):
        self.assertEqual(b.tables(b'<table><tr><td><sup>1</sup>12.6</td><td>12.5</td></tr></table>'),[[['12.6','12.5']]])

if __name__=='__main__':unittest.main()
