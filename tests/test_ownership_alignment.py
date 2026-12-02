from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.ownership_alignment import envelope, report


class OwnershipAlignmentTest(unittest.TestCase):
    def test_exact_fixture_and_disclosure_signs(self):
        result = report()
        unknown = result["unlinked"]
        self.assertEqual(unknown["attained_margins"], ["-7/2", "-3/2", "5/2", "9/2"])
        self.assertEqual(unknown["alignments_by_sign"], {"restraint": 3, "tie": 0, "extraction": 3})
        keyed = result["known_half_stake_at"]
        self.assertEqual([(keyed[k]["min"], keyed[k]["max"]) for k in "ABC"],
                         [("-7/2", "-3/2"), ("-3/2", "5/2"), ("5/2", "9/2")])
        self.assertEqual(result["mean_if_alignments_equiprobable"], "1/2")

    def test_duplicate_positions_are_not_extra_hypotheses_and_ties_remain(self):
        o = envelope([1, 1, 1], [0, 0, "1/2"], "-1/2")
        self.assertEqual(len(o), 3)
        self.assertTrue(all(margin == 0 for _, margin in o))
        self.assertEqual(len(envelope([1, 1, 1], [0, 0, "1/2"], "-1/2", {0: 0})), 2)

    def test_signed_rearrangement_endpoints(self):
        values = [-11, -3, 2]
        weights = [Fraction(0), Fraction(1, 3), Fraction(3, 5)]
        for receipts in (values, values[::-1], [0, 0, 0], [2, 7, 12]):
            with self.subTest(receipts=receipts):
                o = envelope(receipts, weights, 4)
                margins = [m for _, m in o]
                self.assertEqual(min(margins), 4 + sum(x*y for x, y in zip(sorted(receipts), weights[::-1])))
                self.assertEqual(max(margins), 4 + sum(x*y for x, y in zip(sorted(receipts), weights)))

    def test_invalid_disclosures(self):
        for stakes, fixed in [([0, 1, 1], {0: 0, 1: 0}), ([0, 1, 1], {3: 0}),
                              ([0, 1, 2], {}), ([0, 1], {}), ([0, 0.5, 1], {})]:
            with self.subTest(stakes=stakes, fixed=fixed), self.assertRaises(ValueError):
                envelope([0, 0, 0], stakes, 1, fixed)

    def test_retained_report_replays_byte_for_byte(self):
        root = Path(__file__).resolve().parents[1]
        retained = (root / "validation/ownership_alignment/report.json").read_text()
        self.assertEqual(retained, json.dumps(report(), sort_keys=True, indent=2) + "\n")
