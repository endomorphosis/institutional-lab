"""Independent subset enumeration and binomial-ratio audit."""

from fractions import Fraction as F
from itertools import combinations
from math import comb
import unittest

from empirical.verification_coverage.audit import audit, coverage, first_at_least, hit_probability


class TestVerificationCoverage(unittest.TestCase):
    def test_exhaustive_small_rosters(self):
        for n in range(9):
            for marked in range(n+1):
                got = []
                for draws in range(n+1):
                    samples = list(combinations(range(n), draws))
                    hit = F(sum(any(i < marked for i in s) for s in samples), len(samples))
                    self.assertEqual(hit_probability(n, marked, draws), hit)
                    got.append(hit)
                for target in (0, F(1, 2), F(19, 20), 1):
                    first = next((k for k, hit in enumerate(got) if hit >= target), None)
                    self.assertEqual(first_at_least(n, marked, target), first)

    def test_figure_replay_and_exact_threshold(self):
        observed = audit()
        c = observed["fixed_outcome_replay"]
        self.assertEqual(c["recorded_outcomes_0_1_2_initial_flags"], [735, 824, 2376])
        self.assertEqual(c["full_recording_any_flag_share"], F(3200, 3935))
        self.assertEqual(c["full_recording_both_flag_share"], F(2376, 3935))
        self.assertEqual(c["flagged_only_any_flag_share"], 1)
        self.assertEqual(c["flagged_only_both_flag_share"], F(2376, 3200))
        rec = observed["hypothetical_uniform_sample"]
        self.assertEqual(rec["least_fixed_sample_reaching_target"], 1777)
        # Unordered subsets use a different formula than the product in the assay.
        n, m = 437096, 735
        for k, reaches in ((100, False), (500, False), (1776, False), (1777, True)):
            miss = F(comb(n-m, k), comb(n, k))
            self.assertEqual(hit_probability(n, m, k), 1-miss)
            self.assertEqual(miss <= F(1, 20), reaches)

    def test_undefined_rates_and_invalid_counts(self):
        self.assertIsNone(coverage(0, 0, 0)["full_recording_any_flag_share"])
        self.assertIsNone(coverage(1, 0, 0)["flagged_only_any_flag_share"])
        for args in ((1, 1, -1), (1, 2, 1), (False, 0, 0), (1, 0, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                hit_probability(*args)
        with self.assertRaises(ValueError):
            coverage(-1, 0, 0)
        for target in (F(-1, 2), F(3, 2), 0.95, True):
            with self.subTest(target=target), self.assertRaises(ValueError):
                first_at_least(3, 1, target)
