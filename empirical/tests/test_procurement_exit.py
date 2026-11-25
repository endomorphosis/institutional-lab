from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.procurement_exit import assay as a


class ProcurementExitTest(unittest.TestCase):
    def test_fallback_and_capacity_are_distinct_from_applicants(self):
        full = a.settle(True, (0, 0))
        self.assertEqual(full["applicants"], ["h1", "h2", "h3"])
        self.assertEqual(full["blocked"], full["applicants"])
        self.assertEqual(full["moves"], [])
        fallback = a.settle(True, (0, 1))
        self.assertEqual(fallback["proposals"][:2], [("h1", "B", False), ("h1", "C", True)])
        self.assertEqual(fallback["moves"], [("h1", "C")])
        self.assertEqual(a.settle(True, (1, 1))["moves"], [("h1", "B"), ("h2", "C")])

    def test_receipt_conservation_every_capacity_and_finding(self):
        for seats in product(range(4), repeat=2):
            for flag, private, public in product((False, True), repeat=3):
                trace = a.outcome(flag, private, public, seats)
                self.assertEqual(trace["source_receipts"] + sum(trace["destination_receipts"].values()), 6)
                self.assertEqual(trace["source_loss"], 6 - trace["source_receipts"])
                self.assertLessEqual(len(trace["moves"]), sum(seats))
                self.assertEqual(len(trace["moves"]) + len(trace["blocked"]), len(trace["applicants"]))
                self.assertEqual(trace["penalty_paid"], 4 if flag and private else 0)

    def test_exact_expected_payoffs_by_counting_20_signal_draws(self):
        for seats in a.CAPACITY.values():
            for private, release in product((False, True), repeat=2):
                result = a.contrast(private, release, seats)
                # For the fixed rankings all households apply on public flags,
                # and the first two can fill either destination in sequence.
                count = min(2, sum(seats))
                for phase, numerator, gain in (("lawful", 1, 0), ("fragmented", 8, F("5/2"))):
                    receipts = [2 * count if release and roll < numerator else 0 for roll in range(20)]
                    penalties = [4 if private and roll < numerator else 0 for roll in range(20)]
                    self.assertEqual(result[phase]["expected_payoff"],
                                     gain - F(sum(receipts) + sum(penalties), 20))

    def test_discipline_requires_both_channels_and_settled_capacity(self):
        panel = a.report()["factorial"]
        for name, expected in (("neither", F("5/2")), ("private_only", F("11/10")),
                               ("public_only", F("11/10")), ("both", F("-3/10"))):
            self.assertEqual(panel["two_vacancies"][name]["split_advantage"], expected)
        self.assertEqual(panel["full"]["both"]["split_advantage"], F("11/10"))
        self.assertEqual(panel["one_vacancy"]["both"]["split_advantage"], F("2/5"))

    def test_matched_signal_and_no_demand_negative_controls(self):
        r = a.report()
        ledger = r["ledger_only_signal_control"]
        no_demand = r["no_resident_disutility_control"]
        self.assertEqual(ledger["lawful"]["expected_moves"], ledger["fragmented"]["expected_moves"])
        self.assertEqual(ledger["split_advantage"], F("5/2"))
        self.assertEqual(no_demand["fragmented"]["expected_moves"], 0)
        self.assertEqual(no_demand["split_advantage"], F("11/10"))

    def test_report_matches_and_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            a.settle(True, (-1, 0))
        with self.assertRaises(ValueError):
            a.evaluate(2, True, True, True, (1, 1))
        path = Path(a.__file__).with_name("report.json")
        self.assertEqual(path.read_text(), json.dumps(a.report(), default=str, indent=1, sort_keys=True) + "\n")
