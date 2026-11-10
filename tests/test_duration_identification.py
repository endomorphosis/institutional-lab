from fractions import Fraction as F
from itertools import product
import json
import unittest

from institutional_lab.duration_identification import prevalent_survival_bounds
from institutional_lab.stationary_duration_labor import stationary_duration_labor


class DurationIdentificationTests(unittest.TestCase):
    def check_witness(self, witness, mean, cap=None):
        pmf = {row['duration']: F(row['probability']) for row in witness['new_spell_pmf']}
        self.assertEqual(sum(pmf.values()), 1)
        self.assertEqual(sum(d * p for d, p in pmf.items()), mean)
        self.assertGreaterEqual(min(pmf), 1)
        self.assertGreater(min(pmf.values()), 0)
        if cap is not None:
            self.assertLessEqual(max(pmf), cap)
        # Sum equilibrium probabilities over actual ages, independently of
        # the closed residual-life formula used by the implementation.
        if max(pmf) <= 100:
            age_mass = {a: sum(p for d, p in pmf.items() if d >= a) / mean
                        for a in range(1, max(pmf) + 1)}
            for t, actual in enumerate(witness['prevalent_no_first_exit_probability']):
                expected = sum(age_mass.get(a + t, F(0)) for a in age_mass)
                self.assertEqual(F(actual), expected)
        return pmf

    def test_exact_examples_and_attainment(self):
        r = prevalent_survival_bounds(F(2, 5), horizon=4)
        self.assertEqual(list(map(F, r['lower'])), [1, F(3, 5), F(1, 5), 0, 0])
        self.assertEqual(list(map(F, r['upper_supremum'])), [1] + [F(3, 5)] * 4)
        self.assertEqual(r['upper_attained'], [True, True, False, False, False])
        self.assertEqual(self.check_witness(r['lower_attaining_witness'], F(5, 2)), {2: F(1, 2), 3: F(1, 2)})
        self.check_witness(r['upper_approach_example'], F(5, 2))
        self.assertNotIn('upper_attaining_witness', r)

    def test_cap_extrema_match_all_two_point_vertices(self):
        # A probability simplex with fixed mean has vertices on <=2 atoms.
        for cap in range(1, 9):
            for quarters in range(4, 4 * cap + 1):
                mean = F(quarters, 4)
                r = prevalent_survival_bounds(1 / mean, maximum_duration=cap)
                candidates = []
                for lo in range(1, cap + 1):
                    for hi in range(lo, cap + 1):
                        if lo <= mean <= hi:
                            if lo == hi:
                                candidates.append({lo: F(1)})
                            else:
                                candidates.append({lo: (hi - mean)/(hi-lo), hi: (mean-lo)/(hi-lo)})
                for t in range(13):
                    values = [sum(p * max(d-t, 0) for d, p in law.items())/mean for law in candidates]
                    self.assertEqual(F(r['lower'][t]), min(values))
                    self.assertEqual(F(r['upper_supremum'][t]), max(values))
                self.check_witness(r['lower_attaining_witness'], mean, cap)
                self.check_witness(r['upper_attaining_witness'], mean, cap)
                self.assertTrue(all(r['upper_attained']))

    def test_all_small_duration_laws_satisfy_bounds(self):
        for counts in product(range(3), repeat=5):
            if not sum(counts):
                continue
            law = {d: F(n, sum(counts)) for d, n in enumerate(counts, 1)}
            mean = sum(d*p for d,p in law.items())
            uncapped = prevalent_survival_bounds(1/mean)
            capped = prevalent_survival_bounds(1/mean, maximum_duration=5)
            survival = [sum(max(d-t,0)*p for d,p in law.items())/mean for t in range(13)]
            for r in (uncapped, capped):
                for t, value in enumerate(survival):
                    self.assertLessEqual(F(r['lower'][t]), value)
                    self.assertLessEqual(value, F(r['upper_supremum'][t]))
                    if not r['upper_attained'][t]:
                        self.assertLess(value, F(r['upper_supremum'][t]))

    def test_upper_approach_and_cap_sensitivity(self):
        e = F(2, 5)
        previous = [F(0)]*13
        for cap in (3, 12, 120, 1200, 12000):
            r = prevalent_survival_bounds(e, maximum_duration=cap)
            curve = list(map(F, r['upper_supremum']))
            self.assertTrue(all(a <= b for a,b in zip(previous,curve)))
            for t in range(1,min(13,cap+1)):
                self.assertEqual(1-e-curve[t], (1-e)*F(t-1,cap-1))
            previous = curve
        self.assertLess(1-e-previous[12], F(1,1000))

    def test_certain_exit_zero_horizon_and_forced_duration(self):
        for cap in (None, 1, 8):
            r = prevalent_survival_bounds(1, maximum_duration=cap)
            self.assertEqual(r['lower'], ['1']+['0']*12)
            self.assertEqual(r['lower'],r['upper_supremum'])
            self.assertTrue(all(r['upper_attained']))
        r = prevalent_survival_bounds(F(1,4), maximum_duration=4)
        self.assertEqual(r['lower'],r['upper_supremum'])
        self.assertEqual(r['lower_attaining_witness']['new_spell_pmf'], [dict(duration=4,probability='1')])
        r = prevalent_survival_bounds(F(1,3), horizon=0)
        self.assertEqual(r['lower'],['1'])
        self.assertEqual(r['upper_attained'],[True])
        json.dumps(r,allow_nan=False)

    def test_witnesses_reproduce_complete_aggregate_rows(self):
        matrix = ((F(1,2),F(1,3),F(1,6)),(F(1,4),F(1,2),F(1,4)),(F(1,3),F(1,3),F(1,3)))
        baseline = stationary_duration_labor((matrix,))
        for label in ('lower_attaining_witness','upper_attaining_witness'):
            laws = []
            for i in range(3):
                r = prevalent_survival_bounds(1-matrix[i][i], maximum_duration=7)
                laws.append({row['duration']:F(row['probability']) for row in r[label]['new_spell_pmf']})
            matrices = []
            for age in range(1,8):
                rows = []
                for i,law in enumerate(laws):
                    risk = sum(p for d,p in law.items() if d>=age)
                    hazard = law.get(age,F(0))/risk if risk else F(1)
                    rows.append(tuple(1-hazard if j==i else hazard*matrix[i][j]/(1-matrix[i][i]) for j in range(3)))
                matrices.append(rows)
            actual=stationary_duration_labor(matrices)
            for key in ('implied_transition_matrix','state_shares','stationary_one_step_joint'):
                self.assertEqual(actual[key],baseline[key])
            for i,s in enumerate('EUN'):
                r=prevalent_survival_bounds(1-matrix[i][i],maximum_duration=7)
                self.assertEqual(actual['by_state'][s]['no_first_exit_probability']['prevalent_spell'],r[label]['prevalent_no_first_exit_probability'])

    def test_reject_invalid_values(self):
        for e in (True,False,0,-1,2,0.5,'1/2',None,F(1,2**128),F(2**128,2**128+1)):
            with self.subTest(e=e),self.assertRaises(ValueError): prevalent_survival_bounds(e)
        for h in (True,False,-1,13,1.0,F(1),None):
            with self.subTest(h=h),self.assertRaises(ValueError): prevalent_survival_bounds(F(1,2),horizon=h)
        for cap in (True,False,0,-1,1.0,F(2),2**128,'2',1):
            with self.subTest(cap=cap),self.assertRaises(ValueError): prevalent_survival_bounds(F(1,2),maximum_duration=cap)

    def test_large_exact_mean_sparse_witnesses(self):
        e = F(1,2**127)
        r=prevalent_survival_bounds(e,maximum_duration=2**127+1)
        self.check_witness(r['lower_attaining_witness'],1/e)
        self.check_witness(r['upper_attaining_witness'],1/e)
        self.assertLessEqual(len(r['upper_attaining_witness']['new_spell_pmf']),2)
        self.assertEqual(F(r['lower'][12]),1-12*e)


if __name__=='__main__': unittest.main()
