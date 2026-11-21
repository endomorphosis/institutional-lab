from fractions import Fraction
import json
from pathlib import Path
import unittest

from validation.succession_life_table.appointment import comparison, completion, evaluate


class SuccessionMortalityAppointmentTests(unittest.TestCase):
    def test_constructed_curves_keep_every_anchor(self):
        anchors = {55: 100, 60: 80, 65: 72, 70: 58}
        for early in (set(), {(55, 60)}, {(60, 65)}, {(55, 60), (60, 65)}):
            curve = completion(anchors, early)
            self.assertEqual({a: curve[a] for a in anchors}, anchors)
            self.assertTrue(all(curve[a] >= curve[a + 1] for a in range(55, 70)))
        with self.assertRaises(ValueError):
            completion(anchors, {(55, 65)})

    def test_shared_band_corners_are_not_assumed(self):
        anchors = {55: 100, 57: 98, 60: 80, 65: 72, 70: 58}
        with self.assertRaisesRegex(ValueError, "share a band"):
            comparison(anchors, 55, 57, 6)

    def test_receipt_with_strict_sign_switches_and_anchor_controls(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_life_table/appointment_report.json"
        data = evaluate()
        self.assertEqual(data, json.loads(path.read_text()))
        for strata in data["results"].values():
            for rows in strata.values():
                for row in rows:
                    lo, hi = (Fraction(row["witnesses"][k]["child_minus_rotation"])
                              for k in ("minimum", "maximum"))
                    if row["years"] in (2, 7):
                        self.assertLess(lo, 0)
                        self.assertGreater(hi, 0)
                    else:
                        self.assertEqual(lo, hi)
                        self.assertGreater(lo, 0)
