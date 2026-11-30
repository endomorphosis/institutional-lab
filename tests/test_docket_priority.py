from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

from validation.docket_priority.assay import Case, median, report, simulate


class DocketPriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials = {(r["age_floor"], r["relief_slots_per_tick"]): r for r in report()["trials"]}

    def test_report_and_complete_factorial(self):
        path = Path(__file__).resolve().parents[1] / "validation/docket_priority/report.json"
        self.assertEqual(subprocess.check_output([sys.executable, "-m", "validation.docket_priority.assay"]),
                         path.read_bytes())
        self.assertEqual(set(self.trials), set(product(range(4), range(3))))

    def test_fast_closures_do_not_imply_earlier_relief_for_old_claims(self):
        fast, age = (self.trials[f, 1] for f in (0, 2))
        self.assertEqual((fast["closed"], fast["closed_median_age"], fast["aged_pending"]), (18, "0", 3))
        self.assertEqual((age["closed"], age["closed_median_age"], age["aged_pending"]), (9, "3", 3))
        self.assertEqual(fast["timely"], ["new-1-0", "new-3-0"])
        self.assertEqual(age["timely"], ["old-A", "old-B", "old-C"])
        self.assertEqual((fast["aged_pending_share"], age["aged_pending_share"]), ("1", "1/4"))

    def test_payment_capacity_does_not_change_adjudication(self):
        no, one, two = (self.trials[1, r] for r in range(3))
        adjudication = ("effort", "open_remaining", "newly_closed", "aged_open")
        modes = [[tuple(t[k] for k in adjudication) for t in row["trace"]] for row in (no, one, two)]
        self.assertTrue(modes[0] == modes[1] == modes[2])
        self.assertEqual(len(no["authorized_undelivered"]), 4)
        self.assertEqual(one["authorized_undelivered"], ["old-B"])
        self.assertEqual(two["authorized_undelivered"], [])
        self.assertIn("old-B", two["delivered_late"])

    def test_queue_conservation_and_partition_all_trials(self):
        for (_, cap), run in self.trials.items():
            for t in run["trace"]:
                self.assertEqual(t["opening"] + len(t["arrivals"]),
                                 len(t["open_remaining"]) + len(t["newly_closed"]))
                self.assertEqual(t["authorized_opening"] + len(t["newly_authorized"]),
                                 len(t["deliveries"]) + len(t["awaiting_delivery"]))
                self.assertLessEqual(len(t["deliveries"]), cap)
                self.assertLessEqual(len(t["effort"]), 3)
            labels = ("timely", "delivered_late", "authorized_undelivered", "qualifying_still_open")
            keys = [k for label in labels for k in run[label]]
            self.assertEqual(len(set(keys)), run["qualifying"])
            self.assertEqual(len(keys), run["qualifying"])

    def test_floor_is_work_conserving_and_uses_post_arrival_age(self):
        cases = (Case("older", -1, 1), Case("new", 0, 2))
        run = simulate(cases, [2, 1], [0, 0], 5, 3)
        self.assertEqual(run["work_used"], 3)
        self.assertEqual(run["trace"][0]["protected_effort"], [])
        self.assertIsNone(run["aged_pending_share"])

    def test_partial_work_and_inclusive_payment_deadline(self):
        r = simulate((Case("a", 0, 2, 1),), [1, 1], [1, 1], 0, 0)
        self.assertEqual(r["trace"][0]["open_remaining"], {"a": 1})
        self.assertEqual(r["trace"][0]["deliveries"], [])
        self.assertEqual(r["trace"][1]["deliveries"], ["a"])
        self.assertEqual(r["timely"], ["a"])

    def test_missing_metrics_and_invalid_inputs(self):
        r = simulate((), [0], [0], 0, 1)
        self.assertIsNone(r["closed_median_age"])
        self.assertIsNone(r["aged_pending_share"])
        self.assertEqual(median([0, 3]), "3/2")
        for cases, hours, relief in (
            ((Case("a", 0, 1), Case("a", 0, 1)), [1], [1]),
            ((Case(23, 0, 1),), [1], [1]),
            ((Case("a", 1, 1),), [1], [1]),
            ((Case("a", 0, 0),), [1], [1]),
            ((Case("a", 0, 1, 1),), [1], [1]),
            ((), [1], [1, 1]),
            ((), [-1], [1]),
        ):
            with self.assertRaises(ValueError):
                simulate(cases, hours, relief, 0, 1)
