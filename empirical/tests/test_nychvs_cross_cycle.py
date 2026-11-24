from decimal import Decimal as D
import json
from pathlib import Path
import unittest

from empirical.nychvs_rental_fit.cross_cycle import compare, join_2021
from empirical.nychvs_rental_fit.estimate import WEIGHTS, Unit


def unit(beds, rent, weight, bf=False, rf=False):
    return Unit(beds, rent, bf, rf, (D(weight),) * 81)


class NychvsCrossCycleTest(unittest.TestCase):
    def test_2021_crossing_band_and_flags(self):
        earlier = [unit(2, 2, 10), unit(2, 3, 20), unit(3, 4, 50),
                   unit(0, 2, 7, bf=True), unit(2, 5, 13, rf=True)]
        later = [unit(2, 1, 5), unit(2, 2, 14, rf=True), unit(1, 2, 11)]
        r = compare(earlier, later)["minimum_bedrooms"]["2"]
        self.assertEqual(r["2021_guaranteed_by_released_band"]["estimate"], 10)
        self.assertEqual(r["2021_possible_by_released_band"]["estimate"], 30)
        self.assertEqual(r["2021_fixed_weight_band_plus_allocation_range"], [10, 50])
        self.assertEqual(r["2023_fixed_weight_upper_with_allocation"], 19)
        self.assertEqual(r["minimum_2021_minus_2023_units_band_only"], 5)
        self.assertEqual(r["minimum_2021_minus_2023_units_with_allocation_stress"], -9)

    def test_2021_other_statuses_can_carry_asking_rent_but_are_not_for_rent(self):
        w = dict.fromkeys(WEIGHTS, "8")
        a = [{"CONTROL": str(i), "OCC": str(i), "BEDROOMS": "6", "I_BEDROOMS": "0", **w}
             for i in (1, 2, 3, 4)]
        v = [{"CONTROL": str(i), "ASKINGRENT": "1", "I_ASKINGRENT": "0", **w}
             for i in (2, 3, 4)]
        self.assertEqual(join_2021(a, v), [unit(6, 1, 8)])
        with self.assertRaises(ValueError):
            join_2021(a, v[:-1])
        v[0]["FW80"] = "7"
        with self.assertRaises(ValueError):
            join_2021(a, v)

    def test_zero_replicate_domain_is_rejected(self):
        singleton = Unit(2, 1, False, False, (D(7),) + (D(0),) * 80)
        with self.assertRaises(ValueError):
            compare([singleton], [unit(2, 1, 3)])

    def test_retained_estimates(self):
        p = Path(__file__).resolve().parents[1] / "nychvs_rental_fit" / "cross_cycle_report.json"
        r = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(r["2021_pooled"]["sample_n"], 279)
        self.assertEqual(r["2023_pooled"]["sample_n"], 110)
        d = r["minimum_bedrooms"]["2"]
        self.assertEqual(d["2021_guaranteed_by_released_band"]["sample_n"], 49)
        self.assertEqual(d["2021_possible_by_released_band"]["sample_n"], 70)
        self.assertAlmostEqual(d["minimum_2021_minus_2023_units_band_only"], 11416.6293)
        self.assertAlmostEqual(d["minimum_2021_minus_2023_units_with_allocation_stress"], -3817.5676)
