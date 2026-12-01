"""Verify fixed marginals, separate ledgers and sharp finite-support bounds."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import unittest

from validation.pooled_claim_moments import assay


class PooledClaimMomentsTest(unittest.TestCase):
    def test_every_state_matches_implied_settlement(self):
        for s in product((0, 1), repeat=4):
            paid_local = int(bool(s[0] or s[2])) + int(bool(s[1] or s[3]))
            paid_pool = min(2, sum(s))
            self.assertEqual(assay.unpaid(s), (sum(s) - paid_local, sum(s) - paid_pool))
            self.assertGreaterEqual(paid_pool, paid_local)

    def test_independent_and_parity_joints_match(self):
        for law in assay.laws().values():
            for i in range(4):
                for j in range(i + 1, 4):
                    for a, b in product((0, 1), repeat=2):
                        self.assertEqual(sum(p for s, p in law.items() if s[i] == a and s[j] == b),
                                         Fraction(1, 4))

    def test_exact_gain_and_probability(self):
        results = assay.build()["laws"]
        for k, exp in {
            "even_parity": ("1/4", "1/4", "1/8"),
            "independent": ("3/8", "1/8", "5/16"),
            "odd_parity": ("1/2", "0", "1/2"),
        }.items():
            r = results[k]
            self.assertEqual(r["expected_unpaid_separate"], "1/2")
            self.assertEqual((r["expected_unpaid_pooled"], r["expected_unpaid_avoided_by_pooling"],
                              r["probability_pooled_has_unpaid"]), exp)

    def test_moment_bounds_against_discrete_mass_oracle(self):
        results = set()
        for q in product(range(17), repeat=4):
            m = 16 - sum(q)
            if m < 0:
                continue
            counts = (*q, m)
            if (sum(k*n for k, n in enumerate(counts)) != 32
                    or sum((k-2)**2*n for k, n in enumerate(counts)) != 16):
                continue
            results.add(Fraction(sum(max(0, k-2)*n for k, n in enumerate(counts)), 16))
        self.assertEqual((min(results), max(results)), (Fraction(1, 4), Fraction(1, 2)))

    def test_byte_replay(self):
        self.assertEqual(assay.render(), Path(assay.__file__).with_name("report.json").read_text())
