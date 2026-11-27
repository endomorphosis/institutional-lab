from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.terminal_claim_threshold.assay import (
    SOURCE, classify, comparison, positions, report,
)


class TerminalClaimThresholdTest(unittest.TestCase):
    def test_full_report_replay(self):
        result = report()
        frozen = (Path(__file__).resolve().parents[1]
                  / "validation/terminal_claim_threshold/report.json")
        self.assertEqual(json.dumps(result, sort_keys=True, indent=2, default=str) + "\n",
                         frozen.read_text())

    def test_zero_discount_and_inclusive_boundary(self):
        result = comparison([1, -1], F(0))
        self.assertEqual(result, {
            "dated_cash_gain": 1, "terminal_weight": 0, "terminal_claim_loss_at_tie": None,
        })
        self.assertEqual(classify(1, 0, -9, 9), "request_strict_throughout")
        self.assertEqual(classify(0, 0, -9, 9), "tie_throughout")
        self.assertEqual(classify(1, F(1, 2), 2, 2), "tie_throughout")
        self.assertEqual(classify(1, F(1, 2), 2, 3), "not_uniformly_strict")

    def test_closed_bounds_against_enumerated_signed_losses(self):
        for cash, weight, lo, hi in product(range(-3, 4), (0, F(1, 2), 1),
                                           range(-3, 4), range(-3, 4)):
            if lo > hi:
                continue
            signs = set()
            for i in range(lo * 2, hi * 2 + 1):
                value = cash - weight * F(i, 2)
                signs.add((value > 0) - (value < 0))
            expected = {
                frozenset({1}): "request_strict_throughout",
                frozenset({0}): "tie_throughout",
                frozenset({-1}): "restraint_strict_throughout",
            }.get(frozenset(signs), "not_uniformly_strict")
            self.assertEqual(classify(cash, weight, lo, hi), expected)

    def test_independent_reverse_accumulation_of_separate_cash_arms(self):
        def backward(rows, discount, terminal):
            total = terminal
            for row in reversed(rows):
                total = sum(row["components"].values()) + discount * total
            return total

        source = json.loads(SOURCE.read_bytes())
        result = report()
        for j, condition in enumerate(source["conditions"]):
            for gate in (0, 1):
                out = result["conditions"][2 * j + gate]
                self.assertEqual(out["audit_effective"], bool(j))
                self.assertEqual(out["exit_gate"], bool(gate))
                rows = condition["fixed_executive_receipt_timelines"]
                for entry in out["thresholds"]:
                    d, tie = entry["discount"], entry["terminal_claim_loss_at_tie"]
                    control_zero = backward(rows[gate], d, F(0))
                    request_zero = backward(rows[gate + 2], d, F(0))
                    self.assertEqual(request_zero - control_zero, entry["dated_cash_gain"])
                    if tie is not None:
                        self.assertEqual(backward(rows[gate], d, tie), request_zero)

    def test_selective_reversal_at_nine_tenths_and_exact_ties(self):
        result = report()
        point = next(row for row in result["common_loss_open_intervals_for_selective_reversal"]
                     if row["discount"] == F(9, 10))
        self.assertEqual(point["exclusive_lower_loss"], F(846100, 4782969))
        self.assertEqual(point["exclusive_upper_loss"], F(10000000, 4782969))
        self.assertTrue(point["nonempty_selective_reversal_interval"])
        self.assertLess(point["exclusive_lower_loss"], 1)
        self.assertGreater(point["exclusive_upper_loss"], 1)

    def test_input_validation(self):
        for d in (0.9, F(-1, 2), F(2)):
            with self.assertRaises(ValueError):
                comparison([1], d)
        with self.assertRaises(ValueError):
            comparison([True], F(1))
        with self.assertRaises(ValueError):
            classify(0, 1, 2, 1)
        with self.assertRaises(ValueError):
            classify(0, 0.5, 0, 1)
        bad = json.loads(SOURCE.read_bytes())["conditions"][0]
        bad["fixed_executive_receipt_timelines"][0][0]["total"] = 9
        with self.assertRaisesRegex(ValueError, "reconcile"):
            positions(bad)
