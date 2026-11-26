from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import levy_apportionment as r


class RegionalLevyApportionmentTest(unittest.TestCase):
    def test_auditor_rows_decimal_cross_check(self):
        rows = r.report()["auditor_preliminary_not_receipts"]["rows"]
        for cap, percent, published in r.ROWS.values():
            raw = cap * Decimal(percent) / Decimal(100)
            self.assertEqual(int(raw.quantize(Decimal(1), rounding=ROUND_HALF_UP)), published)
        for row in rows.values():
            self.assertEqual(row["nearest_dollar_replay"], row["distribution_levy_pay_2027_published"])
            self.assertLess(abs(row["product_minus_published_dollars"]), Fraction(1, 2))
        farm, hast = rows["Farmington"], rows["Hastings"]
        self.assertGreater(farm["distribution_capacity_pay_2027"], hast["distribution_capacity_pay_2027"])
        self.assertLess(farm["product_from_printed_rate"], hast["product_from_printed_rate"])
        self.assertEqual(hast["distribution_levy_pay_2027_published"] -
                         farm["distribution_levy_pay_2027_published"], 447_214)

    def test_fixed_levy_counterfactual_and_wrong_year(self):
        self.assertEqual(r.split(8_000_000, 3_600_000, "0.35"), (1_260_000, 6_740_000))
        self.assertEqual(r.split(8_000_000, 3_000_000, "0.35"), (1_050_000, 6_950_000))
        self.assertEqual(r.split(8_000_000, 3_600_000, "0.337"), (1_213_200, 6_786_800))

    def test_exact_split_without_clipping_across_rates(self):
        for total in (0, 80, 430):
            for rate in (Fraction(0), Fraction(3, 5), Fraction(4, 3)):
                for old in range(11):
                    regional, local = r.split(total, old, rate)
                    next_regional, next_local = r.split(total, old + 7, rate)
                    self.assertEqual(regional + local, total)
                    self.assertEqual(next_regional - regional, 7 * rate)
                    self.assertEqual(next_local - local, -7 * rate)
        self.assertEqual(r.split(1, 4, 1), (4, -3))
        for args in ((-1, 0, 0), (0, -1, 0), (0, 0, -1)):
            with self.assertRaises(ValueError):
                r.split(*args)

    def test_committed_report_matches_replay(self):
        expected = json.dumps(r.report(), indent=1, sort_keys=True, default=str) + "\n"
        self.assertEqual(Path(r.__file__).with_name("levy_apportionment_report.json").read_text(), expected)
