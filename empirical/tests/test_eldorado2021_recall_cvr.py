"""Contract checks and exact source replay for the collapsed export."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

from empirical.eldorado2021_recall_cvr import benchmark as b


def fixture(directory, patches):
    path = Path(directory) / "fixture.csv"
    heads = [""] * 16 + [f"{b.CONTESTS[0]} (Vote For=1)"] * 2 + [
        f"{b.CONTESTS[1]} (Vote For=1)"
    ] * 54
    names = [""] * 16 + ["YES", "NO", *b.TOP, *(f"cand-{i}" for i in range(44)),
                          "Write-in", *sorted(b.WRITES)]
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerows([["20210914", "5.10.50.85"] + [""] * 70, heads, names,
                          [*b.META, *([""] * 56)]])
        for i, patch in enumerate(patches):
            row = [str(i + 1), "1", "1", str(i + 1)] + [""] * 12 + ["0"] * 56
            row[10:12] = ["1", "0"]
            for j, value in patch.items():
                row[j] = value
            writer.writerow(row)
    return path


class ElDoradoRecallCVRTest(unittest.TestCase):
    def test_collapsed_invalid_choices_never_acquire_a_reason(self):
        with tempfile.TemporaryDirectory() as directory:
            totals, joint, versions = b.count_export(fixture(directory, [
                {16: "1", 18: "1"}, {17: "1", 11: "1"}, {}, {19: "1"},
            ]))
        self.assertEqual(totals[b.TOP[0]], 1)
        self.assertEqual(totals[b.TOP[1]], 1)
        self.assertEqual(joint["NO", "no_valid_replacement"], 1)
        self.assertEqual(joint["no_valid_recall", "no_valid_replacement"], 1)
        self.assertEqual(joint["no_valid_recall", b.TOP[1]], 1)
        self.assertEqual(set(r for r, _ in joint), set(b.ROWS))
        self.assertEqual(versions, {"0": 3, "1": 1})

    def test_counted_flags_fail_closed(self):
        for bad, message in (
            ({10: "0"}, "record flags"), ({11: "2"}, "record flags"),
            ({16: "1", 17: "1"}, "Multiple counted"),
            ({18: "1", 19: "1"}, "Multiple counted"),
            ({18: "2"}, "Unexpected choice flag"), ({64: "1"}, "generic write-in"),
            ({0: ""}, "Missing or repeated ballot key"),
        ):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(ValueError, message):
                    b.count_export(fixture(d, [bad]))

    def test_duplicate_keys_rejected_even_when_modified(self):
        for duplicate in ({3: "1", 11: "1"}, {0: "1", 11: "1"}):
            with self.subTest(duplicate=duplicate), tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(ValueError, "repeated ballot key"):
                    b.count_export(fixture(d, [{}, duplicate]))

    def test_tampered_source_refused_before_parse(self):
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            (directory / "cvr_export_2021recall.csv").write_bytes(b"not original")
            with self.assertRaisesRegex(ValueError, "source pin mismatch"):
                b.run(directory)

    def test_report_and_certified_units(self):
        r = json.loads((b.ROOT / "report.json").read_text())
        self.assertEqual(r["turnout"], 98558)
        self.assertEqual(r["certified_recall_counts"],
                         {"NO": 39907, "YES": 58393, "overvote": 4,
                          "undervote": 254, "valid": 98300})
        self.assertEqual(r["certified_replacement_status_margins"],
                         {"valid": 70749, "undervote": 27736, "overvote": 73})
        self.assertEqual(r["certified_write_in_subtotal"], 67)
        self.assertEqual(len(r["reconciled_named_candidate_margins"]), 53)
        share = r["no_and_any_valid_replacement"]
        self.assertEqual(share["observed_table"], [12795, 27112, 57954, 697])
        self.assertEqual(share["marginal_bounds"], [12098, 39907])
        self.assertEqual(r["no_and_named_replacement"]["LARRY A ELDER"]["observed"], 135)
        self.assertEqual(r["no_and_named_replacement"]["KEVIN PAFFRATH"]["observed"], 2905)

    def test_opposite_directions_and_bounds(self):
        sf = json.loads((b.SF_ROOT / "report.json").read_text())
        compare = b.comparison(98558, 39907, 70749, 12795, sf)
        v = compare["no_given_valid_replacement"]
        y = compare["valid_replacement_given_no"]
        self.assertTrue(v["sf_margin_floor_exceeds_el_dorado_ceiling"])
        self.assertTrue(v["sf_transfer_outside_el_dorado_bounds"])
        self.assertTrue(y["sf_transfer_outside_el_dorado_bounds"])
        self.assertGreater(v["sf_minus_el_dorado_percentage_points"]["num"], 0)
        self.assertLess(y["sf_minus_el_dorado_percentage_points"]["num"], 0)
        # Negative control: use the same county at both ends.
        n = sf["turnout"]
        equal = b.comparison(n, 292744, 125438, 80755, sf)
        for key in ("no_given_valid_replacement", "valid_replacement_given_no"):
            self.assertFalse(equal[key]["sf_transfer_outside_el_dorado_bounds"])
            self.assertEqual(equal[key]["sf_minus_el_dorado_percentage_points"], {"num": 0, "den": 1})
        self.assertFalse(equal["no_given_valid_replacement"]["sf_margin_floor_exceeds_el_dorado_ceiling"])

    def test_exact_official_source_replay(self):
        source = b.ROOT.parents[2] / "source"
        specs = json.loads((b.ROOT / "sources.json").read_text())
        if not all((source / spec["local_name"]).is_file() for spec in specs.values()):
            self.skipTest("optional El Dorado originals not installed")
        actual = json.dumps(b.run(source), indent=2, sort_keys=True) + "\n"
        self.assertEqual(actual, (b.ROOT / "report.json").read_text())
