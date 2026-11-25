"""Route, event and arithmetic checks for procurement review holds."""

from fractions import Fraction as F
from itertools import product
import unittest

from validation.procurement_review_window.assay import contrast as previous
from validation.procurement_window_hold.assay import contrast, evaluate, trace


PAIRS = tuple(product((False, True), repeat=2))


class ProcurementWindowHoldTests(unittest.TestCase):
    def test_path_capacity_partition(self):
        histories = ((False, False, False),) + tuple(
            (True, yes, slow) for yes, slow in PAIRS
        )
        for (flag, yes, slow), extend, hold, outside in product(
            histories, (False, True), PAIRS, PAIRS
        ):
            row = trace(flag, yes, slow, extend, hold, outside)
            origin = [d for _, d in row["origin_moves"]]
            for i, d in enumerate(("B", "C")):
                self.assertEqual(origin.count(d) + row["outside_admitted"].count(d) +
                                 row["vacant_at_end"][d], 1)
                self.assertEqual(d in row["outside_blocked_by_hold"],
                                 bool(flag and slow and outside[i] and hold[i]))
                self.assertEqual(row["a_receipts_shifted_by_place"][d], 2 * origin.count(d))
            self.assertEqual(row["a_receipts_remaining"] +
                             sum(row["a_receipts_shifted_by_place"].values()), 6)
            self.assertEqual(len(set(p for p, _ in row["origin_moves"])), len(origin))
            if not (flag and yes and slow and extend):
                self.assertEqual(row["late_applicants"], [])

    def test_separate_exact_oracle(self):
        values = (F(0), F("2/3"), F(1))
        for (p, c, f), extend, hold, outside in product(
            product(values, repeat=3), (False, True), PAIRS, PAIRS
        ):
            avail = sum(reserved or not contested for reserved, contested in zip(hold, outside))
            displaced = sum(reserved and contested for reserved, contested in zip(hold, outside))
            row = evaluate(p, c, f, True, extend, hold, outside)
            self.assertEqual(sum(e["mass"] for e in row["events"]), 1)
            self.assertEqual(row["expected_a_moves"], p * c * (2 * f + (1 - f) * extend * avail))
            self.assertEqual(row["expected_fine"], p * c * 4)
            self.assertEqual(row["expected_outside_moves"],
                             (1 - p * c * f) * sum(outside) - p * (1 - f) * displaced)
            self.assertEqual(row["expected_payoff"],
                             F("5/2") - row["expected_fine"] - 2 * row["expected_a_moves"])

    def test_fixed_window_matches_previous_regardless_of_outside_and_hold(self):
        confirms = (F("1/5"), F("9/10"))
        for q, hold, outside in product((0, F("3/4"), 1), PAIRS, PAIRS):
            old = previous(confirms, (q, q), "confirmed")
            new = contrast(False, hold, outside, fast=q)
            self.assertEqual(new["split_advantage"], old["split_advantage"])

    def test_arrival_pressure_and_matching(self):
        examples = (
            (False, (True, True), (True, True), "1/20"),
            (True, (False, False), (True, True), "1/20"),
            (True, (True, False), (True, True), "-1/8"),
            (True, (True, True), (True, True), "-3/10"),
            (True, (False, False), (True, False), "-1/8"),
            (True, (False, True), (True, False), "-1/8"),
            (True, (True, False), (True, False), "-3/10"),
            (True, (False, False), (False, False), "-3/10"),
        )
        for extend, hold, outside, margin in examples:
            self.assertEqual(contrast(extend, hold, outside)["split_advantage"], F(margin))
        self.assertEqual(trace(True, True, True, True, (False, True), (True, True))["late_moves"],
                         [("h1", "C")])
        clock_only = trace(True, True, True, True, (False, False), (True, True))
        self.assertEqual(clock_only["late_applicants"], ["h1", "h2", "h3"])
        self.assertEqual(clock_only["late_moves"], [])
        physical_only = trace(True, True, True, False, (True, False), (True, True))
        self.assertEqual(physical_only["unused_held"], ["B"])
        self.assertEqual(physical_only["outside_blocked_by_hold"], ["B"])

    def test_holds_commit_before_review_outcome(self):
        row = contrast(True, (True, False), (True, True))["lawful"]
        self.assertEqual(row["expected_outside_blocked_by_hold"], F("1/80"))
        self.assertEqual(row["expected_unused_held"], F("1/100"))
        reversed_path = trace(True, False, True, True, (True, False), (True, True))
        self.assertEqual(reversed_path["unused_held"], ["B"])
        self.assertEqual(reversed_path["outside_blocked_by_hold"], ["B"])
        self.assertEqual(reversed_path["a_receipts_remaining"], 6)
        self.assertEqual(reversed_path["fine"], 0)

    def test_impossible_events_are_rejected(self):
        for probabilities in ((-1, 0, 0), (0, 2, 0), (0, 0, 2)):
            with self.assertRaises(ValueError):
                evaluate(*probabilities, False, False, (False, False), (False, False))
        with self.assertRaises(ValueError):
            trace(False, True, False, True, (True, True), (False, False))
        with self.assertRaises(ValueError):
            trace(True, True, False, True, (True,), (False, False))
