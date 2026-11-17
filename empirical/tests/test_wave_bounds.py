from datetime import date
from fractions import Fraction as F
from itertools import product
import unittest
from empirical.residential_mobility import observe as o, wave_bounds as w
from empirical.tests.test_endpoint_bounds import A,B,X,resident


def wave(month, old, current, coverage='households_only'):
    return (o.Snapshot(date(2023,month,1),tuple(old),coverage),
            o.Snapshot(date(2024,month,1),tuple(current),coverage))


class WaveBoundsTests(unittest.TestCase):
    def test_count_pooling_not_equal_wave_average(self):
        first=wave(1,[resident('a',A)],[resident('a',B)])
        second=wave(2,[resident(str(i),A) for i in range(9)],
                       [resident(str(i),A) for i in range(9)])
        r=w.aggregate([second,first],benchmark_use='unknown')
        self.assertEqual(r['changed_residence_share_bounds']['lower_share_exact'],'1/10')
        self.assertEqual(r['changed_residence_share_bounds']['upper_share_exact'],'1/10')
        self.assertEqual(r['observation_dates'],['2024-01-01','2024-02-01'])
        self.assertEqual(r['pooled_person_observations']['minimum'],10)
        self.assertIn('household-only coverage does not match ACS',r['original_export_blockers'])
        self.assertFalse(r['original_export_eligible'])
        self.assertNotIn('evaluator_payload',r)

    def test_known_and_optional_counts_pooled_before_division(self):
        first=wave(1,[resident('a',A)],[resident('a',B),resident('unknown',o.Residence(None))])
        second=wave(2,[resident('b',A)],[resident('b',A),resident('new',A)])
        r=w.aggregate([first,second],benchmark_use='used_for_tuning')
        self.assertEqual(r['pooled_person_observations']['minimum'],3)
        self.assertEqual(r['pooled_person_observations']['maximum'],4)
        self.assertEqual(r['changed_residence_share_bounds'],{
            'known_cohort_count_bounds':{'lower_count':1,'upper_count':2},
            'lower_share_exact':'1/4','upper_share_exact':'3/4'})
        self.assertEqual(r['optional_person_observations']['unknown_region_only'],1)
        self.assertEqual(r['benchmark_use'],'used_for_tuning')

    def test_shared_people_count_as_observations_not_independent_people(self):
        pairs=[wave(m,[resident('same-person',A)],[resident('same-person',A)]) for m in (1,2)]
        r=w.aggregate(pairs,benchmark_use='unknown')
        self.assertEqual(r['pooled_person_observations']['minimum'],2)
        self.assertEqual(r['changed_residence_share_bounds']['upper_share_exact'],'0')
        self.assertIn('not independent',r['scope'])

    def test_all_small_relaxed_two_wave_completions_are_covered(self):
        # Enumerate missing-history category and optional membership in each wave.
        partial=[]
        for month in (1,2):
            partial.append(wave(month,[resident(f'fixed{month}',A)],
                [resident(f'fixed{month}',A),resident(f'missing{month}',A),resident(f'optional{month}',o.Residence(None))]))
        r=w.aggregate(partial,benchmark_use='unknown')['changed_residence_share_bounds']
        for missing in product((0,1),repeat=2):
            for optional in product((None,0,1),repeat=2):
                den=4+sum(x is not None for x in optional)
                value=F(sum(missing)+sum(x==1 for x in optional),den)
                self.assertLessEqual(F(r['lower_share_exact']),value)
                self.assertGreaterEqual(F(r['upper_share_exact']),value)

    def test_existing_global_history_and_duplicates_rejected(self):
        first=wave(1,[resident('p',A)],[resident('p',A)])
        with self.assertRaisesRegex(ValueError,'duplicate observation date'):
            w.aggregate([first,first],benchmark_use='unknown')
        conflicting=wave(2,[resident('q',o.Residence(o.DOMESTIC,'a','elsewhere','s1'))],
                           [resident('q',o.Residence(o.DOMESTIC,'a','elsewhere','s1'))])
        with self.assertRaisesRegex(ValueError,'geography'):
            w.aggregate([first,conflicting],benchmark_use='unknown')
        with self.assertRaisesRegex(ValueError,'at least one'):
            w.aggregate([],benchmark_use='unknown')
        with self.assertRaisesRegex(ValueError,'benchmark_use'):
            w.aggregate([first],benchmark_use='invented')

    def test_mixed_coverage_rejected(self):
        first=wave(1,[],[])
        second=wave(2,[],[],'household_and_group_quarters')
        with self.assertRaisesRegex(ValueError,'common coverage'):
            w.aggregate([first,second],benchmark_use='unknown')

    def test_empty_and_optional_only_cohorts(self):
        empty=w.aggregate([wave(1,[],[])],benchmark_use='unknown')
        self.assertIsNone(empty['changed_residence_share_bounds']['lower_share_exact'])
        optional=w.aggregate([wave(1,[],[resident('x',o.Residence(None))])],benchmark_use='unknown')
        self.assertTrue(optional['pooled_person_observations']['empty_completion_possible'])
        self.assertEqual(optional['changed_residence_share_bounds']['lower_share_exact'],'0')
        self.assertEqual(optional['changed_residence_share_bounds']['upper_share_exact'],'1')

    def test_original_monthly_export_status_is_preserved_not_reinterpreted(self):
        births=[date(2024-age,1,1) for age in o.AGE_STARTS]
        records=[resident(f'p{i}',A,birth=birth) for i,birth in enumerate(births)]
        pairs=[wave(month,records,records,'household_and_group_quarters') for month in range(1,13)]
        r=w.aggregate(pairs,benchmark_use='not_used_for_tuning_declared')
        self.assertEqual(r['original_export_blockers'],[])
        self.assertTrue(r['original_export_eligible'])
        self.assertFalse(r['scientific_validity_established'])
        self.assertNotIn('evaluator_payload',r)
