from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
import unittest
from institutional_lab.integer_households import allocate,iter_households,MAX_HOUSEHOLDS
from tests.test_empirical_household_joint import source_fixture


class IntegerHouseholdTests(unittest.TestCase):
    def test_quota_total_and_zeros_across_sizes(self):
        source=source_fixture()
        for n in range(101):
            r=allocate(source,n)
            self.assertEqual(sum(c['households'] for c in r['cells']),n)
            for c in r['cells']:
                q=F(c['expected_households_exact']);actual=c['households']
                self.assertLess(abs(actual-q),1)
                self.assertEqual(c['resident_slots'],actual*c['size'])
                if not q:self.assertEqual(actual,0)
            self.assertEqual(r['diagnostics']['resident_slots'],sum(c['resident_slots'] for c in r['cells']))

    def test_source_scale_exact_and_person_total_not_forced(self):
        r=allocate(source_fixture(),20)
        self.assertEqual(r['diagnostics']['joint_total_variation_exact'],'0')
        self.assertEqual(r['diagnostics']['resident_slots'],69)
        small=allocate(source_fixture(),3)['diagnostics']
        self.assertEqual(small['resident_slots'],5)
        self.assertEqual(small['expected_resident_slots_exact'],'207/20')
        self.assertEqual(small['resident_slot_error_exact'],'-107/20')
        self.assertEqual(small['omitted_supported_cells'],2)
        self.assertEqual(small['omitted_source_household_share_exact'],'1/4')

    def test_tie_break_and_input_order_independence(self):
        source=source_fixture()
        for row in source['by_type_size_income']:
            if row['households_wgtp']:
                row['sample_households']=1;row['households_wgtp']=1;row['resident_slots_np_x_wgtp']=row['size']
        original=deepcopy(source)
        r=allocate(source,1)
        nonzero=[c for c in r['cells'] if c['households']]
        self.assertEqual([(c['household_type'],c['size'],c['income_bin']) for c in nonzero],[('family',2,1)])
        source['by_type_size_income'].reverse()
        self.assertEqual(allocate(source,1),r)
        self.assertEqual(allocate(original,1),r)

    def test_household_iterator_preserves_bins_without_person_invention(self):
        source=source_fixture();before=deepcopy(source)
        records=list(iter_households(source,20))
        self.assertEqual([r['synthetic_household_id'] for r in records],list(range(20)))
        self.assertEqual(sum(r['size'] for r in records),69)
        self.assertEqual(Counter((r['household_type'],r['size'],r['income_bin']) for r in records),
            {('family',2,1):10,('family',8,16):3,('nonfamily',1,1):5,('nonfamily',10,5):2})
        self.assertNotIn('income',records[0]);self.assertNotIn('age',records[0])
        self.assertEqual(source,before)

    def test_empty_and_invalid_controls(self):
        empty=allocate(source_fixture(empty=True),0)
        self.assertIsNone(empty['diagnostics']['joint_total_variation_exact'])
        self.assertIsNone(empty['diagnostics']['omitted_source_household_share_exact'])
        self.assertEqual(list(iter_households(source_fixture(),0)),[])
        with self.assertRaises(ValueError):allocate(source_fixture(empty=True),1)
        for n in (-1,True,1.0,MAX_HOUSEHOLDS+1):
            with self.assertRaises(ValueError):allocate(source_fixture(),n)
        bad=source_fixture();bad['by_type_size_income'].pop()
        with self.assertRaises(ValueError):allocate(bad,10)
        self.assertEqual(sum(c['households'] for c in allocate(source_fixture(),MAX_HOUSEHOLDS)['cells']),MAX_HOUSEHOLDS)

    def test_marginal_errors_and_tv_reconstruct(self):
        r=allocate(source_fixture(),7);cells=r['cells']
        for field,key in [('household_type','type_marginals'),('size','size_marginals'),('income_bin','income_marginals')]:
            for row in r['diagnostics'][key]:
                selected=[c for c in cells if c[field]==row['value']]
                self.assertEqual(row['households'],sum(c['households'] for c in selected))
                self.assertEqual(F(row['household_error_exact']),sum((F(c['household_error_exact']) for c in selected),F(0)))
        self.assertEqual(F(r['diagnostics']['joint_total_variation_exact']),sum(abs(F(c['household_error_exact'])) for c in cells)/14)
