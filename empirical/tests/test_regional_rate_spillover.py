from decimal import Decimal as D
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import rate_spillover as r


class RegionalRateSpilloverTest(unittest.TestCase):
    def test_fixed_pool_oracle(self):
        for x in range(8):
            for ra, rb in ((F(2, 5), F(1, 2)), (F(1, 2), F(2, 5)), (F(1, 2), F(1, 2))):
                result = r.reallocate((7, 4, 9), (ra, rb, F(2, 3)), x, 3)
                self.assertEqual(sum(result["distribution_capacities_after"]), 20)
                shift = F(x, 20)*(rb-ra)
                self.assertEqual(result["regional_rate_after"]-result["regional_rate_before"], shift)
                self.assertEqual(result["third_locality_regional_charge_delta"], shift*3)

    def test_report_fixture_and_proposed_rate_slice(self):
        report = r.report()
        x = report["synthetic_fixed_pool"]
        self.assertEqual(x["regional_rate_before"], F(".43125"))
        self.assertEqual(x["regional_rate_after"], F(".44375"))
        self.assertEqual(x["third_locality_regional_charge_delta"], F(1, 2))
        self.assertEqual(report["synthetic_equal_rate_negative_control"]
                         ["third_locality_regional_charge_delta"], 0)
        house = report["hypothetical_house_research_not_actual_bill"]["charge_from_printed_rate"]
        self.assertEqual(int(house["areawide_charge"]+F(1, 2)), 1750)
        self.assertEqual(int(house["local_charge"]+F(1, 2)), 4331)
        rows = report["proposed_pay_2027_rate_inputs_not_actual_bills"]["rows"]
        for name, expected in (("Ham Lake", D("260.00022031906")), ("Hilltop", D("-117.35809030176"))):
            residual = rows[name]["delta_vs_fixed_rate_reference"]
            self.assertEqual(D(residual.numerator)/D(residual.denominator), expected)

    def test_input_guards(self):
        for args in (((0, 0, 0), (1, 1, 1), 0, 0), ((1, 1, 1), (1, 1, 1), 2, 1),
                     ((1, 1, 1), (1, 1, 1), 1, 4)):
            with self.assertRaises(ValueError):
                r.reallocate(*args)
        with self.assertRaises(ValueError):
            r.parcel_slice(100, "1.01", 1, 2)

    def test_committed_report_replays(self):
        expected = json.dumps(r.report(), indent=1, sort_keys=True, default=str) + "\n"
        self.assertEqual(Path(r.__file__).with_name("rate_spillover_report.json").read_text(), expected)
