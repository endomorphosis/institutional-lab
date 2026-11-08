"""Exact synthetic nested-demand envelopes, not identified human behavior."""
from copy import deepcopy
from fractions import Fraction as F
import unittest
from institutional_lab.empirical_exit_capacity import load_capacity_profile, capacity_bounds
from institutional_lab.empirical_exit_heterogeneous import evaluate_nested_demand, _vertices


def run(**overrides):
    args=dict(low_demand_share=F(2,5),high_demand_share=F(4,5),adult_equivalent_mass=1000,
              moving_cost_usd=500,slots=300,net_owner_pv_per_adult=2,extraction_gain_pv=300,
              assume_emergency_capacity_transfers=True)
    args.update(overrides)
    return evaluate_nested_demand(load_capacity_profile(),**args)


class HeterogeneousExitTests(unittest.TestCase):
    def test_homogeneous_reduction(self):
        capacity=capacity_bounds(load_capacity_profile(),500)
        for slots in (0,300,1000,2000):
            out=run(low_demand_share=0,high_demand_share=1,slots=slots)
            expected=[min(F(slots),1000*F(capacity[k])) for k in ('lower_share_fraction','upper_share_fraction')]
            self.assertEqual(list(map(F,out['incremental_departure_mass'])),expected)

    def test_full_affordability_zero_slots_zero_increment(self):
        out=run(moving_cost_usd=0,slots=600)
        self.assertEqual(list(map(F,out['incremental_departure_mass'])),[F(200),F(200)])
        for overrides in ({'slots':0},{'high_demand_share':F(2,5)},
                          {'low_demand_share':0,'high_demand_share':0}):
            self.assertEqual(run(**overrides)['incremental_departure_mass'],['0','0'])

    def test_unlimited_frechet_bounds(self):
        cap=capacity_bounds(load_capacity_profile(),500)
        al,au=F(cap['lower_share_fraction']),F(cap['upper_share_fraction'])
        delta=F(2,5)
        expected=[max(F(0),al+delta-1)*1000,min(delta,au)*1000]
        self.assertEqual(list(map(F,run(slots=2000)['incremental_departure_mass'])),expected)

    def test_exhaustive_small_rational_grid(self):
        # Integer-coefficient boundary system has vertices on this same grid.
        grid=[F(i,4) for i in range(5)]
        for low in grid:
            for high in [h for h in grid if h>=low]:
                for al in grid:
                    for au in [a for a in grid if a>=al]:
                        for s in grid:
                            lower=max(F(0),al-(1-high));upper=min(high,au)
                            feasible=[(x,d) for x in grid for d in grid
                                      if x<=low and d<=high-low and lower<=x+d<=upper]
                            vertices=_vertices(low,high,al,au,s)
                            objective=lambda pair:min(s,sum(pair))-min(s,pair[0])
                            self.assertEqual((min(map(objective,vertices)),max(map(objective,vertices))),
                                             (min(map(objective,feasible)),max(map(objective,feasible))))

    def test_witness_margins_conservation_and_payoff(self):
        out=run()
        al=F(out['affordability_capacity']['lower_share_fraction'])
        au=F(out['affordability_capacity']['upper_share_fraction'])
        for label,bound in zip(('lower','upper'),out['incremental_departure_mass']):
            witness=out['witnesses'][label]
            table=[[F(v) for v in row] for row in witness['table_shares']]
            self.assertTrue(all(v>=0 for row in table for v in row))
            self.assertEqual(sum(map(sum,table)),1)
            self.assertEqual([table[0][i]+table[1][i] for i in range(3)],[F(2,5),F(2,5),F(1,5)])
            self.assertTrue(al<=sum(table[0])<=au)
            self.assertEqual(F(witness['incremental_departure_mass']),F(bound))
            self.assertEqual(F(witness['high_minus_low_payoff_pv']),300-2*F(bound))
        self.assertEqual(out['incremental_departure_mass'],['0','220'])
        self.assertEqual(out['classification'],'indeterminate')

    def test_bad_inputs_and_explicit_assumption(self):
        for field in ('low_demand_share','high_demand_share','adult_equivalent_mass',
                      'moving_cost_usd','slots','net_owner_pv_per_adult','extraction_gain_pv'):
            for bad in (True,-1,float('nan'),float('inf'),'1'):
                with self.subTest(field=field,bad=bad),self.assertRaises(ValueError):run(**{field:bad})
        for overrides in ({'low_demand_share':F(9,10)}, {'high_demand_share':2},
                          {'adult_equivalent_mass':0},{'assume_emergency_capacity_transfers':False},
                          {'assume_emergency_capacity_transfers':1}):
            with self.assertRaises(ValueError):run(**overrides)

    def test_profile_unchanged(self):
        profile=load_capacity_profile();before=deepcopy(profile)
        evaluate_nested_demand(profile,low_demand_share=0,high_demand_share=1,
            adult_equivalent_mass=100,moving_cost_usd=0,slots=100,
            net_owner_pv_per_adult=0,extraction_gain_pv=0,assume_emergency_capacity_transfers=True)
        self.assertEqual(profile,before)

    def test_canonical_hashes_and_mutation_sensitivity(self):
        original=run()
        equivalent=run(low_demand_share=.4,high_demand_share=.8,adult_equivalent_mass=1000.)
        self.assertEqual(original['input_sha256'],equivalent['input_sha256'])
        self.assertEqual(original['profile_sha256'],equivalent['profile_sha256'])
        self.assertNotEqual(original['input_sha256'],run(slots=301)['input_sha256'])
        profile=load_capacity_profile()
        args=dict(low_demand_share=F(2,5),high_demand_share=F(4,5),adult_equivalent_mass=1000,
                  moving_cost_usd=500,slots=300,net_owner_pv_per_adult=2,extraction_gain_pv=300,
                  assume_emergency_capacity_transfers=True)
        profile['source_url']+='?changed-provenance'
        changed=evaluate_nested_demand(profile,**args)
        self.assertNotEqual(original['profile_sha256'],changed['profile_sha256'])
        self.assertEqual(original['input_sha256'],changed['input_sha256'])
        self.assertEqual(original['incremental_departure_mass'],changed['incremental_departure_mass'])
        self.assertIn('not_source_authenticated',changed['profile_status'])
