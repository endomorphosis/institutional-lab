"""Tests of the pinned replay contract and report, with no raw PDF dependency."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.pjac_assignment import build_benchmark as b


REPORT = Path(b.__file__).with_name("benchmark.json")


def layout():
    before = "here sum of all payments a parent made across cases over the one-year follow-up period"
    after = ("that parent had an open case. This parent had an open case and any payment was made, "
             "divided by the number of months in the follow-up.")
    table = f"""{b.TABLE_HEADER}
After One Year
PJAC Services Business-as- Usual Group Difference 90 Percent Confidence Interval
Confirmatory outcomes
Proportion of monthly child support  64.1  64.0  0.2 *  (0.1, 0.3)
  obligation paida (%)
Proportion of months with any payment (%)  30.0  30.2  -0.2  (-1.0, 0.0)
Civil contempt of court filed (%)  50.0  70.0  -20.0 ***  (-25.0, -15.0)
Secondary outcomes
Any payment made (%)  35.0  38.0  -3.0  (-7.0, 0.0)
Total amount paid ($)  640  590  50 **  (10, 80)
Total debt amount in the final month of the  10,001  9,000  1,000  (-1, 2,020)
  follow-up period ($)
Sample size (total = 21)  12  9
Notes: Results regression-adjusted, controlling for pre–random assignment characteristics.
Rounding may cause slight discrepancies.
Statistical significance levels are indicated as: *** = 1 percent; ** = 5 percent; * = 10 percent.
The sample includes noncustodial parents enrolled from February 1, 2018, through April 30, 2019.
Sample sizes by site are: Arizona = 1; California = 2; Franklin County = 3; Michigan = 4; Stark County = 5; Virginia = 6.
The median order on debt was $50, so $50 was added. CA used obligation amounts from adjacent months
and information provided at study enrollment. VA minimum order on debt is $65 and $65 was added.
The total amount the parent was ordered to pay across cases during that same period.
Testing a New Approach to Addressing Nonpayment of Child Support | 5
"""
    return "\f".join([before, table, after])


class PJACAssignmentTest(unittest.TestCase):
    def test_fixture_parses_exact_effect_marks_units_and_signs(self):
        r = b.parse_layout(layout())
        self.assertEqual(r["cohort"]["total"], 21)
        self.assertEqual(r["cohort"]["site_counts"]["Franklin County"], 3)
        self.assertEqual(r["measurement"]["debt_order_proxies_usd"], {"Arizona": 50, "Virginia": 65})
        rows = {row["outcome"]: row for row in r["outcomes"]}
        a = rows["payment_to_obligation_ratio"]
        self.assertEqual((a["group_level_unit"], a["effect_and_interval_unit"]), ("percent", "percentage_points"))
        self.assertEqual((a["effect_printed"], a["subtraction_of_displayed_levels"],
                          a["subtraction_minus_effect_printed"]), ("0.2", "0.1", "-0.1"))
        self.assertEqual(a["significance_mark_printed"], "*")
        debt = rows["debt_final_month"]
        self.assertEqual((debt["effect_and_interval_unit"], debt["effect_printed"],
                          debt["subtraction_of_displayed_levels"]), ("USD", "1000", "1001"))
        self.assertEqual(r["componentwise_90_percent_sign_diagnostic"], {
            "entirely_negative": ["civil_contempt_filing"],
            "contains_zero": ["open_case_months_with_any_payment", "any_payment", "debt_final_month"],
            "entirely_positive": ["payment_to_obligation_ratio", "total_amount_paid"],
        })

    def test_rejects_bad_group_partition_order_or_confidence_label(self):
        for old, new, message in (
            ("  12  9", "  13  9", "do not sum"),
            ("Virginia = 6", "Virginia = 7", "site counts"),
            ("Secondary outcomes", "Exploratory outcomes", "outcome families"),
            ("Civil contempt of court filed (%)", "Civil contempt of court avoided (%)", "malformed confirmatory"),
            ("90 Percent Confidence", "95 Percent Confidence", "table header"),
        ):
            with self.subTest(old=old), self.assertRaisesRegex(ValueError, message):
                b.parse_layout(layout().replace(old, new, 1))

    def test_rejects_bad_units_missing_denominator_and_extreme_display_gap(self):
        for old, new, message in (
            ("64.1  64.0", "64.12  64.0", "precision"),
            ("-20.0 ***", "-19.0 ***", "beyond one last-place"),
            ("(-25.0, -15.0)", "(-19.5, -15.0)", "outside ordered"),
            ("that parent had an open case.", "that parent had renewed.", "open-case months denominator"),
            ("so $50 was added", "so $51 was added", "proxy"),
        ):
            with self.subTest(old=old), self.assertRaisesRegex(ValueError, message):
                b.parse_layout(layout().replace(old, new, 1))

    def test_pin_fails_closed_on_same_length_wrong_pdf(self):
        raw = json.loads(REPORT.read_text())["source"]
        with TemporaryDirectory() as temp:
            fake = Path(temp)/"bad.pdf"
            fake.write_bytes(b" " * raw["bytes"])
            with self.assertRaisesRegex(ValueError, "SHA256"):
                b.evaluate(fake)

    def test_retained_actual_sample_outcomes_and_discrepancies(self):
        r = json.loads(REPORT.read_text())
        self.assertEqual(r["source"]["table_pdf_page"], 13)
        self.assertEqual(r["source"]["printed_page"], 5)
        self.assertEqual(r["cohort"]["total"], 5628)
        self.assertEqual(r["cohort"]["pjac_assignment"], 3650)
        self.assertEqual(r["cohort"]["business_as_usual_assignment"], 1978)
        self.assertEqual(sum(r["cohort"]["site_counts"].values()), 5628)
        self.assertEqual([row["effect_printed"] for row in r["outcomes"]], ["-2.3", "-0.8", "-59.0", "-2.2", "-159", "60"])
        self.assertEqual([row["significance_mark_printed"] for row in r["outcomes"]], ["***", "", "***", "*", "***", ""])
        self.assertEqual({
            row["outcome"]: row["subtraction_of_displayed_levels"] for row in r["outcomes"]
            if not row["displayed_subtraction_matches_printed_effect"]
        }, {"civil_contempt_filing": "-59.1", "debt_final_month": "61"})
        self.assertEqual(len(r["componentwise_90_percent_sign_diagnostic"]["entirely_negative"]), 4)
        self.assertEqual(r["componentwise_90_percent_sign_diagnostic"]["contains_zero"],
                         ["open_case_months_with_any_payment", "debt_final_month"])
