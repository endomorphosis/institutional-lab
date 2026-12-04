from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.removal_dividend_coupling import assay

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "validation/removal_dividend_coupling/report.json"


class RemovalDividendCouplingTest(unittest.TestCase):
    def test_joint_bounds_are_sharp_by_exhausting_small_tables(self):
        for n in range(1, 9):
            laws = {}
            for both, low_removed, high_stays in product(range(n + 1), repeat=3):
                if both + low_removed + high_stays <= n:
                    laws.setdefault((both + high_stays, both + low_removed), []).append(both)
            for (high, removed), observed in laws.items():
                p, q = F(high, n), F(removed, n)
                self.assertEqual(assay.overlap_bounds(p, q), (F(min(observed), n), F(max(observed), n)))
                for both in range(n + 1):
                    x = F(both, n)
                    if both not in observed:
                        with self.assertRaises(ValueError):
                            assay.joint_law(p, q, x)
                    else:
                        cells = assay.joint_law(p, q, x)
                        self.assertEqual(sum(cells.values()), 1)
                        self.assertEqual(cells["high_removed"] + cells["high_stays"], p)
                        self.assertEqual(cells["high_removed"] + cells["low_removed"], q)

    def test_bounds_by_independent_enumeration_of_realized_payoffs(self):
        for n in range(1, 6):
            for high, removed, share in product(range(n + 1), range(n + 1), (F(0), F(1, 3), F(1))):
                rows = []
                for high_removed, low_removed in product(range(n + 1), repeat=2):
                    if (high_removed <= high and low_removed <= n - high
                            and high_removed + low_removed == removed):
                        # Sum actual personal payoffs over the finite equally likely fixture people.
                        stays = n - high_removed - low_removed
                        rows.append((stays * 13 + high_removed * (3 + share * 16)
                                     + low_removed * (3 + share * 4)) / n - 12)
                result = assay.sensitivity(F(high, n), F(removed, n), share)
                self.assertEqual([F(x) for x in result["sharp_gap_interval"]], [min(rows), max(rows)])

    def test_fixture_distinguishes_latent_and_realized_means(self):
        family = assay.report()["cases"]
        full = family["retain_all_after_removal"]
        self.assertEqual(full["affine_gap"], {"intercept": "-2", "overlap_slope": "12"})
        self.assertEqual(full["sharp_overlap_interval"], ["0", "1/2"])
        self.assertEqual(full["sharp_gap_interval"], ["-2", "4"])
        self.assertEqual(full["tie_witness"]["overlap"], "1/6")
        self.assertEqual(full["tie_witness"]["expected_diversion_net_of_restraint"], "0")
        self.assertEqual(full["potential_successor_dividend_mean_given_diversion"], "10")
        witnesses = full["witnesses"]
        self.assertEqual([witnesses[name]["realized_successor_dividend_given_removal"]
                          for name in ("lower_overlap", "independent", "upper_overlap")], ["4", "10", "16"])
        self.assertEqual(witnesses["independent"]["expected_diversion_net_of_restraint"], "1")
        self.assertEqual(family["retain_half_after_removal"]["sharp_gap_interval"], ["-3", "0"])
        self.assertEqual(family["retain_half_after_removal"]["tie_witness"]["overlap"], "1/2")
        self.assertEqual(family["retain_none_after_removal"]["sharp_gap_interval"], ["-4", "-4"])
        for name in family:
            inputs = family[name]["inputs"]
            self.assertEqual([inputs[k] for k in (
                "immediate_diversion_gain", "restraint_continuation", "diversion_stay_continuation",
            )], ["3", "12", "10"])

    def test_degenerate_and_signed_cases(self):
        zero_risk = assay.sensitivity("1/2", 0, 1, gain=2)
        self.assertEqual(zero_risk["sharp_gap_interval"], ["0", "0"])
        self.assertTrue(zero_risk["all_feasible_laws_tie"])
        self.assertEqual(zero_risk["reachable_choices"], ["tie"])
        self.assertIsNone(zero_risk["witnesses"]["independent"]["realized_successor_dividend_given_removal"])
        certain_removal = assay.sensitivity("1/2", 1, 1, successor_low=-4, successor_high=16)
        self.assertEqual(certain_removal["sharp_overlap_interval"], ["1/2", "1/2"])
        self.assertEqual(certain_removal["sharp_gap_interval"], ["-3", "-3"])
        half = assay.sensitivity("1/2", "1/2", "1/2")
        self.assertEqual(half["reachable_choices"], ["strict_restraint", "tie"])
        self.assertFalse(half["all_feasible_laws_tie"])

    def test_rejects_invalid_exact_inputs(self):
        for invalid in (True, .5, -1, "3/2", "1/0", "NaN"):
            with self.assertRaises(ValueError):
                assay.sensitivity(invalid, "1/2", 1)
        with self.assertRaises(ValueError):
            assay.sensitivity("1/2", "1/2", "1/2", successor_low=16, successor_high=4)
        with self.assertRaises(ValueError):
            assay.joint_law("3/4", "3/4", "1/4")

    def test_cli_report_replays_without_overwrite(self):
        command = [sys.executable, "-m", "validation.removal_dividend_coupling.assay"]
        response = subprocess.run(command, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(response, REPORT.read_bytes())
        self.assertEqual(json.loads(response), assay.report())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "new"
            subprocess.run(command + ["--output", str(output)], cwd=ROOT, check=True, capture_output=True)
            self.assertEqual(output.read_bytes(), response)
            fail = subprocess.run(command + ["--output", str(output)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(fail.returncode, 0)
            self.assertEqual(output.read_bytes(), response)


if __name__ == "__main__":
    unittest.main()
