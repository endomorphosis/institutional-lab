import itertools
import os
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.cps_fss_daily import assay


def vertex_oracle(shares, tolerance, low_rewards, high_rewards):
    """Enumerate vertices by fixing two bin masses to box endpoints."""
    bounds = [(max(F(0), (F(p) - tolerance) / 100),
               min(F(1), (F(p) + tolerance) / 100)) for p in shares]
    vertices = []
    for free in range(3):
        fixed = [i for i in range(3) if i != free]
        for corner in itertools.product(*(bounds[i] for i in fixed)):
            masses = [None] * 3
            for i, mass in zip(fixed, corner):
                masses[i] = mass
            masses[free] = 1 - sum(corner)
            if bounds[free][0] <= masses[free] <= bounds[free][1]:
                vertices.append(masses)
    if not vertices:
        return None
    return (min(sum(mass * day for mass, day in zip(v, low_rewards)) for v in vertices),
            max(sum(mass * day for mass, day in zip(v, high_rewards)) for v in vertices))


class CpsFssDailyTest(unittest.TestCase):
    def test_all_eight_whole_bin_and_midpoint_ranges_against_vertices(self):
        for item in assay.evaluate()["items"].values():
            for year, row in item["by_year"].items():
                shares = row["displayed"]["bin_percent"]
                self.assertEqual(row["conditional_days_envelope"],
                                 vertex_oracle(shares, F(1, 2), (1, 8, 15), (7, 14, 30)))
                for key, radius in (
                    ("joint_display_compatibility_half_point", F(1, 2)),
                    ("joint_display_compatibility_literal_bin_precision",
                     F(1, 20) if year == "2023" else F(1, 2)),
                ):
                    midpoints = (4, 11, F(45, 2))
                    self.assertEqual(row[key]["midpoint_mean_days"],
                                     vertex_oracle(shares, radius, midpoints, midpoints))

    def test_exact_box_boundary_infeasibility_and_clipping(self):
        self.assertEqual(assay.positive_days_range([100, 0, 0], 0, [1, 8, 15], [7, 14, 30]),
                         (F(1), F(7)))
        self.assertEqual(assay.positive_days_range([100, 0, 0], 1, [1, 8, 15], [7, 14, 30]),
                         vertex_oracle([100, 0, 0], F(1), [1, 8, 15], [7, 14, 30]))
        self.assertIsNone(assay.positive_days_range([33, 33, 33], F(1, 20), [1, 8, 15], [7, 14, 30]))
        with self.assertRaises(ValueError):
            assay.positive_days_range([100, 0, 0], -1, [1, 8, 15], [7, 14, 30])

    def test_displayed_products_and_rounding_compatibility_are_distinct(self):
        items = assay.evaluate()["items"]
        impossible_literals = {
            item for item, years in items.items()
            if not years["by_year"]["2023"]["joint_display_compatibility_literal_bin_precision"]
            ["share_simplex_feasible"]
        }
        self.assertEqual(impossible_literals, {"adults_cut_or_skipped_meals", "respondent_ate_less"})
        for item in items.values():
            for row in item["by_year"].values():
                self.assertTrue(row["monthly_mean_daily_display_compatibility"]["compatible"])
                self.assertFalse(row["joint_display_compatibility_half_point"]["all_displays_jointly_compatible"])
                self.assertFalse(row["joint_display_compatibility_half_point"]["midpoint_matches_displayed_mean"])
        row = items["adults_did_not_eat_whole_day"]["by_year"]["2024"]
        self.assertEqual(row["display_arithmetic"]["monthly_percent_times_displayed_mean_days_over_30"],
                         F("1.16") * F("6.9") / 30)
        self.assertEqual(row["display_arithmetic"]["unnormalized_displayed_bin_midpoint_days"],
                         F("8.055"))

    def test_joint_compatibility_accepts_and_can_fail_only_at_daily_step(self):
        row = {"monthly_percent": "6.00", "bin_percent": ["100", "0", "0"],
               "mean_days": "4.0", "daily_percent": "0.80"}
        out = assay.summarize_row(row, "2024")
        self.assertTrue(out["joint_display_compatibility_half_point"]["all_displays_jointly_compatible"])
        out = assay.summarize_row(dict(row, daily_percent="0.50"), "2024")
        check = out["joint_display_compatibility_half_point"]
        self.assertTrue(check["midpoint_matches_displayed_mean"])
        self.assertFalse(check["all_displays_jointly_compatible"])

    def test_whole_day_rising_monthly_but_both_daily_directions_possible(self):
        items = assay.evaluate()["items"]
        whole = items["adults_did_not_eat_whole_day"]["2024_minus_2023"]
        self.assertEqual(whole["monthly_percentage_points"], (F("0.06"), F("0.08")))
        self.assertEqual(whole["conditional_days"], (F("-7.555"), F("7.785")))
        self.assertEqual(whole["daily_equivalent_percentage_points"],
                         (F("1.155") * F("4.22") / 30 - F("1.095") * F("11.775") / 30,
                          F("1.165") * F("11.935") / 30 - F("1.085") * F("4.15") / 30))
        for item in items.values():
            change = item["2024_minus_2023"]["daily_equivalent_percentage_points"]
            self.assertLess(change[0], 0)
            self.assertGreater(change[1], 0)

    def test_cli_replay_and_source_fail_closed(self):
        module = [sys.executable, "-m", "empirical.cps_fss_daily.assay"]
        folder = Path(assay.__file__).parent
        self.assertEqual(subprocess.check_output(module), (folder / "report.json").read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            (source / "ap124.pdf").write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, r"source byte count or SHA-256 mismatch: ap124.pdf"):
                assay.evaluate(source)
            with patch.object(assay, "TRANSCRIPTION", source / "ap124.pdf"):
                with self.assertRaisesRegex(ValueError, "transcription SHA-256 mismatch"):
                    assay.evaluate()
            pdf = source / "ap124.pdf"
            hardlink = source / "hardlink"
            os.link(pdf, hardlink)
            symlink = source / "symlink"
            symlink.symlink_to(pdf)
            for args in (
                ["--output", str(folder / "transcription.json")],
                ["--verify-source-dir", str(source), "--output", str(pdf)],
                ["--verify-source-dir", str(source), "--output", str(hardlink)],
                ["--verify-source-dir", str(source), "--output", str(symlink)],
                ["--verify-source-dir", str(source), "--output", str(source / "ap126.pdf")],
            ):
                process = subprocess.run(module + args, capture_output=True, check=False)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn(b"output aliases pinned input", process.stderr)
            self.assertEqual(pdf.read_bytes(), b"not the source")
            self.assertFalse((source / "ap126.pdf").exists())
