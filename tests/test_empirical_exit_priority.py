"""Exact tests including independent finite-person priority/value enumeration."""
from fractions import Fraction as F
from itertools import product, permutations
import unittest
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_priority import evaluate_priority_values, _priority_vertices, _losses
from institutional_lab.empirical_exit_heterogeneous import evaluate_nested_demand


def run(**overrides):
    args=dict(low_demand_share=F(1,2),high_demand_share=1,adult_equivalent_mass=1000,
              moving_cost_usd=0,slots=500,owner_value_lower=1,owner_value_upper=3,
              extraction_gain_pv=0,assume_emergency_capacity_transfers=True)
    args.update(overrides)
    return evaluate_priority_values(load_capacity_profile(),**args)


class PriorityValueTests(unittest.TestCase):
    def test_uniform_reduction(self):
        for l,h in ((0,1),(F(2,5),F(4,5)),(F(1,2),F(1,2))):
            for slots in (0,300,1000):
                new=run(low_demand_share=l,high_demand_share=h,slots=slots,moving_cost_usd=500,
                        owner_value_lower=2,owner_value_upper=2,extraction_gain_pv=300)
                old=evaluate_nested_demand(load_capacity_profile(),low_demand_share=l,high_demand_share=h,
                    adult_equivalent_mass=1000,slots=slots,moving_cost_usd=500,
                    net_owner_pv_per_adult=2,extraction_gain_pv=300,assume_emergency_capacity_transfers=True)
                for key in ('net_owner_loss_pv','classification','high_minus_low_payoff_pv'):
                    self.assertEqual(new[key],old[key])

    def test_signed_contrast_and_zero_cases(self):
        out=run()
        self.assertEqual(out['net_owner_loss_pv'],['-1000','1000'])
        for witness in out['witnesses'].values():self.assertEqual(witness['incremental_departure_mass'],'0')
        self.assertEqual(out['classification'],'indeterminate')
        for overrides in ({'slots':0},{'high_demand_share':F(1,2)}):
            self.assertEqual(run(**overrides)['net_owner_loss_pv'],['0','0'])
        self.assertGreaterEqual(F(run(slots=2000)['net_owner_loss_pv'][0]),0)
        self.assertEqual(run(extraction_gain_pv=1000)['classification'],'weak_extraction')
        self.assertEqual(run(extraction_gain_pv=1001)['classification'],'strict_extraction')

    def test_witness_priority_and_values(self):
        for cost in (0,500):
            out=run(moving_cost_usd=cost)
            for label,bound in zip(('lower','upper'),out['net_owner_loss_pv']):
                w=out['witnesses'][label];table=[[F(v) for v in row] for row in w['table_shares']]
                self.assertEqual(sum(map(sum,table)),1)
                self.assertTrue(all(v>=0 for row in table for v in row))
                self.assertEqual([sum(row[i] for row in table) for i in range(3)],[F(1,2),F(1,2),0])
                al=F(out['affordability_capacity']['lower_share_fraction']);au=F(out['affordability_capacity']['upper_share_fraction'])
                self.assertTrue(al<=sum(table[0])<=au)
                selected={action:F(0) for action in ('low','high')};loss=F(0)
                for group in w['priority_order']:
                    share=F(group['share']);value=F(group['owner_pv'])
                    self.assertTrue(1<=value<=3);self.assertGreaterEqual(share,0)
                    for action in selected:
                        eligible=action=='high' or 'incremental' not in group['group']
                        admitted=min(share,max(F(0),F(1,2)-selected[action])) if eligible else F(0)
                        self.assertEqual(admitted,share if group[action+'_selected'] else 0)
                        selected[action]+=admitted
                    loss+=share*value*(int(group['high_selected'])-int(group['low_selected']))*1000
                self.assertEqual(loss,F(bound));self.assertEqual(F(w['high_minus_low_payoff_pv']),-loss)
                self.assertEqual(selected['low'],F(w['low_admitted_share']))
                self.assertEqual(selected['high'],F(w['high_admitted_share']))

    def test_independent_finite_priority_value_enumeration(self):
        n=3
        for low_n in range(n+1):
            for high_n in range(low_n,n+1):
                low,high=F(low_n,n),F(high_n,n)
                for slots in range(n+1):
                    outcomes=[]
                    for affordable in product((False,True),repeat=n):
                        for order in permutations(range(n)):
                            selected_low=set([i for i in order if i<low_n and affordable[i]][:slots])
                            selected_high=set([i for i in order if i<high_n and affordable[i]][:slots])
                            for values in product((1,3),repeat=n):
                                loss=sum(values[i] for i in selected_high)-sum(values[i] for i in selected_low)
                                outcomes.append((F(sum(affordable),n),F(loss,n)))
                    for al_n in range(n+1):
                        for au_n in range(al_n,n+1):
                            al,au=F(al_n,n),F(au_n,n)
                            feasible=[loss for a,loss in outcomes if al<=a<=au]
                            vertices=_priority_vertices(low,high,al,au,F(slots,n))
                            expected=(min(feasible),max(feasible))
                            actual=(min(_losses(x,d,F(slots,n),F(1),F(3))[0] for x,d in vertices),
                                    max(_losses(x,d,F(slots,n),F(1),F(3))[1] for x,d in vertices))
                            self.assertEqual(actual,expected,(low,high,slots,al,au))

    def test_invalid_and_hashes(self):
        for field in ('low_demand_share','high_demand_share','adult_equivalent_mass','moving_cost_usd',
                      'slots','owner_value_lower','owner_value_upper','extraction_gain_pv'):
            for value in (True,-1,float('nan'),float('inf'),'1'):
                with self.assertRaises(ValueError):run(**{field:value})
        for args in ({'owner_value_lower':4},{'adult_equivalent_mass':0},{'low_demand_share':2},
                     {'high_demand_share':F(1,4)},{'assume_emergency_capacity_transfers':1}):
            with self.assertRaises(ValueError):run(**args)
        self.assertEqual(run()['input_sha256'],run(low_demand_share=.5)['input_sha256'])
        self.assertNotEqual(run()['input_sha256'],run(owner_value_upper=4)['input_sha256'])
