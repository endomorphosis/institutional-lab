from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from institutional_lab.expiring_exit_offer import compare_offer
from validation.expiring_exit_offer.assay import report


def row(**overrides):
    args = dict(p=F(1, 2), b=4, c=10, deadline=0, early_tie="accept",
                loss_b=4, loss_c=8, gain=5)
    return compare_offer(**(args | overrides))


class ExpiringExitOfferTest(unittest.TestCase):
    def test_exact_published_report(self):
        pin = Path(__file__).resolve().parents[1] / "validation/expiring_exit_offer/report.json"
        self.assertEqual(report(), json.loads(pin.read_text()))
        self.assertEqual(len(report()["rows"]), 144)
        self.assertEqual(len(report()["controls"]), 6)

    def test_positive_margin_reversal_with_more_exit(self):
        short, live = row(), row(deadline=1)
        self.assertEqual((short["owner_margin"], live["owner_margin"]), ("1", "-1"))
        self.assertEqual((short["exit_probability"], live["exit_probability"]), ("1/2", "1"))
        self.assertEqual(short["branches"], {"success": "C", "failure": "stay"})
        self.assertEqual(live["branches"], {"success": "C", "failure": "B"})

    def test_signed_negative_margin_reversal_with_same_resident_menu(self):
        short, live = row(loss_b=-4, gain=3), row(loss_b=-4, gain=3, deadline=1)
        self.assertEqual((short["owner_margin"], live["owner_margin"]), ("-1", "1"))
        self.assertEqual((short["owner"], live["owner"]), ("restrain", "extract"))
        self.assertEqual(live["branches"], row(deadline=1)["branches"])

    def test_neutral_loss_and_exact_owner_tie(self):
        self.assertEqual(row(loss_b=0)["owner_margin"], row(loss_b=0, deadline=1)["owner_margin"])
        self.assertEqual(row(p=F(1, 4), loss_b=5)["owner"], "tie")

    def test_early_tie_changes_realized_support(self):
        accept = row(p=F(2, 5))
        wait = row(p=F(2, 5), early_tie="wait")
        self.assertEqual(accept["wait_value"], accept["accept_value"])
        self.assertEqual((accept["resident"], wait["resident"]), ("accept", "wait"))
        self.assertEqual((accept["exit_probability"], wait["exit_probability"]), ("1", "2/5"))
        self.assertEqual(row(p=F(2, 5), deadline=1)["resident"], "wait")

    def test_terminal_ties_and_staying(self):
        for c in (3, 4):
            result = row(c=c, deadline=1, early_tie="wait")
            self.assertEqual(result["resident"], "wait")
            self.assertEqual(result["branches"], {"success": "B", "failure": "B"})
            self.assertEqual(result["expected_loss"], "4")
        self.assertEqual(row(b=0, c=0, deadline=1)["resident"], "stay")
        self.assertEqual(row(b=0, c=10, p=F(0), deadline=1)["exit_probability"], "0")

    def test_certain_late_success_and_impossible_late_success(self):
        for p in (0, 1):
            self.assertEqual(row(p=p)["exit_probability"], "1")
            self.assertEqual(row(p=p)["expected_loss"], row(p=p, deadline=1)["expected_loss"])

    def test_bad_inputs(self):
        for kwargs, error in (({"p": 0.5}, TypeError), ({"b": True}, TypeError),
                              ({"b": -1}, ValueError), ({"p": F(11, 10)}, ValueError),
                              ({"deadline": 2}, ValueError), ({"early_tie": "bad"}, ValueError),
                              ({"loss_c": F(1, 2)}, TypeError), ({"gain": -1}, ValueError)):
            with self.subTest(kwargs=kwargs), self.assertRaises(error):
                row(**kwargs)
