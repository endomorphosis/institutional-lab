from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import random
import unittest
from institutional_lab.controlled_households import size_plan,allocate
from tests.test_empirical_household_joint import source_fixture


class ControlledHouseholdTests(unittest.TestCase):
    def test_exhaustive_independent_quota_box_optimum(self):
        rng=random.Random(1805)
        for _ in range(35):
            weights=[rng.randrange(1,10) for _ in range(6)]+[0]*14
            n=rng.randrange(1,30);q=[F(n*w,sum(weights)) for w in weights]
            floor=[x.numerator//x.denominator for x in q]
            choices=[i for i,x in enumerate(q) if x.denominator!=1]
            feasible={}
            for bits in product((0,1),repeat=len(choices)):
                counts=list(floor);raised=tuple(i+1 for i,b in zip(choices,bits) if b)
                for i,b in zip(choices,bits):counts[i]+=b
                if sum(counts)!=n:continue
                slots=sum((i+1)*v for i,v in enumerate(counts))
                candidate=(sum(abs(v-x) for v,x in zip(counts,q)),raised,counts)
                if slots not in feasible or candidate[:2]<feasible[slots][:2]:feasible[slots]=candidate
            for slots in range(n,6*n+1):
                plan=size_plan(weights,n,slots)
                self.assertEqual(plan['reachable_resident_slot_totals'],sorted(feasible))
                self.assertEqual(plan['feasible_within_size_quota_box'],slots in feasible)
                if slots in feasible:
                    error,raised,counts=feasible[slots]
                    self.assertEqual(plan['size_households'],counts)
                    self.assertEqual(F(plan['size_count_l1_error_exact']),error)
                    self.assertEqual(plan['rounded_up_sizes'],list(raised))

    def test_infeasible_box_does_not_claim_global_impossibility(self):
        plan=size_plan([8,1,1]+[0]*17,10,14)
        self.assertFalse(plan['feasible_within_size_quota_box'])
        self.assertEqual(plan['reachable_resident_slot_totals'],[13])
        # A supported allocation [7,2,1] does have10 households and14 slots,
        # but violates this deliberately declared exact-size-quota box.
        self.assertEqual(7+2+1,10);self.assertEqual(7+2*2+3,14)

    def test_reachable_holes_are_retained(self):
        plan=size_plan([0,1,0,1]+[0]*16,1,3)
        self.assertEqual(plan['reachable_resident_slot_totals'],[2,4])
        self.assertFalse(plan['feasible_within_size_quota_box'])

    def test_supported_joint_reconciliation_and_conditional_quota(self):
        source=source_fixture();before=deepcopy(source)
        result=allocate(source,20,69)
        self.assertTrue(result['size_plan']['feasible_within_size_quota_box'])
        self.assertEqual(sum(c['households'] for c in result['cells']),20)
        self.assertEqual(sum(c['resident_slots'] for c in result['cells']),69)
        self.assertEqual(result['diagnostics']['joint_total_variation_from_original_exact'],'0')
        for c in result['cells']:
            self.assertLess(abs(c['households']-F(c['conditional_size_quota_exact'])),1)
            if F(c['original_quota_exact'])==0:self.assertEqual(c['households'],0)
        source['by_type_size_income'].reverse()
        self.assertEqual(allocate(source,20,69),result)
        self.assertEqual(allocate(before,20,69),result)
        for key in ('type_marginals','income_marginals'):
            self.assertEqual(sum(r['actual_households'] for r in result['diagnostics'][key]),20)
            self.assertEqual(sum(F(r['original_quota_exact']) for r in result['diagnostics'][key]),20)

    def test_original_joint_quota_error_can_exceed_one(self):
        source=source_fixture(empty=True)
        masses={('nonfamily',1,1):90,('family',2,1):9,('nonfamily',2,1):1}
        for row in source['by_type_size_income']:
            weight=masses.get((row['household_type'],row['size'],row['income_bin']),0)
            row['households_wgtp']=weight;row['resident_slots_np_x_wgtp']=weight*row['size']
            row['sample_households']=int(weight>0)
        result=allocate(source,11,13)
        self.assertEqual(result['diagnostics']['max_absolute_original_cell_quota_error_exact'],'101/100')
        self.assertLess(F(result['diagnostics']['max_absolute_conditional_cell_quota_error_exact']),1)

    def test_empty_invalid_and_no_payload_on_infeasible(self):
        empty=allocate(source_fixture(empty=True),0,0)
        self.assertTrue(empty['size_plan']['feasible_within_size_quota_box'])
        self.assertIsNone(empty['diagnostics']['joint_total_variation_from_original_exact'])
        result=allocate(source_fixture(),0,1)
        self.assertFalse(result['size_plan']['feasible_within_size_quota_box'])
        self.assertIsNone(result['cells']);self.assertIsNone(result['diagnostics'])
        for n,s in ((True,0),(1,True),(-1,0),(1,-1),(1000001,1),(1,20000001)):
            with self.assertRaises(ValueError):size_plan([1]*20,n,s)
        for w in ([],[True]*20,[-1]*20):
            with self.assertRaises(ValueError):size_plan(w,1,1)
        with self.assertRaises(ValueError):size_plan([0]*20,1,1)
