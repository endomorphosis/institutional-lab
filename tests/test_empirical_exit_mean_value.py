"""Mean-constrained exact bounds with independent finite/budget enumeration."""
from fractions import Fraction as F
from itertools import product, permutations, combinations
import unittest
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_mean_value import evaluate_mean_priority_values, _budget_bounds
from institutional_lab.empirical_exit_priority import evaluate_priority_values


def run(**overrides):
    args=dict(low_demand_share=F(1,2),high_demand_share=1,adult_equivalent_mass=1000,moving_cost_usd=0,
        slots=500,owner_value_lower=1,owner_value_upper=3,owner_value_mean=F(3,2),extraction_gain_pv=0,
        assume_emergency_capacity_transfers=True)
    args.update(overrides)
    return evaluate_mean_priority_values(load_capacity_profile(),**args)


class MeanValueExitTests(unittest.TestCase):
    def test_contrast_containment_endpoints_and_zero(self):
        self.assertEqual(run()['net_owner_loss_pv'],['-500','500'])
        for cost in (0,500,3000):
            for mean in (1,F(3,2),2,3):
                out=run(moving_cost_usd=cost,owner_value_mean=mean)
                lo,hi=map(F,out['net_owner_loss_pv']);oldlo,oldhi=map(F,out['without_mean_comparator']['net_owner_loss_pv'])
                self.assertTrue(oldlo<=lo<=hi<=oldhi)
                if mean in (1,3):
                    uniform=run(moving_cost_usd=cost,owner_value_lower=mean,owner_value_upper=mean,owner_value_mean=mean)
                    self.assertEqual(out['net_owner_loss_pv'],uniform['net_owner_loss_pv'])
        for kw in ({'slots':0},{'high_demand_share':F(1,2)}):self.assertEqual(run(**kw)['net_owner_loss_pv'],['0','0'])

    def test_budget_witnesses_and_priority(self):
        for cost in (0,500):
            out=run(moving_cost_usd=cost)
            for label,bound in zip(('lower','upper'),out['net_owner_loss_pv']):
                w=out['witnesses'][label];budget=w['value_budget']
                shares={k:F(v) for k,v in budget['group_shares'].items()}
                values={k:F(v) for k,v in budget['group_owner_pv'].items()}
                extras={k:F(v) for k,v in budget['extra_per_cohort_share'].items()}
                self.assertEqual(sum(shares.values()),1)
                self.assertEqual(sum(extras.values()),F(1,2))
                self.assertEqual(sum(shares[k]*values[k] for k in shares),F(3,2))
                self.assertTrue(all(1<=value<=3 for value in values.values()))
                selected={'low':F(0),'high':F(0)};total=F(w['other_people_share'])*F(w['other_people_owner_pv']);loss=F(0)
                for group in w['priority_order']:
                    share,value=F(group['share']),F(group['owner_pv']);total+=share*value
                    for action in selected:
                        eligible=action=='high' or 'incremental' not in group['group']
                        admitted=min(share,max(F(0),F(1,2)-selected[action])) if eligible else F(0)
                        self.assertEqual(admitted,share if group[action+'_selected'] else 0)
                        selected[action]+=admitted
                    loss+=share*value*(int(group['high_selected'])-int(group['low_selected']))*1000
                self.assertEqual(total,F(3,2));self.assertEqual(loss,F(bound))
                self.assertEqual(F(w['high_minus_low_payoff_pv']),-loss)

    def test_independent_full_affordability_finite_enumeration(self):
        n=3
        for low in range(n+1):
            for high in range(low,n+1):
                for slots in range(n+1):
                    outcomes={}
                    for order in permutations(range(n)):
                        selected_low=set([i for i in order if i<low][:slots])
                        selected_high=set([i for i in order if i<high][:slots])
                        for values in product((1,2,3),repeat=n):
                            mean=F(sum(values),n)
                            loss=sum(values[i] for i in selected_high)-sum(values[i] for i in selected_low)
                            outcomes.setdefault(mean,[]).append(F(loss))
                    for mean,losses in outcomes.items():
                        out=run(low_demand_share=F(low,n),high_demand_share=F(high,n),
                                adult_equivalent_mass=n,slots=slots,owner_value_mean=mean)
                        self.assertEqual(tuple(map(F,out['net_owner_loss_pv'])),(min(losses),max(losses)),(low,high,slots,mean))

    def test_arbitrary_rational_group_budget_vertices(self):
        for p,q in ((F(1,7),F(2,5)),(0,F(3,8)),(F(2,3),F(1,3)),(0,0)):
            shares=(p,q,1-p-q);vl=F(2,7);vu=F(19,5);width=vu-vl
            for ratio in (0,F(1,11),F(4,9),1):
                extra=ratio*width;mean=vl+extra;capacities=[x*width for x in shares]
                vertices=[]
                # Budget polytope has one equality, so fix two of three box faces.
                for i,j in combinations(range(3),2):
                    for vi,vj in product((0,1),repeat=2):
                        values=[F(0)]*3;values[i]=vi*capacities[i];values[j]=vj*capacities[j]
                        k=3-i-j;values[k]=extra-values[i]-values[j]
                        if all(0<=v<=c for v,c in zip(values,capacities)):
                            vertices.append(vl*(p-q)+values[0]-values[1])
                self.assertEqual(_budget_bounds(p,q,vl,vu,mean),(min(vertices),max(vertices)))

    def test_invalid_mean_and_hash(self):
        for value in (True,-1,0,4,float('nan'),float('inf'),'1.5'):
            with self.assertRaises(ValueError):run(owner_value_mean=value)
        self.assertEqual(run()['input_sha256'],run(owner_value_mean=1.5)['input_sha256'])
        self.assertNotEqual(run()['input_sha256'],run(owner_value_mean=2)['input_sha256'])
