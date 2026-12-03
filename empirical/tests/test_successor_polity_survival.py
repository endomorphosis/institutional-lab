from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from empirical.succession import successor_polity_survival as assay


MODULE = [sys.executable, "-m", "empirical.succession.successor_polity_survival"]
SNAPSHOT = Path(assay.__file__).with_name("successor_polity_survival_report.json")
PASS = assay.OUTCOMES[0]


def ends(row):
    return tuple(map(F, row["loss_minus_gain_bounds"]))


class SuccessorPolitySurvivalTests(unittest.TestCase):
    def test_exact_mean_and_unequal_composition(self):
        rows = [(2, (-3, -2)), (1, (7, 8))]
        self.assertEqual(assay.mean_interval(rows), (F(1, 3), F(4, 3)))
        self.assertEqual(assay.mean_interval((1, v) for _, v in rows), (F(2), F(3)))
        for bad in [[], [(0, (0, 1))], [(True, (0, 1))], [(1, (2, 1))], [(1, (0.1, 2))]]:
            with self.assertRaises(ValueError):
                assay.mean_interval(bad)

    def test_strict_mixture_cutoff_boundary_ties_and_reverse(self):
        for a, b, expected, sign in ((-1, 3, F(1, 4), "above_cutoff"),
                                     (1, -3, F(1, 4), "below_cutoff"),
                                     (0, 3, F(0), "above_cutoff"),
                                     (1, 0, F(1), "below_cutoff")):
            result = assay.strict_mixture_cutoff(a, b)
            self.assertEqual(result["equal_polity_weight_at_tie"], expected)
            self.assertEqual(result["strict_restraint_when_lambda"], sign)
            self.assertEqual((1-expected)*a + expected*b, 0)
        for a, b in [(-1, -2), (1, 2), (0, -2), (0, 0)]:
            self.assertIsNone(assay.strict_mixture_cutoff(a, b))

    def test_full_grid_matches_frozen_references_and_not_every_polity_passes(self):
        report = json.loads(SNAPSHOT.read_bytes())["cases"]
        pooled = assay.joint.pinned(*assay.PINNED["pooled_delay_survival"])
        weighted = assay.joint.pinned(*assay.PINNED["polity_delay"])
        for screen, data in report.items():
            self.assertEqual((data["accession_reigns"], data["polity_codes"]), (716, 27))
            for d, m, p in product(map(str, range(9)), assay.delay.MODES, assay.PROBS):
                row = data["by_delay_then_collection_policy_then_survival"][d][m][p]
                original = pooled["cases"][screen]["by_delay"][d][m]["probes"][p]
                self.assertEqual(row["accession_weighted"], original)
                if p == "1":
                    original_polity = weighted["cases"][screen]["by_weighting"]["equal_polity"]["delays"][d][m]
                    self.assertEqual(row["equal_polity_code_weighted"], original_polity)
                self.assertGreater(ends(row["equal_polity_code_weighted"])[0], 0)
                self.assertEqual(row["polity_code_mean_outcome_counts"][PASS], 18)
                self.assertEqual(sum(row["polity_code_mean_outcome_counts"].values()), 27)
                a, b = ends(row["accession_weighted"])[0], ends(row["equal_polity_code_weighted"])[0]
                mixture = row["accession_to_equal_polity_lower_margin_mixture_cutoff"]
                if a <= 0:
                    z = F(mixture["equal_polity_weight_at_tie"])
                    self.assertEqual((1-z)*a+z*b, 0)
                else:
                    self.assertIsNone(mixture)

    def test_raw_zero_successor_cash_reconstruction(self):
        report = json.loads(SNAPSHOT.read_bytes())
        cfg = report["report_clock_parameters"]
        first, tail, gain, q = map(F, (cfg["first_public_gap"], cfg["stationary_public_tail"],
                                      cfg["immediate_gain"], cfg["discount"]))
        cap = cfg["fiscal_cap"]
        def value(h):
            return first+sum((tail*q**i for i in range(1, h)), F(0))-gain

        groups = defaultdict(list)
        for row in assay.clock.load_extract():
            if row.first == row.accession:
                low = min(cap, row.last-row.accession+1)
                high = low if row.terminal_observed else cap
                groups[row.polity].append((value(low), value(high)))
        all_rows = [row for group in groups.values() for row in group]
        accession = tuple(sum(x)/len(x) for x in zip(*all_rows, strict=True))
        means = [tuple(sum(x)/len(x) for x in zip(*group, strict=True)) for group in groups.values()]
        polity = tuple(sum(x)/len(x) for x in zip(*means, strict=True))
        actual = report["zero_successor_cash_control_both_screens"]
        self.assertEqual(ends(actual["accession_weighted"]), accession)
        self.assertEqual(ends(actual["equal_polity_code_weighted"]), polity)
        self.assertLess(accession[1], 0)
        self.assertGreater(polity[0], 0)
        self.assertEqual(actual["polity_code_mean_outcome_counts"][PASS], 18)

    def test_omission_spans_reconstruct_from_retained_per_code_intervals(self):
        report = json.loads(SNAPSHOT.read_bytes())["cases"]
        for name, count in (("same_or_next_year", 9), ("same_year", 8)):
            case = report[name]
            n = case["accession_reigns"]
            m = assay.delay.MODES[0]
            baseline = ends(case["by_delay_then_collection_policy_then_survival"]["0"][m][".995"]
                            ["accession_weighted"])
            checks = case["leave_one_polity_code_out_at_zero_delay_point_995"]
            rows = checks["omitted_polity_code"]
            self.assertEqual(sum(row["omitted_accession_reigns"] for row in rows.values()), n)
            outcomes = []
            for row in rows.values():
                k, local = row["omitted_accession_reigns"], ends(row["own_polity_mean_interval"])
                remaining = tuple((n*x-k*y)/(n-k) for x, y in zip(baseline, local, strict=True))
                self.assertEqual(row["renormalized_accession_mean_outcome"] == PASS, remaining[0] > 0)
                outcomes.append(remaining)
            self.assertEqual(sum(lo > 0 for lo, _ in outcomes), count)
            for label, values in zip(("lower_endpoint_min_max", "upper_endpoint_min_max"),
                                     zip(*outcomes, strict=True), strict=True):
                self.assertEqual(tuple(map(F, checks["across_omissions_endpoint_ranges"][label])),
                                 (min(values), max(values)))

    def test_deterministic_cli_and_no_clobber(self):
        self.assertEqual(subprocess.check_output(MODULE), SNAPSHOT.read_bytes())
        error = subprocess.run(MODULE + ["--output", str(SNAPSHOT)], capture_output=True, check=False)
        self.assertNotEqual(error.returncode, 0)
        self.assertIn(b"refusing to overwrite", error.stderr)
