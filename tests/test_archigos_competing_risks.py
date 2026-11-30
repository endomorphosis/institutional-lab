from collections import Counter
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_competing_risks import assay


class ArchigosCompetingRisksTests(unittest.TestCase):
    def test_competing_events_and_anniversary_boundaries(self):
        start = date(2000, 2, 29)
        end = date(2001, 2, 28)
        self.assertEqual(assay.admissible(start, end, "Natural Death", 1), ("other_exit",))
        self.assertEqual(assay.admissible(start, end, "Foreign", 1), ("foreign_exit",))
        self.assertEqual(assay.admissible(start, end, "Unknown", 1), assay.EVENTS)
        self.assertEqual(assay.admissible(start, end, "Still in Office", 1), ("continuing",))
        self.assertEqual(assay.admissible(start, end, "Still in Office", 5), assay.CLASSES)
        self.assertEqual(assay.admissible(start, date(2001, 3, 1), "Regular", 1), ("continuing",))

    def test_pairing_and_terminal_restriction(self):
        p = {k: F(k == "continuing") for k in assay.CLASSES}
        q = {k: F(k == "irregular_exit") for k in assay.CLASSES}
        for support, interval in ((assay.EVENTS, [0, 2]), (assay.CLASSES, [-2, 2])):
            score = assay.paired_score({"Regular": Counter({support: 1})}, p, {"Regular": q})
            self.assertEqual(score["brier_gap_pooled_minus_entry"], interval)
            self.assertIsNone(score["class_contributions"])
        with self.assertRaises(ValueError):
            assay.probabilities(Counter({assay.EVENTS: 1}))

    def test_realized_classes_transparently_decompose_score(self):
        archive = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual([b["windows"]["right_edge"]["comparison"]["unresolved"] for b in archive["cuts"]],
                         [21, 97])
        for b in archive["cuts"]:
            held = b["windows"]["held_out"]["comparison"]
            self.assertEqual((held["spells"], held["unresolved"]), (944, 0))
            lo, hi = map(F, held["brier_gap_pooled_minus_entry"])
            self.assertGreater(lo, 0)
            self.assertEqual(lo, hi)
            self.assertEqual(lo, sum(map(F, held["class_contributions"].values())))
            recent = b["windows"]["right_edge"]["comparison"]
            x, y = map(F, recent["brier_gap_pooled_minus_entry"])
            self.assertTrue(x < 0 < y)

    def test_strict_coordinate_is_previous_binary_brier_comparison(self):
        root = Path(assay.__file__).resolve().parent.parent
        new = json.loads((root/"archigos_competing_risks"/"report.json").read_text())
        old = json.loads((root/"archigos_spell_clocks"/"report.json").read_text())
        strict = {s["years"]: s for s in old["fixed_forecast_scores"] if s["endpoint"] == "strict"}
        for cut in new["cuts"]:
            known = cut["windows"]["held_out"]["comparison"]["class_contributions"]
            self.assertEqual(known["irregular_exit"],
                             strict[cut["years"]]["held_out"]["brier_gap_pooled_minus_entry"][0])
