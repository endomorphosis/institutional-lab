"""Executable conformance checks, not a proof of Python/Lean refinement."""
from fractions import Fraction as F
from math import lcm
import unittest
from empirical.pums_mobility.transfer import brier


class BrierFormalBridgeTests(unittest.TestCase):
    def test_common_denominator_categorical_and_contrast(self):
        # Include endpoints, unequal denominators and signed replica estimates.
        values = (F(0), F(1), F(1, 3), F(2, 7), F(-1, 5), F(6, 5))
        for p in values:
            for q in values:
                for r in values:
                    d = lcm(p.denominator, q.denominator, r.denominator)
                    P, Q, R = (int(x*d) for x in (p, q, r))
                    scaled_p = 2*(P*P-2*P*R+R*d)
                    scaled_q = 2*(Q*Q-2*Q*R+R*d)
                    categorical = R*((d-P)**2+(P-d)**2)+(d-R)*(P*P+(-P)**2)
                    self.assertEqual(categorical, d*scaled_p)
                    self.assertEqual(F(scaled_p, d*d), brier(p, r))
                    self.assertEqual(F(scaled_p-scaled_q, d*d), brier(p, r)-brier(q, r))
                    self.assertEqual(scaled_p-scaled_q, 2*(P-Q)*(P+Q-2*R))

    def test_two_coordinate_not_single_coordinate_score(self):
        for p in (F(0), F(1), F(1, 3)):
            for r in (F(0), F(1), F(2, 7)):
                explicit = r*((p-1)**2+(1-p)**2)+(1-r)*(p*p+(-p)**2)
                self.assertEqual(brier(p, r), explicit)
                scalar = r*(1-p)**2+(1-r)*p*p
                self.assertEqual(brier(p, r), 2*scalar)

    def test_outcome_affinity_and_equal_predictions(self):
        p, q, r, s = F(1, 3), F(4, 7), F(2, 5), F(-1, 11)
        self.assertEqual((brier(p, r)-brier(q, r))-(brier(p, s)-brier(q, s)),
                         -4*(p-q)*(r-s))
        self.assertEqual(brier(p, r)-brier(p, r), 0)
