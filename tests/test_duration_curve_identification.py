from fractions import Fraction as F
from itertools import product
import json
import unittest

from institutional_lab.duration_curve_identification import identify_duration_from_prevalent_survival as identify
from institutional_lab.duration_identification import prevalent_survival_bounds


class DurationCurveIdentificationTests(unittest.TestCase):
    def check_witness(self, witness, curve, e, cap=None):
        law = {r['duration']: F(r['probability']) for r in witness['new_spell_pmf']}
        self.assertEqual(sum(law.values()), 1)
        self.assertEqual(sum(d*p for d, p in law.items()), 1/e)
        self.assertGreaterEqual(min(law), 1)
        self.assertGreater(min(law.values()), 0)
        if cap is not None:
            self.assertLessEqual(max(law), cap)
        actual = list(map(F, witness['prevalent_no_first_exit_probability']))
        self.assertEqual(actual[:-1], list(curve))
        if max(law) <= 100:
            # Each occupied position has probability p(L)/E[L], and can
            # survive t transitions exactly when age+t<=L.
            for t, value in enumerate(actual):
                expected = sum(p*e for d,p in law.items() for age in range(1,d+1) if age+t <= d)
                self.assertEqual(value, expected)
        return law

    def test_geometric_prefix_does_not_identify_later_survival(self):
        curve = [F(1), F(1,2), F(1,4), F(1,8)]
        r = identify(F(1,2), curve)
        self.assertEqual(r['identified_new_spell_pmf_prefix'], [
            dict(duration=1, probability='1/2'), dict(duration=2, probability='1/4')])
        self.assertEqual(r['remaining_new_spell_tail'], dict(
            at_least_duration=3, probability='1/4', conditional_mean_duration='4'))
        self.assertEqual(r['next_step'], dict(horizon=4, lower='0', upper_supremum='1/8',
                                            lower_attained=True, upper_attained=False))
        self.assertEqual(self.check_witness(r['lower_attaining_witness'], curve, F(1,2)),
                         {1:F(1,2), 2:F(1,4), 4:F(1,4)})
        self.check_witness(r['upper_approach_example'], curve, F(1,2))
        capped = identify(F(1,2), curve, maximum_duration=7)
        self.assertEqual(capped['next_step']['upper_supremum'], '3/32')
        self.assertTrue(capped['next_step']['upper_attained'])
        self.assertEqual(self.check_witness(capped['upper_attaining_witness'], curve, F(1,2), 7),
                         {1:F(1,2), 2:F(1,4), 3:F(3,16), 7:F(1,16)})
        for key in ('duration_calibration_established','sampling_uncertainty_quantified','whole_society_validated'):
            self.assertIs(r[key],False)
        json.dumps(r,allow_nan=False)

    def test_pointwise_feasibility_is_not_joint_feasibility(self):
        bounds = prevalent_survival_bounds(F(1,2), horizon=3)
        for curve in ((1,F(1,2),F(2,5),F(1,10)), (1,F(1,2),F(1,4),F(1,4))):
            for t, value in enumerate(curve):
                self.assertGreaterEqual(value,F(bounds['lower'][t]))
                self.assertLessEqual(value,F(bounds['upper_supremum'][t]))
                if not bounds['upper_attained'][t]:
                    self.assertLess(value,F(bounds['upper_supremum'][t]))
            with self.assertRaises(ValueError): identify(F(1,2),curve)

    def test_exhaustive_finite_laws_recover_prefix_and_contain_next_step(self):
        for counts in product(range(3),repeat=4):
            if not sum(counts): continue
            law={d:F(n,sum(counts)) for d,n in enumerate(counts,1)}
            e=1/sum(d*p for d,p in law.items())
            all_values=[sum(p*e for d,p in law.items() for age in range(1,d+1) if age+t<=d)
                        for t in range(8)]
            for h in range(1,7):
                for cap in (None,4):
                    r=identify(e,all_values[:h+1],maximum_duration=cap)
                    self.assertEqual([F(row['probability']) for row in r['identified_new_spell_pmf_prefix']],
                                     [law.get(d,F(0)) for d in range(1,h)])
                    for row in r['identified_new_spell_survival']:
                        self.assertEqual(F(row['probability']),sum(p for d,p in law.items() if d>=row['at_least_duration']))
                    self.assertLessEqual(F(r['next_step']['lower']),all_values[h+1])
                    self.assertLessEqual(all_values[h+1],F(r['next_step']['upper_supremum']))
                    self.check_witness(r['lower_attaining_witness'],all_values[:h+1],e,cap)
                    label='upper_attaining_witness' if r['next_step']['upper_attained'] else 'upper_approach_example'
                    self.check_witness(r[label],all_values[:h+1],e,cap)

    def test_one_horizon_agrees_with_prior_pointwise_bounds(self):
        for e in (1,F(1,2),F(2,5),F(1,7),F(6,7)):
            for cap in (None,7,19):
                r=identify(e,[1,1-e],maximum_duration=cap)
                b=prevalent_survival_bounds(e,horizon=2,maximum_duration=cap)
                self.assertEqual(r['next_step']['lower'],b['lower'][2])
                self.assertEqual(r['next_step']['upper_supremum'],b['upper_supremum'][2])
                self.assertEqual(r['next_step']['upper_attained'],b['upper_attained'][2])

    def test_cap_must_respect_identified_early_masses(self):
        # Last drop and survival both vanish; no remaining tail to check.
        curve=[1,F(2,3),F(1,3),0,0]
        with self.assertRaisesRegex(ValueError,'maximum duration'): identify(F(1,3),curve,maximum_duration=2)
        for cap in (3,4,12):
            r=identify(F(1,3),curve,maximum_duration=cap)
            self.assertEqual(r['remaining_new_spell_tail']['conditional_mean_duration'],None)
            self.assertEqual(r['next_step']['lower'],'0')
            self.assertEqual(r['next_step']['upper_supremum'],'0')
            self.assertEqual(self.check_witness(r['upper_attaining_witness'],curve,F(1,3),cap),{3:F(1)})

    def test_exhaustion_at_horizon_and_certain_exit(self):
        r=identify(F(1,3),[1,F(2,3),F(1,3),0],maximum_duration=3)
        self.assertEqual(r['remaining_new_spell_tail']['conditional_mean_duration'],'3')
        self.assertEqual(r['remaining_new_spell_tail']['probability'],'1')
        for h in (1,2,12):
            r=identify(1,[1]+[0]*h,maximum_duration=1)
            self.assertEqual(r['next_step']['horizon'],h+1)
            self.assertEqual(r['next_step']['upper_supremum'],'0')
            self.assertTrue(r['next_step']['upper_attained'])

    def test_cap_can_fail_despite_compatible_mean_and_pointwise_bounds(self):
        # Mean two fits cap three, but this prefix identifies a tail mean four.
        with self.assertRaisesRegex(ValueError,'maximum duration'):
            identify(F(1,2),[1,F(1,2),F(1,4),F(1,8)],maximum_duration=3)
        curve=[1,F(1,2),F(1,5),F(3,20)]
        bounds=prevalent_survival_bounds(F(1,2),horizon=3,maximum_duration=4)
        for t,value in enumerate(curve):
            self.assertLessEqual(value,F(bounds['upper_supremum'][t]))
            self.assertGreaterEqual(value,F(bounds['lower'][t]))
        identify(F(1,2),curve)  # Compatible without the cap.
        with self.assertRaisesRegex(ValueError,'maximum duration'):
            identify(F(1,2),curve,maximum_duration=4)

    def test_unrestricted_supremum_is_approached_not_attained(self):
        curve=[1,F(1,2),F(1,4),F(1,8)]
        for cap in (4,8,80,800):
            r=identify(F(1,2),curve,maximum_duration=cap)
            upper=F(r['next_step']['upper_supremum'])
            self.assertEqual(F(1,8)-upper,F(1,8*(cap-3)))
            self.assertLess(upper,F(1,8))

    def test_large_sparse_tail_does_not_expand_duration_support(self):
        e=F(1,2**127)
        curve=[1,1-e]
        r=identify(e,curve,maximum_duration=2**127+1)
        for key in ('lower_attaining_witness','upper_attaining_witness'):
            self.assertLessEqual(len(r[key]['new_spell_pmf']),2)
            self.check_witness(r[key],curve,e,2**127+1)
        self.assertEqual(r['remaining_new_spell_tail']['conditional_mean_duration'],str(2**127))

    def test_input_validation_and_no_mutation(self):
        curve=[1,F(1,2)]
        original=curve[:]
        identify(F(1,2),curve)
        self.assertEqual(curve,original)
        for e in (True,False,0,-1,2,0.5,'1/2',None,F(1,2**128)):
            with self.subTest(e=e),self.assertRaises(ValueError): identify(e,curve)
        for bad in (None,'1,1/2',iter(curve),[],[1],[1]+[0]*13,[False,F(1,2)],
                    [1,0.5],[1,'1/2'],[1,F(1,2),F(1,2**128)],
                    [1,F(1,2),-1],[1,F(1,2),2],[0,F(1,2)],[1,F(1,3)],
                    [1,F(1,2),F(3,4)]):
            with self.subTest(curve=bad),self.assertRaises(ValueError): identify(F(1,2),bad)
        for cap in (True,False,0,-1,1.0,F(2),2**128,'2',1):
            with self.subTest(cap=cap),self.assertRaises(ValueError): identify(F(1,2),curve,maximum_duration=cap)


if __name__=='__main__': unittest.main()
