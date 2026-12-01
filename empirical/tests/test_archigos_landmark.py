"""Offline report reproduction and independent landmark completion checks."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import tempfile
import unittest

from empirical.archigos_landmark import assay as a


class ArchigosLandmarkTests(unittest.TestCase):
    def test_frozen_report_bytes(self):
        text = json.dumps(a.report(a.read_source()), sort_keys=True, indent=2, default=str) + "\n"
        self.assertEqual(text.encode(), Path(a.__file__).with_name("report.json").read_bytes())

    def test_source_hash_rejects_changed_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "source.json"
            p.write_bytes(a.SOURCE.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "bytes"):
                a.read_source(p)

    def test_pooled_law_conditions_on_year_one(self):
        r = a.report(a.read_source())
        self.assertEqual(r["windows"]["training"]["landmark_size_bounds"], [431, 431])
        self.assertEqual(r["forecasts"]["landmark_pooled"],
                         dict(zip(a.CLASSES, [F(n, 431) for n in (153, 62, 0, 24, 192)], strict=True)))
        self.assertEqual(r["forecasts"]["all_start_diluted_pooled"][a.ALIVE], F(413, 652))
        self.assertEqual(r["windows"]["held_out"]["landmark_size_bounds"], [679, 679])
        self.assertEqual(r["windows"]["right_edge"]["landmark_size_bounds"], [131, 152])

    def test_decode_distinguishes_ambiguity_from_known_early_exit(self):
        records = list(a.decode({
            "Regular": {"regular_exit→regular_exit": 2, "continuing→other_exit": 4,
                        "foreign_exit→foreign_exit|continuing→continuing": 7},
            "Irregular": {"continuing→regular_exit|continuing→continuing": 12},
        }))
        expected = [("Regular", set(), True, 2), ("Regular", {"other_exit"}, False, 4),
                    ("Regular", {"continuing"}, True, 7),
                    ("Irregular", {"regular_exit", "continuing"}, False, 12)]
        self.assertEqual(records, expected)

    def test_decode_rejects_nonabsorbing_duplicate_and_nonpositive_records(self):
        for key, count in [("regular_exit→continuing", 1),
                           ("continuing→continuing|continuing→continuing", 1),
                           ("continuing→continuing", False), ("continuing→continuing", 0)]:
            with self.subTest(key=key, count=count), self.assertRaises(ValueError):
                list(a.decode({"Regular": {key: count}, "Irregular": {}}))

    def test_optional_membership_bounds_against_all_completions(self):
        late, alive = "regular_exit", "continuing"
        rows = [("Regular", {alive, late}, False, 2),
                ("Regular", {late}, True, 1), ("Irregular", {alive}, True, 1),
                ("Irregular", {late}, True, 2), ("Irregular", set(), True, 1)]
        gaps = dict(Regular={alive: F(-1, 3), late: F(1, 4)}, Irregular={alive: F(4, 5), late: F(0)})
        out = a.evaluate(rows, gaps)
        # One option per record in a small explicit completion oracle. None is
        # an ineligible member, which contributes neither score nor denominator.
        cells = [(F(-1, 3), F(1, 4)), (F(-1, 3), F(1, 4)), (None, F(1, 4)),
                 (None, F(4, 5)), (None, F(0)), (None, F(0)), (None,)]
        pairs = []
        for labels in product(*cells):
            eligible = [score for score in labels if score is not None]
            pairs.append((sum(eligible) / len(eligible), len(eligible) - 2))
        lo, hi = min(pairs)[0], max(pairs)[0]
        self.assertEqual(out["completion_gap"], [lo, hi])
        self.assertEqual(out["documented_at_risk_gap"], [F(-1, 3), F(1, 4)])
        self.assertEqual(out["optional_members_at_extrema"], [0, 1])
        self.assertIn((lo, 0), pairs)
        self.assertIn((hi, 1), pairs)
