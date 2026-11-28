from fractions import Fraction as F
from math import fsum, sqrt
import unittest

from validation.acs_pums_2025_freeze import freeze as a


def synthetic():
    return dict(schema=a.TARGET_SCHEMA, year=2025, weight_columns=list(a.WEIGHTS),
                categories=list(a.CATEGORIES),
                rows=[[g,z,[[10]*81 for _ in a.CATEGORIES]] for g,z in a.FRAME])


class PUMSFreezeTests(unittest.TestCase):
    def test_prior_only_packet_and_independent_digest(self):
        rows = a.verified_predictions()
        self.assertEqual(len(rows),765)
        self.assertEqual(a.digest(a.encoded(rows)),
                         'e92f0a28038fd08d62d764998433864993b0f3a3ce1330557ddaeeb441108ccb')
        self.assertFalse(a.packet(rows,{})['target_outcomes_included'])

    def test_one_hot_contrast_direct_oracle(self):
        p,q = [F(4,5),F(1,10),F(1,20),F(1,20)], [F(3,4),F(1,5),F(3,100),F(1,50)]
        oracle = [sum((x-(j==i))**2-(y-(j==i))**2
                      for j,(x,y) in enumerate(zip(p,q))) for i in range(4)]
        self.assertEqual(a.loss_coefficients(p,q),oracle)
        self.assertEqual(a.loss_coefficients(q,p),[-x for x in oracle])

    def test_joint_replicates_recompute_national_denominator(self):
        target = synthetic()
        target['rows'][0][2][3][1] = -1
        target['rows'][-1][2][1][27] = 78
        result = a.score_aggregates(target)
        expected_population = [765*40]*81
        expected_population[1] -= 11
        expected_population[27] += 68
        self.assertEqual(result['full_and_replicate_population'],expected_population)
        rows = a.verified_predictions()
        oracle = [[float(sum((F(x)-(j==i))**2-(F(y)-(j==i))**2
                            for j,(x,y) in enumerate(zip(*pair)))) for i in range(4)]
                  for _,_,pair in rows]
        expected = [fsum(c*v[k] for row, coeffs in zip(target['rows'],oracle)
                         for c,v in zip(coeffs,row[2]))/expected_population[k] for k in range(81)]
        self.assertEqual(result['full_and_replicate_differences'],expected)
        se = sqrt((4/80)*fsum((x-expected[0])**2 for x in expected[1:]))
        self.assertAlmostEqual(result['target_sampling_standard_error'],se,places=15)
        self.assertTrue(result['replicate_dispersion_resolved'])

    def test_equal_proportions_flag_unresolved_replicate_dispersion(self):
        target = synthetic()
        for row in target['rows']:
            for v in row[2]:
                v[5] *= 11
        result = a.score_aggregates(target)
        self.assertIsNone(result['normal_90_interval'])
        self.assertFalse(result['replicate_dispersion_resolved'])

    def test_fail_closed_bad_frame_and_weight_contract(self):
        for bad in ('omitted', 'duplicate', 'weight_order', 'float', 'negative_full', 'phantom'):
            data = synthetic()
            if bad == 'omitted':
                data['rows'].pop()
            elif bad == 'duplicate':
                data['rows'][1] = data['rows'][0]
            elif bad == 'weight_order':
                data['weight_columns'][0:2] = data['weight_columns'][0:2][::-1]
            elif bad in ('float','negative_full','phantom'):
                data['rows'][0][2][0][0] = {'float':10.0,'negative_full':-1,'phantom':0}[bad]
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                a.target_mass(data)

    def test_nonpositive_national_replicate_denominator(self):
        target = synthetic()
        for row in target['rows']:
            for v in row[2]:
                v[5] = 0
        with self.assertRaisesRegex(ValueError,'Nonpositive national'):
            a.score_aggregates(target)
