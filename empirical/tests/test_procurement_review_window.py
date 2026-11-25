"""Exact appeal-window checks against a contrast oracle and the prior assay."""

from fractions import Fraction as F
from itertools import product
import unittest

from validation.procurement_exit import assay as base
from validation.procurement_review_window.assay import contrast, evaluate


class ReviewWindowTests(unittest.TestCase):
    def test_closed_form_on_grid(self):
        ps = (F(0), F("1/3"), F(1))
        for (c0, c1, t0, t1), stage, cap in product(
            product(ps, repeat=4), ("initial", "confirmed"), product(range(2), repeat=2)
        ):
            diff = c1 * F("2/5") - c0 * F("1/20")
            timely_diff = t1 * c1 * F("2/5") - t0 * c0 * F("1/20")
            cash = F("7/20") if stage == "initial" else diff
            row = contrast((c0, c1), (t0, t1), stage, cap)
            self.assertEqual(row["split_advantage"],
                             F("5/2") - 4 * cash - 2 * sum(cap) * timely_diff)
            for action in ("lawful", "fragmented"):
                events = row[action]["events"]
                self.assertEqual(sum(e["mass"] for e in events.values()), 1)
                for event in events.values():
                    self.assertGreaterEqual(event["mass"], 0)
                    trace = event["trace"]
                    self.assertEqual(trace["source_receipts"] +
                                     sum(trace["destination_receipts"].values()), 6)

    def test_no_review_reproduces_the_original(self):
        for cap, stage in product(product(range(2), repeat=2), ("initial", "confirmed")):
            new = contrast((1, 1), (1, 1), stage, cap)
            old = base.contrast(True, True, cap)
            self.assertEqual(new["split_advantage"], old["split_advantage"])
            for action in ("lawful", "fragmented"):
                self.assertEqual(new[action]["expected_moves"], old[action]["expected_moves"])

    def test_late_final_fine_with_no_moves(self):
        for stage in ("late_confirmation", "reversed"):
            row = evaluate(1, F("1/2"), 0, False, "confirmed", (1, 1))
            trace = row["events"][stage]["trace"]
            self.assertFalse(trace["applicants"])
            self.assertFalse(trace["moves"])
            self.assertEqual(trace["penalty_paid"], 4 if stage == "late_confirmation" else 0)

    def test_review_can_preserve_separation_but_miss_the_window(self):
        c = (F("1/5"), F("9/10"))
        for t, margin in (("1", "-3/10"), ("4/5", "-1/50"), ("11/14", "0"), ("3/4", "1/20")):
            for stage in ("initial", "confirmed"):
                row = contrast(c, (F(t),) * 2, stage)
                self.assertEqual(row["split_advantage"], F(margin))
        lawful = contrast(c, (1, 1), "confirmed")["lawful"]
        self.assertEqual(lawful["expected_penalty"], F("1/25"))
        self.assertEqual(lawful["expected_source_loss"], F("1/25"))

    def test_charge_stage_changes_choice_under_lossy_review(self):
        c = (F("2/5"), F("4/5"))
        self.assertEqual(contrast(c, (1, 1), "initial")["split_advantage"], F("-1/10"))
        self.assertEqual(contrast(c, (1, 1), "confirmed")["split_advantage"], F("1/10"))

    def test_invalid_inputs(self):
        for probabilities in ((-1, 0, 0), (1, 2, 0), (1, 0, 2)):
            with self.assertRaises(ValueError):
                evaluate(*probabilities, True, "initial", (1, 1))
        with self.assertRaises(ValueError):
            evaluate(1, 1, 1, True, "unknown", (1, 1))
