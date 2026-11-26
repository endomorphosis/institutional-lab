import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from empirical.regional_tax_base.hennepin_levy_calibration import CITIES, accounting, report, stress
from empirical.regional_tax_base.levy_ceiling_exit import finance


class HennepinLevyCalibrationTests(unittest.TestCase):
    def test_separate_county_publications(self):
        for row in CITIES:
            with self.subTest(row=row.name):
                a = accounting(row)
                self.assertTrue(a["rounding_matches"])
                self.assertTrue(a["local_levy_matches"])
                # Do not force the independent rate table to match the implied rate;
                # retain actual residuals rather than claiming a third exact match.
                residual = a["published_minus_implied_rate_bps"]
                self.assertTrue(0 < residual < F(1, 4))
        self.assertGreater(accounting(CITIES[0])["published_minus_implied_rate_bps"], F(1, 20))

    def test_known_classification_by_city_and_ceiling(self):
        statuses = {
            "Minneapolis": ("always_short", "depends_on_distribution_loss"),
            "Bloomington": ("depends_on_distribution_loss", "always_funded"),
            "Brooklyn Center": ("always_short", "depends_on_distribution_loss"),
            "Edina": ("always_funded", "always_funded"),
        }
        for name, x in report()["city_rows"].items():
            model = x["synthetic_stress"]
            self.assertEqual(tuple(model[k]["classification"] for k in ("50_bps", "100_bps")),
                             statuses[name])

    def test_finance_oracle_and_exact_cutoff(self):
        for row, shrink, bump in product(CITIES, (F(0), F(1, 100), F(1, 20)), (F(1, 200), F(1, 100))):
            inputs = (row.local_capacity, row.distribution_capacity, row.certified_levy,
                      row.prior_local_rate, shrink)
            r = stress(*inputs, (0, F(2, 25)), bump)
            # Independently solve the achieved levy at every sampled composition.
            def gap(y):
                return finance(row.certified_levy, row.local_capacity*(1-shrink),
                               row.distribution_capacity*(1-y), row.prior_local_rate,
                               r["local_rate_ceiling"])["levy_funding_gap"]

            observed = [gap(F(i, 10000)) for i in range(801)]
            self.assertEqual(r["levy_shortfall_bounds"], (min(observed), max(observed)))
            cutoff = r["breakeven_distribution_loss_fraction_unclipped"]
            if 0 < cutoff < F(2, 25):
                self.assertEqual(gap(cutoff), 0)
                self.assertGreater(gap((cutoff+F(2, 25))/2), 0)
                self.assertEqual(gap(cutoff/2), 0)

    def test_validation_and_zero_distribution(self):
        self.assertEqual(stress(100, 0, 50, 1, 0, (0, 1), 0)["classification"], "always_funded")
        self.assertIsNone(stress(100, 0, 50, 1, 0, (0, 1), 0)
                          ["breakeven_distribution_loss_fraction_unclipped"])
        for inputs in ((100, 0, 50, 1, 1, (0, 1), 0), (100, 51, 50, 1, 0, (0, 1), 0),
                       (100, 0, 50, 1, 0, (1, 0), 0), (100, 0, 50, 1, 0, (0, 1), -1)):
            with self.assertRaises(ValueError):
                stress(*inputs)

    def test_pinned_report(self):
        report_path = Path(__file__).parents[1] / "regional_tax_base" / "hennepin_levy_calibration_report.json"
        self.assertEqual(json.loads(report_path.read_text()), json.loads(json.dumps(report(), default=str)))


if __name__ == "__main__":
    unittest.main()
