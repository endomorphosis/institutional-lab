import csv
import json
import tempfile
from fractions import Fraction as F
from pathlib import Path
import unittest
from empirical.v24.liquid_stopping import evaluate,retained,ROOT


class LiquidReportTests(unittest.TestCase):
    def test_retained_ledgers_and_sufficient_funding(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/liquid_stopping/report.json').read_text())
        self.assertEqual(retained(),r);self.assertEqual(r['policy_count'],5544)
        for s in r['summaries']:
            self.assertEqual(F(s['mean_value']),F(s['mean_discounted_gross_receipts'])-F(s['mean_discounted_cost'])+F(s['mean_discounted_extraction']))
            self.assertEqual(F(s['mean_hindsight_value'])-F(s['mean_value']),F(s['mean_regret']))
            self.assertEqual(sum(map(F,s['extraction_mass_by_time']))+F(s['mean_terminal_unextracted_mass']),1)
            if s['bank'] in (6,None):
                other=next(x for x in r['summaries'] if x['bank']==(None if s['bank']==6 else 6) and all(x[k]==s[k] for k in ('weighting','method','radius')))
                self.assertEqual({k:v for k,v in s.items() if k!='bank'},{k:v for k,v in other.items() if k!='bank'})
            if s['bank']==0:
                self.assertEqual(F(s['mean_regret']),0)
                self.assertEqual(list(map(F,s['unfunded_extraction_mass_by_time'])),[1,0,0])

    def test_target_cannot_change_policy(self):
        path=ROOT/'sources/monthly.csv';before=evaluate(path)
        with path.open(newline='') as stream:
            reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        rows[-1]['EE']=str(float(rows[-1]['EE'])+1)
        with tempfile.TemporaryDirectory() as directory:
            altered=Path(directory)/'monthly.csv'
            with altered.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            after=evaluate(altered)
        self.assertEqual(before['ordered_policy_sha256'],after['ordered_policy_sha256'])
        self.assertNotEqual(before['ordered_outcome_sha256'],after['ordered_outcome_sha256'])
