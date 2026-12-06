from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from institutional_lab.exit_hold_displacement import compare
from validation.exit_hold_displacement.assay import render, report


def row(**overrides):
    args = dict(p=F(1, 2), deadline=0, lag=0, tie="accept", loss_y=3)
    return compare(**(args | overrides))


class ExitHoldDisplacementTest(unittest.TestCase):
    def test_exact_published_report(self):
        pin = Path(__file__).resolve().parents[1] / "validation/exit_hold_displacement/report.json"
        value = report()
        self.assertEqual(value, json.loads(pin.read_text()))
        self.assertEqual(render(value), pin.read_text())
        self.assertEqual(len(value["rows"]), 216)

    def test_own_exit_increases_while_total_falls(self):
        a = row()
        self.assertEqual((a["short"]["x_exit"], a["hold"]["x_exit"]), ("1/2", "1"))
        self.assertEqual((a["short"]["total_exit"], a["hold"]["total_exit"]), ("3/2", "1"))
        self.assertEqual((a["short"]["margin"], a["hold"]["margin"]), ("-1/4", "3/4"))
        self.assertEqual(a["hold"]["success"], dict(x="C", y="stay", release=1,
                                                 reoffer=1, b_vacant=True))

    def test_inclusive_catchup_preserves_total_but_changes_incidence(self):
        a = row(deadline=1)
        self.assertEqual((a["short"]["total_exit"], a["hold"]["total_exit"]), ("3/2", "3/2"))
        self.assertEqual((a["short"]["y_exit"], a["hold"]["y_exit"]), ("1", "1/2"))
        self.assertEqual((a["short"]["margin"], a["hold"]["margin"]), ("-1/4", "-3/4"))
        self.assertEqual(a["hold"]["success"]["y"], "B")

    def test_same_deadline_different_reoffer_lag(self):
        a = row(deadline=1, lag=1)
        self.assertEqual((a["short"]["success"]["reoffer"], a["hold"]["success"]["reoffer"]), (1, 2))
        self.assertTrue(a["hold"]["success"]["b_vacant"])
        self.assertEqual(a["hold"]["owner"], "extract")
        self.assertEqual(row(deadline=2, lag=1)["hold"]["owner"], "restrain")

    def test_signed_and_zero_y_loss_leave_departures_unchanged(self):
        zero, signed = row(loss_y=0), row(loss_y=-3)
        self.assertEqual((zero["short"]["margin"], zero["hold"]["margin"]), ("11/4", "3/4"))
        self.assertEqual((signed["short"]["margin"], signed["hold"]["margin"]), ("23/4", "3/4"))
        for a in (zero, signed):
            for arm in ("short", "hold"):
                self.assertEqual(a[arm]["total_exit"], row()[arm]["total_exit"])

    def test_both_early_and_late_reoffers_miss(self):
        a = row(lag=1)
        self.assertEqual((a["short"]["total_exit"], a["hold"]["total_exit"]), ("1/2", "1"))
        self.assertEqual(a["short"]["y_exit"], "0")
        self.assertEqual(a["hold"]["y_exit"], "0")

    def test_short_and_certain_offer_ties(self):
        self.assertEqual(row(p=F(2, 5))["short"]["choice"], "accept")
        self.assertEqual(row(p=F(2, 5), tie="wait")["short"]["choice"], "wait")
        self.assertEqual(row(p=F(0), tie="wait")["hold"]["choice"], "hold")
        certain, waive = row(p=F(1)), row(p=F(1), tie="wait")
        self.assertEqual((certain["hold"]["choice"], waive["hold"]["choice"]), ("hold", "wait"))
        self.assertEqual((certain["hold"]["y_exit"], waive["hold"]["y_exit"]), ("0", "1"))
        self.assertEqual(row(p=F(15, 32))["short"]["owner"], "tie")
        self.assertEqual(row(p=F(11, 16))["hold"]["owner"], "tie")

    def test_fixed_capacity_and_input_guards(self):
        for a in report()["rows"]:
            for key in ("short", "hold"):
                for outcome in ("success", "failure"):
                    branch = a[key][outcome]
                    self.assertLessEqual((branch["x"] == "B")+(branch["y"] == "B"), 1)
        for kw, error in (({"p": 0.5}, TypeError), ({"lag": True}, TypeError),
                          ({"p": F(5, 4)}, ValueError), ({"deadline": -1}, ValueError),
                          ({"loss_y": F(1, 2)}, TypeError), ({"tie": "bad"}, ValueError)):
            with self.subTest(kw=kw), self.assertRaises(error):
                row(**kw)
