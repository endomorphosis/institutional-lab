from fractions import Fraction as F
import unittest

from institutional_lab.duration_moment_identification import duration_moment_bounds as bounds


class DurationMomentIdentificationTests(unittest.TestCase):
    def check_witness(self, report, witness):
        masses = [(row['duration'], F(row['probability'])) for row in witness['new_spell_pmf']]
        mean = F(report['mean_new_spell_periods'])
        h = report['supplied_horizon']
        # Independent occupied-position enumeration: every position has mass p/mu.
        waits = [(d-j, p/mean) for d, p in masses for j in range(d)]
        self.assertEqual(sum(p for t, p in waits), 1)
        curve = [sum(p for t, p in waits if t > k) for k in range(h+1)]
        self.assertEqual(curve, list(map(F, report['supplied_prevalent_survival'])))
        moments = witness['moments']
        self.assertEqual(F(moments['new_spell_second_moment']), sum(d*d*p for d, p in masses))
        self.assertEqual(F(moments['new_spell_variance']), sum((d-mean)**2*p for d, p in masses))
        self.assertEqual(F(moments['prevalent_mean_transitions_until_first_exit']), sum(t*p for t, p in waits))
        if curve[-1]:
            self.assertEqual(F(moments['conditional_mean_additional_transitions']),
                             sum((t-h)*p for t, p in waits if t > h)/curve[-1])
        else:
            self.assertIsNone(moments['conditional_mean_additional_transitions'])

    def test_geometric_prefix_capped_sharp_values(self):
        result = bounds(F(1,2), [1,F(1,2),F(1,4),F(1,8)], 7)
        expected = {'new_spell_second_moment': ('11/2','25/4'),
                    'new_spell_variance': ('3/2','9/4'),
                    'prevalent_mean_transitions_until_first_exit': ('15/8','33/16'),
                    'conditional_mean_additional_transitions': ('1','5/2')}
        for key, (lo, hi) in expected.items():
            self.assertEqual(result['bounds'][key]['lower'], lo)
            self.assertEqual(result['bounds'][key]['upper'], hi)
            self.assertTrue(result['bounds'][key]['upper_attained'])
        self.assertEqual(result['restricted_mean_transitions_through_horizon'], '7/4')
        self.check_witness(result, result['lower_attaining_witness'])
        self.check_witness(result, result['upper_attaining_witness'])

    def test_uncapped_positive_residual_is_unbounded(self):
        result = bounds(F(1,2), [1,F(1,2),F(1,4),F(1,8)])
        for row in result['bounds'].values():
            self.assertEqual(row['upper_kind'], 'unbounded')
            self.assertIsNone(row['upper'])
            self.assertIsNone(row['upper_attained'])
        family = result['unbounded_family']
        for witness in result['unbounded_family_examples']:
            self.check_witness(result, witness)
            k = max(row['duration'] for row in witness['new_spell_pmf'])
            self.assertEqual(F(witness['moments']['new_spell_second_moment']),
                             F(family['second_moment_slope_in_high_duration'])*k
                             + F(family['second_moment_intercept']))
        self.assertNotIn('upper_attaining_witness', result)

    def test_zero_residual_identifies_all_moments_and_impossible_condition(self):
        for cap in (None, 2, 3):
            result = bounds(F(2,3), [1,F(1,3),0,0], cap)
            for key in ('new_spell_second_moment', 'new_spell_variance',
                        'prevalent_mean_transitions_until_first_exit'):
                row = result['bounds'][key]
                self.assertEqual(row['lower'], row['upper'])
                self.assertEqual(row['upper_kind'], 'finite')
            self.assertIsNone(result['bounds']['conditional_mean_additional_transitions'])
            self.check_witness(result, result['lower_attaining_witness'])

    def test_deterministic_exit_and_single_step(self):
        deterministic = bounds(1, [1,0])
        self.assertEqual(deterministic['bounds']['new_spell_variance']['lower'], '0')
        self.assertEqual(deterministic['bounds']['prevalent_mean_transitions_until_first_exit']['upper'], '1')
        one_step = bounds(F(2,5), [1,F(3,5)], 5)
        self.check_witness(one_step, one_step['lower_attaining_witness'])
        self.check_witness(one_step, one_step['upper_attaining_witness'])
        self.assertEqual(one_step['bounds']['new_spell_second_moment']['lower'], '13/2')
        self.assertEqual(one_step['bounds']['new_spell_second_moment']['upper'], '10')

    def test_binding_cap_and_noninteger_tail_mean(self):
        # PMF (1: 1/2, 3: 1/4, 4: 1/4), mean 9/4, prefix through h=2.
        result = bounds(F(4,9), [1,F(5,9),F(1,3)], 4)
        self.check_witness(result, result['lower_attaining_witness'])
        self.check_witness(result, result['upper_attaining_witness'])
        binding = bounds(F(1,2), [1,F(1,2),F(1,4),F(1,8)], 4)
        for row in binding['bounds'].values():
            self.assertEqual(row['lower'], row['upper'])

    def test_prefix_refinement_narrows_bounds(self):
        # Every prefix of the same law must nest with a common hard cap.
        law = [(1,F(1,2)), (3,F(1,4)), (6,F(1,4))]
        mean = sum(d*p for d,p in law)
        curve = [sum(max(d-t,0)*p for d,p in law)/mean for t in range(7)]
        previous = None
        for h in range(1,7):
            current = bounds(1/mean, curve[:h+1], 8)
            self.check_witness(current, current['lower_attaining_witness'])
            self.check_witness(current, current['upper_attaining_witness'])
            if previous:
                for key in ('new_spell_variance', 'prevalent_mean_transitions_until_first_exit'):
                    self.assertGreaterEqual(F(current['bounds'][key]['lower']), F(previous['bounds'][key]['lower']))
                    self.assertLessEqual(F(current['bounds'][key]['upper']), F(previous['bounds'][key]['upper']))
            previous = current

    def test_invalid_inputs_reuse_joint_compatibility(self):
        bad = [(True,[1,0],None), (.5,[1,F(1,2)],None), (0,[1,1],None),
               (F(1,2),[1,F(1,2),F(1,4),F(1,4)],None),
               (F(1,2),[1,F(1,2),F(1,5),F(3,20)],4),
               (F(2,3),[1,F(1,3),0,0],1), (F(1,2),[1,F(1,2)],True),
               (F(1,2),[1,F(1,2)],1<<128),
               (F(1,2),[1]+[F(1,2)]*13,None)]
        for e, curve, cap in bad:
            with self.subTest(e=e, curve=curve, cap=cap), self.assertRaises(ValueError):
                bounds(e,curve,cap)

    def test_maximum_bit_sparse_witness(self):
        cap = (1<<128)-1
        result = bounds(F(1,cap), [1,F(cap-1,cap)], cap)
        self.assertEqual(result['bounds']['new_spell_variance']['upper'], '0')
        self.assertLessEqual(len(result['lower_attaining_witness']['new_spell_pmf']), 2)
        uncapped = bounds(F(1,cap), [1,F(cap-1,cap)])
        self.assertEqual(uncapped['bounds']['new_spell_variance']['upper_kind'], 'unbounded')
        self.assertLessEqual(len(uncapped['unbounded_family_examples'][1]['new_spell_pmf']), 2)


if __name__ == '__main__': unittest.main()
