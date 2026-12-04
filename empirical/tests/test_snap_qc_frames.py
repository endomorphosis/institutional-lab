from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from empirical.snap_qc_frames.benchmark import (
    NATIONAL, SOURCES, build, compare, parse_table, sign, summarize,
)


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "empirical/snap_qc_frames/report.json"
LOCAL_PDFS = ROOT.parent / "source"


def per_fixture():
    names = ["PLACE " + a + b for a, b in product("ABC", "ABCDEFGHIJKLMNOPQRSTUVWXYZ")][:53]
    lines = [
        "PAYMENT ERROR RATES FISCAL YEAR 2024",
        "State/Territory   Over Payments   Under Payments   Payment Error Rates 2",
        *(f"{name}  1.00  1.00  2.01" for name in names),
        "UNITED STATES  1.00  1.00  2.00",
        "",
        "For FY 2024, the tolerance threshold is $56.",
    ]
    return "\n".join(lines)


class SnapQCFramesTest(unittest.TestCase):
    def test_rounding_strict_sign_boundaries(self):
        result = compare((100, 101, 201, 200), (102, 100, 201, 198))
        self.assertEqual(result["display_rounding_change_interval_bp"], {
            "overpayment": [1, 3], "underpayment": [-2, 0],
            "per": [-1, 1], "caper": [-3, -1],
        })
        self.assertEqual(result["strict_sign_under_display_rounding"], {
            "overpayment": "up", "underpayment": "unresolved",
            "per": "unresolved", "caper": "down",
        })
        for delta in range(-8, 9):
            extrema = [2 * delta + b - a for a, b in product((-1, 1), repeat=2)]
            expected = "up" if min(extrema) > 0 else "down" if max(extrema) < 0 else "unresolved"
            self.assertEqual(sign(delta, 1), expected)

    def test_parser_preserves_printed_values_and_rejects_drift(self):
        fixture = per_fixture()
        rows = parse_table(fixture, "per", 2024)
        self.assertEqual(len(rows), 54)
        self.assertEqual(rows["PLACE AA"], (100, 100, 201))
        self.assertEqual(rows[NATIONAL], (100, 100, 200))
        mutations = [
            ("PLACE AB", "PLACE AA"),
            ("2.01", "2.02"),
            ("2.01", "-"),
            ("1.00", "100.01"),
            ("$56", "$57"),
            ("FISCAL YEAR 2024", "FISCAL YEAR 2025"),
            ("UNITED STATES  1.00  1.00  2.00", "UNITED STATES  1.00  1.00  2.00\nEXTRA  1.00  1.00  2.00"),
            ("UNITED STATES", "NATIONAL"),
        ]
        for old, new in mutations:
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                text = fixture.replace(old, new, 1)
                parse_table(text, "per", 2024)

    def test_join_rejects_unmatched_label(self):
        rows = parse_table(per_fixture(), "per", 2024)
        caper = {key: (17,) for key in rows}
        drift = dict(caper)
        drift["MISSPELLED NAME"] = drift.pop("PLACE AA")
        with self.assertRaisesRegex(ValueError, "jurisdiction labels"):
            summarize({"per24": rows, "per25": rows, "caper24": caper, "caper25": drift}, {})

    def test_retained_quadrants_national_and_components(self):
        result = json.loads(REPORT.read_text())
        self.assertEqual(result["sources"], json.loads(SOURCES.read_text()))
        self.assertEqual(result["jurisdiction_count"], 53)
        self.assertNotIn(NATIONAL, result["jurisdictions"])
        accepted = result["per_caper_strict_rounding_direction"]
        self.assertEqual(result["per_caper_displayed_direction"], accepted)
        self.assertEqual({k: v["count"] for k, v in accepted.items()}, {
            "per_down__caper_down": 21, "per_down__caper_up": 4,
            "per_up__caper_down": 21, "per_up__caper_up": 7,
        })
        self.assertEqual(accepted["per_down__caper_up"]["jurisdictions"],
                         ["MARYLAND", "OHIO", "PENNSYLVANIA", "WYOMING"])
        self.assertEqual(
            result["per_underpayment_strict_rounding_direction"]["per_down__underpayment_up"]["jurisdictions"],
            ["ALASKA", "KANSAS", "MISSISSIPPI", "OHIO", "TENNESSEE", "UTAH"],
        )
        national = result["national_anchor"]
        self.assertEqual(national["fy25_minus_fy24_bp"],
                         {"overpayment": 2, "underpayment": -34, "per": -31, "caper": -547})
        self.assertEqual(national["printed_per_minus_displayed_component_sum_bp"],
                         {"fy2024": 0, "fy2025": 1})
        self.assertEqual(result["component_sum_residual_jurisdiction_counts"], {
            "fy2024": {"-1": 5, "0": 43, "1": 5},
            "fy2025": {"-1": 1, "0": 46, "1": 6},
        })

    def test_digest_drift_rejected_before_extraction(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            receipt = json.loads(SOURCES.read_text())["documents"]["caper24"]
            (path / "caper24.pdf").write_bytes(b"x" * receipt["bytes"])
            with self.assertRaisesRegex(ValueError, "pinned PDF differs: caper24"):
                build(path)

    @unittest.skipUnless(
        shutil.which("pdftotext")
        and all((LOCAL_PDFS / f"{key}.pdf").is_file() for key in ("per24", "per25", "caper24", "caper25")),
        "official raw PDF bundle or pdftotext unavailable",
    )
    def test_pinned_pdf_cli_replay_and_no_overwrite(self):
        cmd = [sys.executable, "-m", "empirical.snap_qc_frames.benchmark", str(LOCAL_PDFS)]
        actual = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(actual, REPORT.read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "existing"
            target.write_bytes(b"keep")
            denied = subprocess.run(cmd + ["--output", str(target)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(denied.returncode, 0)
            self.assertEqual(target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
