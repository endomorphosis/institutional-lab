from copy import deepcopy
from decimal import Decimal as D
import json
import math
from pathlib import Path
import tempfile
import unittest

from empirical.nychvs_rental_fit.estimate import (
    WEIGHTS, Unit, analyze, estimate, join, read_source,
)


def unit(bedrooms, rent, weight, b_flag=False, r_flag=False):
    return Unit(bedrooms, rent, b_flag, r_flag, (D(weight),) * 81)


class NychvsRentalFitTest(unittest.TestCase):
    def test_fay_point_center_and_scale(self):
        result = estimate((D(80),) + (D(82),) * 40 + (D(84),) * 40)
        self.assertEqual(result["estimate"], 80)
        self.assertAlmostEqual(result["se"], math.sqrt(40), places=4)
        self.assertLess(result["normal95_low"], 80)

    def test_ratio_recomputes_both_numerator_and_denominator(self):
        low = Unit(2, 1, False, False, (D(2),) + (D(4),) * 80)
        high = Unit(2, 2, False, False, (D(2),) + (D(4),) * 80)
        r = analyze([low, high])["minimum_bedrooms"]["2"]
        self.assertEqual(r["joint_share_of_all_vacant_for_rent_pct"]["estimate"], 50)
        self.assertEqual(r["joint_share_of_all_vacant_for_rent_pct"]["se"], 0)
        self.assertGreater(r["joint_lower_rent_band"]["se"], 0)

    def test_sensitivity_does_not_drop_or_renormalize_allocated_records(self):
        r = analyze([
            unit(2, 1, 10), unit(2, 2, 7, r_flag=True), unit(0, 1, 5, b_flag=True),
            unit(0, 2, 3, b_flag=True, r_flag=True), unit(0, 2, 99, r_flag=True),
            unit(3, 2, 111, b_flag=True),
        ])["minimum_bedrooms"]["2"]
        self.assertEqual(r["joint_lower_rent_band"]["estimate"], 10)
        self.assertEqual(r["allocation_sensitivity_units_fixed_FW"], [10, 25])

    def test_join_roster_and_replicate_validation(self):
        weights = dict.fromkeys(WEIGHTS, "12")
        sizes = {"BEDROOMS": "3", "I_BEDROOMS": "0"}
        all_rows = [{"CONTROL": "033", "OCC": "2", **sizes, **weights},
                    {"CONTROL": "034", "OCC": "3", **sizes, **weights},
                    {"CONTROL": "035", "OCC": "1", **sizes, **weights}]
        vac = [{"CONTROL": "033", "ASKINGRENT": "1", "I_ASKINGRENT": "1", **weights},
               {"CONTROL": "034", "ASKINGRENT": "-2", "I_ASKINGRENT": "0", **weights}]
        self.assertEqual(join(all_rows, vac), [unit(3, 1, 12, r_flag=True)])
        for vr in (vac[:1], vac + vac[:1]):
            with self.assertRaises(ValueError):
                join(all_rows, vr)
        for field, replacement in (("FW80", "13"), ("FW80", "NaN"), ("ASKINGRENT", "-2")):
            vr = deepcopy(vac)
            vr[0][field] = replacement
            with self.assertRaises(ValueError):
                join(all_rows, vr)

    def test_digest_rejects_other_releases(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "allunits_puf_23.csv"
            fake.write_bytes(b"CONTROL,OCC\n123,2\n")
            with self.assertRaisesRegex(ValueError, "digest"):
                read_source(fake, "all_units")

    def test_retained_puf_estimands(self):
        p = Path(__file__).resolve().parents[1] / "nychvs_rental_fit" / "report.json"
        r = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(r["pooled"]["sample_n"], 110)
        self.assertEqual(round(r["pooled"]["estimate"], -1), 33210)
        self.assertEqual(r["rent_allocation_flag_n"], 61)
        two = r["minimum_bedrooms"]["2"]
        self.assertEqual(two["joint_lower_rent_band"]["sample_n"], 19)
        self.assertAlmostEqual(two["joint_lower_rent_band"]["estimate"], 4738.0729, places=4)
        self.assertLess(two["joint_lower_rent_band"]["estimate"], two["size_only"]["estimate"])
        self.assertLess(r["minimum_bedrooms"]["3"]["joint_lower_rent_band"]["normal95_low"], 0)
