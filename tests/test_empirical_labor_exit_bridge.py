"""Conditional labor-PV bridge arithmetic and discrete-support outer coverage."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values,evaluate_labor_exit
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_mean_value import evaluate_mean_priority_values
from empirical.v24.labor_exit_bridge import fit_exact_core,assessment
from empirical.v22.evaluate import ROOT

IDENTITY=((1,0,0),(0,1,0),(0,0,1))


def run(**overrides):
    args=dict(transition_matrix=IDENTITY,initial_state_shares=(F(1,3),)*3,net_rewards=(1,2,3),discount=F(1,2),horizon=2,
        low_demand_share=F(1,3),high_demand_share=1,adult_equivalent_mass=3,moving_cost_usd=0,slots=1,
        extraction_gain_pv=0,assume_cps_transitions_transfer=True,assume_emergency_capacity_transfers=True)
    args.update(overrides)
    return evaluate_labor_exit(load_capacity_profile(),**args)


class LaborExitBridgeTests(unittest.TestCase):
    def test_exact_dp_handcases(self):
        self.assertEqual(labor_owner_values(IDENTITY,(1,2,3),F(1,2),0)['state_owner_pv'],(0,0,0))
        self.assertEqual(labor_owner_values(IDENTITY,(1,2,3),F(1,2),2)['state_owner_pv'],(F(3,4),F(3,2),F(9,4)))
        self.assertEqual(labor_owner_values(IDENTITY,(1,2,3),1,2)['state_owner_pv'],(2,4,6))
        swap=((0,1,0),(1,0,0),(0,0,1))
        self.assertEqual(labor_owner_values(swap,(1,2,3),F(1,2),1)['state_owner_pv'],(1,F(1,2),F(3,2)))
        self.assertEqual(labor_owner_values(swap,(1,2,3),0,12)['state_owner_pv'],(0,0,0))

    def test_mean_support_zero_share_and_wrapper(self):
        result=run();self.assertEqual(F(result['cohort_mean_owner_pv']),F(3,2))
        direct=evaluate_mean_priority_values(load_capacity_profile(),low_demand_share=F(1,3),high_demand_share=1,
            adult_equivalent_mass=3,moving_cost_usd=0,slots=1,owner_value_lower=F(3,4),owner_value_upper=F(9,4),
            owner_value_mean=F(3,2),extraction_gain_pv=0,assume_emergency_capacity_transfers=True)
        self.assertEqual(result['net_owner_loss_outer_bounds'],direct['net_owner_loss_pv'])
        self.assertEqual(result['outer_envelope_classification'],direct['classification'])
        self.assertNotIn('witnesses',result)
        support=run(initial_state_shares=(1,0,0))
        self.assertEqual(support['support_lower'],support['support_upper'])
        self.assertEqual(len(support['actual_conditional_value_support']),3)
        self.assertEqual(run(departure_allowed=False)['net_owner_loss_outer_bounds'],['0','0'])

    def test_discrete_priority_value_assignments_inside_outer_bounds(self):
        values=(F(3,4),F(3,2),F(9,4))
        for low in range(4):
            for high in range(low,4):
                for slots in range(4):
                    report=run(low_demand_share=F(low,3),high_demand_share=F(high,3),slots=slots)
                    lower,upper=map(F,report['net_owner_loss_outer_bounds'])
                    for fixed_values in permutations(values):
                        for priority in permutations(range(3)):
                            low_selected=[i for i in priority if i<low][:slots]
                            high_selected=[i for i in priority if i<high][:slots]
                            loss=sum(fixed_values[i] for i in high_selected)-sum(fixed_values[i] for i in low_selected)
                            self.assertTrue(lower<=loss<=upper)

    def test_validation_budgets_flags_and_immutability(self):
        for changes in ({'assume_cps_transitions_transfer':False},{'assume_emergency_capacity_transfers':1},
                        {'discount':F(3,2)},{'discount':.5},{'horizon':13},{'horizon':True},
                        {'net_rewards':(2**33,0,0)},{'net_rewards':(-1,0,0)},
                        {'initial_state_shares':(1,1,0)},{'departure_allowed':1},
                        {'transition_matrix':((1,1,0),)*3}):
            with self.assertRaises(ValueError):run(**changes)
        matrix=[list(r) for r in IDENTITY];before=deepcopy(matrix)
        run(transition_matrix=matrix);self.assertEqual(matrix,before)

    def test_exact_source_fit_future_invariance_and_report_cli(self):
        path=ROOT/'sources/monthly.csv';matrix,fit=fit_exact_core(path)
        self.assertTrue(all(sum(row)==1 for row in matrix));self.assertTrue(all(type(v) is F for row in matrix for v in row))
        with tempfile.TemporaryDirectory() as directory:
            altered=Path(directory)/'monthly.csv'
            with path.open(newline='') as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            # Independent exact normalization check for first origin row.
            pooled=[sum(F(r['E'+d]) for r in rows if '2022-01'<=r['month']<='2023-12') for d in ('E','U','N')]
            self.assertEqual(matrix[0],tuple(v/sum(pooled) for v in pooled))
            for row in rows:
                if row['month'].startswith('2024'):row['EE']=str(F(row['EE'])+1000)
            with altered.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(fit_exact_core(path),fit_exact_core(altered))
            self.assertEqual(assessment(path,load_capacity_profile()),assessment(altered,load_capacity_profile()))
            out=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.labor_exit_bridge','--output',str(out)]
            result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(out.read_text());self.assertIn('labor',report['source_verification']);self.assertIn('capacity',report['source_verification'])
            original=out.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(out.read_bytes(),original)

    def test_exact_source_rejects_tiny_exponent_before_fraction(self):
        with (ROOT/'sources/monthly.csv').open(newline='') as stream:
            reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        rows[1]['EE']='1e-1000000000'
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'attack.csv'
            with path.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            with self.assertRaisesRegex(ValueError,'bounded plain decimal'):fit_exact_core(path)
