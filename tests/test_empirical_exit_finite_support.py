"""Exact divisible-support tests with independent finite and rational references."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations,product
import unittest
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_finite_support import evaluate_finite_support_exit


def flexible_profile():
    profile=load_capacity_profile()
    for i,row in enumerate(profile['bins']):row['published_percent']=100 if i==4 else 0
    return profile


def run(profile=None,**overrides):
    args=dict(state_values=(1,2,4),state_shares=(F(1,3),)*3,low_demand_share=F(1,3),high_demand_share=1,
        adult_equivalent_mass=3,moving_cost_usd=3000,slots=1,extraction_gain_pv=1,assume_emergency_capacity_transfers=True)
    args.update(overrides)
    return evaluate_finite_support_exit(flexible_profile() if profile is None else profile,**args)


class FiniteSupportTests(unittest.TestCase):
    def test_independent_all_affordability_priority_value_assignments(self):
        for low in range(4):
            for high in range(low,4):
                for slots in range(4):
                    losses=[]
                    for affordable in product((False,True),repeat=3):
                        for values in permutations((1,2,4)):
                            for order in permutations(range(3)):
                                a=[i for i in order if i<low and affordable[i]][:slots]
                                b=[i for i in order if i<high and affordable[i]][:slots]
                                losses.append(sum(values[i] for i in b)-sum(values[i] for i in a))
                    result=run(low_demand_share=F(low,3),high_demand_share=F(high,3),slots=slots)
                    self.assertEqual(tuple(map(F,result['net_owner_loss_pv'])),(min(losses),max(losses)))

    def test_rational_partition_kinks_against_fine_grid(self):
        weights=(F(1,6),F(1,3),F(1,2));values=(1,4,9)
        def tail(amount,reverse):
            total=F(0)
            for i in sorted(range(3),key=lambda i:values[i],reverse=reverse):
                take=min(amount,weights[i]);total+=take*values[i];amount-=take
            return total
        for cap in (F(1,5),F(2,5),F(3,5),F(4,5)):
            result=run(state_shares=weights,state_values=values,adult_equivalent_mass=1,slots=cap,
                low_demand_share=F(2,3),high_demand_share=F(5,6))
            bounds=[]
            for ix in range(21):
                for idelta in range(6):
                    x,d=F(ix,30),F(idelta,30);a,b=min(cap,x),min(cap,x+d);z=max(F(0),b-d);p,q=b-z,a-z
                    bounds.append((tail(p,False)-tail(q,True),tail(p,True)-tail(q,False)))
            self.assertEqual(tuple(map(F,result['net_owner_loss_pv'])),(min(v[0] for v in bounds),max(v[1] for v in bounds)))

    def test_witness_full_margins_values_priority_and_outer_containment(self):
        profile=load_capacity_profile();before=deepcopy(profile)
        result=run(profile,state_shares=(F(3,5),F(1,20),F(7,20)),state_values=(F(21,2),3,7),
            adult_equivalent_mass=1000,low_demand_share=F(2,5),high_demand_share=F(4,5),slots=300,moving_cost_usd=500)
        lower,upper=map(F,result['net_owner_loss_pv']);lo,hi=map(F,result['mean_only_outer_comparator']['net_owner_loss_pv'])
        self.assertTrue(lo<=lower<=upper<=hi)
        for label,bound in zip(('lower','upper'),(lower,upper)):
            w=result['witnesses'][label];table=[[[F(v) for v in row] for row in state] for state in w['state_affordability_demand_table']]
            self.assertEqual([sum(sum(row) for row in state) for state in table],[F(3,5),F(1,20),F(7,20)])
            self.assertEqual([sum(table[i][a][d] for i in range(3) for a in range(2)) for d in range(3)],[F(2,5),F(2,5),F(1,5)])
            affordable=sum(sum(state[0]) for state in table)
            self.assertTrue(F(result['affordability_capacity']['lower_share_fraction'])<=affordable<=F(result['affordability_capacity']['upper_share_fraction']))
            selected={'low':F(0),'high':F(0)};loss=F(0)
            for block in w['priority_order']:
                shares=tuple(map(F,block['state_shares']));amount=F(block['share'])
                self.assertEqual(sum(shares),amount);self.assertTrue(all(v>=0 for v in shares))
                value=sum(s*v for s,v in zip(shares,(F(21,2),3,7)))
                self.assertEqual(value,F(block['owner_value_total_per_cohort']))
                for action in selected:
                    eligible=block['affordability_row']==0 and block['demand_column']<(1 if action=='low' else 2)
                    admit=min(amount,max(F(0),F(3,10)-selected[action])) if eligible else F(0)
                    self.assertEqual(admit,amount if block[action+'_selected'] else 0);selected[action]+=admit
                loss+=value*(int(block['high_selected'])-int(block['low_selected']))*1000
            self.assertEqual(loss,bound)
        self.assertEqual(profile,before)

    def test_ties_zero_weights_permutations_and_uniform_cases(self):
        for weights,values in (((F(1,2),F(1,2),0),(2,2,99)),((1,0,0),(3,1,9))):
            reference=run(state_shares=weights,state_values=values)
            for permutation in permutations(range(3)):
                changed=run(state_shares=tuple(weights[i] for i in permutation),state_values=tuple(values[i] for i in permutation))
                self.assertEqual(changed['net_owner_loss_pv'],reference['net_owner_loss_pv'])
            self.assertEqual(reference['net_owner_loss_pv'],reference['mean_only_outer_comparator']['net_owner_loss_pv'])
        self.assertEqual(run(slots=0)['net_owner_loss_pv'],['0','0'])
        self.assertEqual(run(departure_allowed=False)['net_owner_loss_pv'],['0','0'])

    def test_invalid_and_input_budgets(self):
        for args in ({'state_values':(True,2,3)},{'state_values':(-1,2,3)},{'state_values':(2**2049,2,3)},
                     {'state_shares':(1,1,0)},{'state_shares':(F(1,2),F(1,2))},{'slots':True},
                     {'high_demand_share':0},{'assume_emergency_capacity_transfers':1}):
            with self.assertRaises(ValueError):run(**args)

    def test_matched_runner_source_reproduction_and_no_overwrite(self):
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        from empirical.v24.finite_support_bridge import assessment
        from empirical.v22.evaluate import ROOT
        expected=assessment(ROOT/'sources/monthly.csv',load_capacity_profile())
        for environments in expected['cases'].values():
            for case in environments.values():
                oldlo,oldhi=map(F,case['previous_outer_loss_bounds'])
                lo,hi=map(F,case['finite_support']['net_owner_loss_pv'])
                self.assertTrue(oldlo<=lo<=hi<=oldhi)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.finite_support_bridge','--output',str(path)]
            result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stderr)
            actual=json.loads(path.read_text());self.assertEqual(actual['cases'],json.loads(json.dumps(expected['cases'])))
            self.assertIn('labor',actual['source_verification']);self.assertIn('capacity',actual['source_verification'])
            before=path.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(before,path.read_bytes())
