import json
from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys

from institutional_lab.attendance_funding_exit import build_report, compare_clock, entitlements


def case(**changes):
    args = dict(rule="rolling", deadline=1, path="permanent", horizon=4,
                discount=1, exposure=1, gain=F(3, 2))
    return compare_clock(**(args | changes))


class AttendanceFundingExitTests(unittest.TestCase):
    def test_exact_funded_lookback_uses_actual_not_entitlement(self):
        self.assertEqual(entitlements([100]*3, [99]*4, rule="rolling"),
                         (100, F(299, 3), F(298, 3), 99))
        self.assertEqual(entitlements([100]*3, [99]*4, rule="current"), (99,)*4)
        self.assertEqual(entitlements([1, 4, 10], [11, 0], rule="rolling"), (11, 11))
        self.assertEqual(entitlements([1, 1, 7], [2], rule="rolling"), (7,))
        self.assertEqual(entitlements([15, 15, 0], [1], rule="rolling"), (10,))

    def test_clock_reverses_discounted_owner_margin_holding_exit(self):
        short, current, buffered, patient = (case(deadline=0), case(rule="current", discount=F(1, 2)),
                                             case(discount=F(1, 2)), case())
        self.assertEqual((current["owner_margin"], buffered["owner_margin"]), ("-3/8", "25/24"))
        self.assertEqual((current["exit_if_extract"], buffered["exit_if_extract"]), ("1", "1"))
        self.assertEqual((short["owner_margin"], patient["owner_margin"]), ("1/2", "-1/2"))
        self.assertEqual((short["exit_if_extract"], patient["exit_if_extract"]), ("1/2", "1"))

    def test_pulse_horizon_tie_and_zero_stake(self):
        self.assertEqual(case(path="pulse")["public_loss_per_year"], ["0"]*4)
        self.assertEqual(case(path="pulse", rule="current")["public_loss_per_year"],
                         ["1", "0", "0", "0"])
        self.assertEqual(case(horizon=1)["owner_margin"], "3/2")
        self.assertEqual(case(gain=2)["owner"], "tie")
        self.assertEqual(case(exposure=0)["owner_margin"], "3/2")
        self.assertEqual(case(discount=0)["owner_margin"], "3/2")

    def test_matched_population_and_ledger_invariants(self):
        rows = build_report()["rows"]
        keys = ("rule", "deadline", "path", "horizon", "discount", "exposure", "gain")
        self.assertEqual(len({tuple(row[k] for k in keys) for row in rows}), 128)
        for row in rows:
            self.assertEqual(row["resident"], "wait")
            self.assertEqual(row["branches"]["success"], "C")
            self.assertEqual(row["branches"]["failure"], "B" if row["deadline"] else "stay")
            self.assertEqual(row["exit_if_extract"], "1" if row["deadline"] else "1/2")
            self.assertEqual(row["exit_if_restrain"], "0")
            for s, d, loss in zip(row["funded_stay"], row["funded_depart"], row["public_loss_per_year"]):
                self.assertEqual(F(s)-F(d), F(loss))
            private = F(row["exit_if_extract"])*F(row["discounted_public_loss_if_depart"])*F(row["exposure"])
            self.assertEqual(private, F(row["private_expected_loss"]))
            self.assertEqual(F(row["gain"])-private, F(row["owner_margin"]))

    def test_invalid_inputs_fail_closed(self):
        for prior, current, rule in [([], [1], "current"), ([0]*3, [], "rolling"),
                                      ([0]*3, [1]*5, "rolling"), ([0]*3, [-1], "rolling"),
                                      ([0]*3, [1], "other")]:
            with self.assertRaises(ValueError):
                entitlements(prior, current, rule=rule)
        with self.assertRaises(TypeError):
            entitlements([0]*3, [1.0], rule="rolling")
        for bad in [dict(horizon=0), dict(deadline=2), dict(path="other"),
                    dict(discount=-1), dict(exposure=2), dict(gain=-1)]:
            with self.assertRaises(ValueError):
                case(**bad)
        with self.assertRaises(TypeError):
            case(exposure=True)

    def test_exact_report_cli(self):
        after = Path(__file__).resolve().parents[1]
        pinned = after/"validation/attendance_funding_exit/report.json"
        with tempfile.TemporaryDirectory() as work:
            fresh = Path(work)/"fresh.json"
            subprocess.run([sys.executable, "-B", "-m", "institutional_lab.attendance_funding_exit",
                            "--output", str(fresh)], cwd=after, check=True)
            self.assertEqual(fresh.read_bytes(), pinned.read_bytes())
            self.assertEqual(json.loads(fresh.read_bytes()), build_report())
