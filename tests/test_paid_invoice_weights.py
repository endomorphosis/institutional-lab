from fractions import Fraction
from itertools import product
import json
import unittest

from institutional_lab.paid_invoice_weights import PaidInvoices
from validation.nhs_invoice_weights.assay import HERE, summarize


class PaidInvoiceWeightTests(unittest.TestCase):
    def test_published_replay_is_exact(self):
        self.assertEqual(json.loads(json.dumps(summarize())),
                         json.loads((HERE / "report.json").read_bytes()))

    def test_non_nhs_latest_and_2024_wrapping_control(self):
        previous, _, current, _ = summarize()["rows"]
        self.assertEqual(Fraction(previous["value_share"]), Fraction(235856, 324466))
        self.assertEqual(Fraction(current["count_share"]), Fraction(35241, 68055))
        self.assertEqual(Fraction(current["value_share"]), Fraction(253161, 320083))
        self.assertEqual(current["late_count"], 32814)
        self.assertEqual(current["late_value"], 66922)

    def test_nhs_year_direction_differs_by_weight(self):
        nhs = summarize()["year_changes_pp"]["nhs"]
        self.assertEqual(Fraction(nhs["count_pp"]), 100 * (Fraction(833, 1759) - Fraction(632, 2250)))
        self.assertEqual(Fraction(nhs["value_pp"]), 100 * (Fraction(20494, 28059) - Fraction(24196, 30258)))
        self.assertGreater(Fraction(nhs["count_pp"]), 0)
        self.assertLess(Fraction(nhs["value_pp"]), 0)

    def test_cross_product_is_the_exact_share_gap_for_small_inputs(self):
        for tc, lc, tv, lv in product(range(1, 5), repeat=4):
            observed = PaidInvoices(tc + lc, tc, tv + lv, tv)
            self.assertEqual(observed.weight_gap * observed.paid_count * observed.paid_value,
                             observed.sign_certificate)
            self.assertEqual(observed.value_share > observed.count_share,
                             observed.timely_mean > observed.late_mean)

    def test_all_or_no_timely_rates_and_missing_group_average(self):
        all_timely, none = PaidInvoices(10, 10, 14, 14), PaidInvoices(10, 0, 14, 0)
        self.assertIsNone(all_timely.late_mean)
        self.assertIsNone(none.timely_mean)
        self.assertEqual(all_timely.value_share, 1)
        self.assertEqual(none.value_share, 0)
        self.assertEqual(PaidInvoices(3, 1, 2, 0).timely_mean, 0)

    def test_reject_inconsistent_counts_values_and_types(self):
        for raw in ((0, 0, 0, 0), (2, 3, 4, 1), (2, 0, 4, 1), (2, 2, 4, 3),
                    (2, 1, 4, 5), (True, 1, 4, 2), (2, 1, 4.0, 2),
                    (2, 1, 0, 0), (2, 1, 4, -1)):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                PaidInvoices(*raw)

    def test_compatibility_cannot_substitute_target_or_authorize_fit(self):
        c = summarize()["compatibility"]
        self.assertEqual(c["amount_vs_count"]["findings"], ({"field": "weighting", "issue": "mismatch"},))
        self.assertEqual([x["field"] for x in c["paid_vs_all_owed"]["findings"]], ["cohort", "followup"])
        self.assertEqual([x["field"] for x in c["terms_vs_fixed_30_days"]["findings"]], ["clock"])
        self.assertEqual(c["count_vs_itself"]["status"], "descriptive_match_only")
        self.assertFalse(any(x["calibration_authorized"] for x in c.values()))


if __name__ == "__main__":
    unittest.main()
