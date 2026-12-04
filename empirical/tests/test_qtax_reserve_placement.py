import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.qtax_quarter_end import placement, reserve

ROOT = Path(__file__).resolve().parents[2]
REPORT = reserve.EXTRACT.with_name("placement_report.json")
QUARTERS = ("q1", "q2", "q3", "q4")


class QtaxReservePlacementTest(unittest.TestCase):
    def test_same_total_is_enough_only_under_other_placement(self):
        result = placement.placement(
            {"A": [0, 0, 2, 2], "B": [1, 1, 1, 1]}, {"A": 4, "B": 4}, QUARTERS,
        )
        self.assertEqual(result["unrestricted_placement_minimum"], "2")
        self.assertEqual(result["proportional_placement_minimum"], "4")
        self.assertEqual(result["proportional_placement_penalty"], "2")
        self.assertEqual(result["proportional_binders"], [{
            "state": "A", "annual_due": 4, "local_minimum_opening_reserve": "2",
            "binding_checkpoints": [{"prefix_index": 2, "quarter_end": "q2"}],
        }])
        self.assertEqual(result["same_budget_proportional_witness"]["failures"], [{
            "state": "A", "opening_allocation": "1", "local_minimum_opening_reserve": "2",
            "worst_balance": "-1", "negative_checkpoints": [{"prefix_index": 2, "quarter_end": "q2"}],
        }])

    def test_common_need_ratio_equivalence_and_tied_checkpoints(self):
        result = placement.placement(
            {"A": [0, 1, 3, 0], "B": [0, 2, 6, 0], "C": [0, 0, 0, 0]},
            {"A": 4, "B": 8, "C": 0}, QUARTERS,
        )
        self.assertEqual(result["unrestricted_placement_minimum"], "3")
        self.assertEqual(result["proportional_placement_minimum"], "3")
        self.assertEqual(result["proportional_reserve_share_of_annual_due"], "1/4")
        self.assertEqual(result["same_budget_proportional_witness"]["failing_state_count"], 0)
        self.assertEqual([b["state"] for b in result["proportional_binders"]], ["A", "B"])
        for row in result["proportional_binders"]:
            self.assertEqual([p["prefix_index"] for p in row["binding_checkpoints"]], [1, 2])

    def test_fractional_minimum_and_zero_dues(self):
        result = placement.placement(
            {"A": [0, 1, 1, 0], "B": [1, 1, 1, 1]}, {"A": 1, "B": 2}, QUARTERS,
        )
        self.assertEqual(result["unrestricted_placement_minimum"], "1/4")
        self.assertEqual(result["proportional_placement_minimum"], "3/4")
        self.assertEqual(result["same_budget_proportional_witness"]["failures"][0]["worst_balance"], "-1/6")
        zero = placement.placement({"Z": [1, 0, 1, 0]}, {"Z": 0}, QUARTERS)
        self.assertEqual(zero["proportional_placement_minimum"], "0")
        self.assertIsNone(zero["proportional_reserve_share_of_annual_due"])
        self.assertEqual(zero["proportional_binders"], [])
        with self.assertRaises(ValueError):
            placement.placement({"A": [1, 0, 1, 0]}, {"Z": 0}, QUARTERS)

    def test_direct_csv_ledger_reconstructs_all_windows(self):
        rows = csv.DictReader(reserve.EXTRACT.read_text().splitlines())
        receipts = {(p["quarter"], p["geography"]): int(p["total_tax_thousands_usd"]) for p in rows}
        actual = json.loads(REPORT.read_bytes())
        windows = [(w, w["periods"]) for w in actual["windows"].values()]
        windows += [(actual["prior_year_comparator"], [f"2024-Q{q}" for q in range(1, 5)])]
        self.assertEqual(len(windows), 6)
        for window, due_quarters in windows:
            periods = window["periods"]
            local_due = {s: sum(receipts[p, s] for p in due_quarters) for s in reserve.STATES}
            total_due = sum(local_due.values())
            need, paths = {}, {}
            for s, due in local_due.items():
                paths[s] = [Fraction(k * due, 4) - sum(receipts[p, s] for p in periods[:k])
                            for k in range(5)]
                need[s] = max(paths[s])
            total_u = sum(need.values())
            # Cross check the minimum by feasible upper witness and a decreasing lower witness.
            self.assertEqual(total_u, Fraction(window["unrestricted_placement_minimum"]))
            total_p = Fraction(window["proportional_placement_minimum"])
            self.assertGreater(total_p, total_u)
            for actual_budget, works in ((total_p, True), (total_p - Fraction(1, 1000), False)):
                succeeds = all(actual_budget * Fraction(d, total_due) >= need[s] for s, d in local_due.items())
                self.assertEqual(succeeds, works)
            self.assertEqual(Fraction(window["proportional_placement_penalty"]), total_p - total_u)
            self.assertEqual({row["state"] for row in window["proportional_binders"]},
                             {s for s, d in local_due.items() if total_p * Fraction(d, total_due) == need[s]})
            failing = {s for s, d in local_due.items() if total_u * Fraction(d, total_due) < need[s]}
            actual_failures = window["same_budget_proportional_witness"]["failures"]
            self.assertEqual({row["state"] for row in actual_failures}, failing)
            for row in actual_failures:
                s = row["state"]
                charge = total_u * Fraction(local_due[s], total_due)
                self.assertEqual(Fraction(row["opening_allocation"]), charge)
                self.assertEqual(Fraction(row["worst_balance"]), charge - max(paths[s]))
                self.assertEqual([p["prefix_index"] for p in row["negative_checkpoints"]],
                                 [i for i, deficit in enumerate(paths[s]) if deficit > charge])

    def test_source_drift_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            changed = Path(temp) / "modified"
            changed.write_bytes(reserve.EXTRACT.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "pinned SHA256"):
                placement.replay(extract=changed)
            changed.write_bytes(placement.BASELINE.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "pinned SHA256"):
                placement.replay(baseline=changed)

    def test_cli_replay_and_no_overwrite(self):
        command = [sys.executable, "-m", "empirical.qtax_quarter_end.placement"]
        submitted = subprocess.run(command, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(submitted, REPORT.read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "report"
            subprocess.run(command + ["--output", str(output)], cwd=ROOT, check=True, capture_output=True)
            self.assertEqual(output.read_bytes(), REPORT.read_bytes())
            rejected = subprocess.run(command + ["--output", str(output)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(output.read_bytes(), REPORT.read_bytes())


if __name__ == "__main__":
    unittest.main()
