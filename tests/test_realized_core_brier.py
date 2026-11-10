import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.realized_core_brier import brier_decomposition,evaluate
from empirical.v22.evaluate import ROOT

class RealizedCoreBrierTests(unittest.TestCase):
    def test_expected_outcome_oracle(self):
        for p,q in (((1,0,0),(0,1,0)),((F(1,3),)*3,(F(1,3),)*3),((F(1,2),F(1,3),F(1,6)),(F(1,4),F(1,4),F(1,2)))):
            r=brier_decomposition(p,q)
            oracle=sum(q[k]*sum((p[j]-int(j==k))**2 for j in range(3)) for k in range(3))
            self.assertEqual(r['expected_brier'],oracle)
            self.assertEqual(r['expected_brier'],r['observed_distribution_term']+r['excess_brier'])
            self.assertGreaterEqual(r['excess_brier'],0)
        self.assertEqual(brier_decomposition((1,0,0),(0,1,0))['expected_brier'],2)
        for bad in ((True,0,0),(.5,.5,0),(1,1,1),(-1,1,1)):
            with self.assertRaises(ValueError):brier_decomposition(bad,(1,0,0))

    def test_raw_source_origin_only_oracle(self):
        with (ROOT/'sources/monthly.csv').open(newline='') as stream:rows=list(csv.DictReader(stream))
        result=evaluate(ROOT/'sources/monthly.csv');by_month={r['month']:i for i,r in enumerate(rows)}
        for r in result['endpoints']:
            i=by_month[r['origin_month']];target=rows[i+1]
            self.assertEqual(target['month'],r['target_month'])
            actual=[[F(target[a+b])/sum(F(target[a+c]) for c in 'EUN') for b in 'EUN'] for a in 'EUN']
            self.assertEqual([[F(v) for v in row] for row in r['observed_transition_rows']],actual)
            for name,model in r['models'].items():
                training=rows[1:i+1] if name=='expanding_pooled' else [rows[i]]
                matrix=[[sum(F(t[a+b]) for t in training)/sum(F(t[a+c]) for t in training for c in 'EUN') for b in 'EUN'] for a in 'EUN']
                if name=='persistence':matrix=[[F(a==b) for b in range(3)] for a in range(3)]
                expected=[]
                for a,state in enumerate('EUN'):
                    score=sum(actual[a][k]*sum((matrix[a][j]-int(j==k))**2 for j in range(3)) for k in range(3));expected.append(score)
                    self.assertEqual(F(model['by_state'][state]['expected_brier']),score)
                weights=[F(rows[i][s])/sum(F(rows[i][t]) for t in 'EUN') for s in 'EUN']
                self.assertEqual(F(model['equal_row_mean']['expected_brier']),sum(expected)/3)
                self.assertEqual(F(model['origin_stock_weighted_mean']['expected_brier']),sum(w*e for w,e in zip(weights,expected)))
        for weighting,models in result['summary'].items():
            for name,scores in models.items():
                for key,value in scores.items():self.assertEqual(F(value),sum(F(r['models'][name][weighting][key]) for r in result['endpoints'])/24)

    def test_original_score_report_parity(self):
        from empirical.v24.transition_brier_diagnostic import evaluate as original
        source=ROOT/'sources/monthly.csv';base=original(source);new=evaluate(source)
        for key in ('forecast_report_hash','core_report_hash'):
            self.assertEqual(base[key],new[key])
        for weighting in ('equal_row_mean','origin_stock_weighted_mean'):
            self.assertEqual(base['summary'][weighting],new['summary'][weighting])
        for old,updated in zip(base['endpoints'],new['endpoints']):
            for key in ('origin_month','target_month','origin_stock_weights','observed_transition_rows'):
                self.assertEqual(old[key],updated[key])
            for name in old['models']:
                for key in ('by_state','equal_row_mean','origin_stock_weighted_mean'):
                    self.assertEqual(old['models'][name][key],updated['models'][name][key])

    def test_realized_core_weights_and_pooled_oracle(self):
        with (ROOT/'sources/monthly.csv').open(newline='') as stream:
            rows={r['month']:r for r in csv.DictReader(stream)}
        result=evaluate(ROOT/'sources/monthly.csv')
        totals={name:{key:F(0) for key in ('expected_brier','observed_distribution_term','excess_brier')} for name in ('expanding_pooled','lagged','persistence')}
        total_mass=F(0)
        different_weights=False
        for record in result['endpoints']:
            target=rows[record['target_month']]
            mass=[[F(target[a+b]) for b in 'EUN'] for a in 'EUN']
            row_mass=[sum(row) for row in mass]
            total=sum(row_mass);total_mass+=total
            core_weights=[x/total for x in row_mass]
            self.assertEqual(list(map(F,record['realized_core_origin_weights'])),core_weights)
            self.assertEqual(F(record['realized_core_mass_thousands']),total)
            different_weights |= core_weights != list(map(F,record['origin_stock_weights']))
            for name,model in record['models'].items():
                # Reconstruct prediction from origin-only raw CSV, not report rows.
                all_rows=list(rows.values()); i=next(i for i,r in enumerate(all_rows) if r['month']==record['origin_month'])
                training=all_rows[1:i+1] if name=='expanding_pooled' else [all_rows[i]]
                predicted=[[sum(F(t[a+b]) for t in training)/sum(F(t[a+c]) for t in training for c in 'EUN') for b in 'EUN'] for a in 'EUN']
                if name=='persistence':predicted=[[F(a==b) for b in range(3)] for a in range(3)]
                loss=sum(mass[a][k]*sum((predicted[a][j]-int(j==k))**2 for j in range(3)) for a in range(3) for k in range(3))
                observed=sum(row_mass[a] * (1-sum((mass[a][k]/row_mass[a])**2 for k in range(3))) for a in range(3))
                raw={'expected_brier':loss,'observed_distribution_term':observed,'excess_brier':loss-observed}
                for key,value in raw.items():
                    totals[name][key]+=value
                    self.assertEqual(F(model['realized_core_origin_weighted_mean'][key]),value/total)
        self.assertTrue(different_weights)
        self.assertEqual(F(result['pooled_realized_core_mass_thousands']),total_mass)
        for name in totals:
            scores=result['pooled_realized_core_weighted_summary'][name]
            for key,value in totals[name].items():self.assertEqual(F(scores[key]),value/total_mass)
            self.assertEqual(F(scores['expected_brier']),F(scores['observed_distribution_term'])+F(scores['excess_brier']))

    def test_outcome_weights_do_not_enter_origin_predictions(self):
        source=ROOT/'sources/monthly.csv';before=evaluate(source);endpoint=before['endpoints'][0]
        with source.open(newline='') as stream:
            reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        target=next(r for r in rows if r['month']==endpoint['target_month'])
        for destination in 'EUN':target['U'+destination]=str(int(target['U'+destination])*2)
        with tempfile.TemporaryDirectory() as tmp:
            altered=Path(tmp)/'monthly.csv'
            with altered.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            after=evaluate(altered)['endpoints'][0]
        self.assertEqual(endpoint['observed_transition_rows'],after['observed_transition_rows'])
        self.assertEqual(endpoint['origin_stock_weights'],after['origin_stock_weights'])
        self.assertNotEqual(endpoint['realized_core_origin_weights'],after['realized_core_origin_weights'])
        for name in endpoint['models']:
            a,b=endpoint['models'][name],after['models'][name]
            self.assertEqual(a['by_state'],b['by_state'])
            self.assertEqual(a['origin_stock_weighted_mean'],b['origin_stock_weighted_mean'])
            self.assertNotEqual(a['realized_core_origin_weighted_mean']['expected_brier'],b['realized_core_origin_weighted_mean']['expected_brier'])

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/realized_core_brier/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.realized_core_brier','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
