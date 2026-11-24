from copy import deepcopy
from decimal import Decimal as D
import json
from statistics import NormalDist
import unittest

from empirical.regulatory_discretion.benchmark import (
    BONFERRONI_95_FOUR,
    NORMAL_95,
    PENALTIES,
    SOURCE,
    build_report,
    contrast_interval,
    printed_radius,
)
from empirical.regulatory_discretion.verify_pdf import (
    after_label,
    numeric_columns,
    parse_table_iii_b,
    wrapped_columns,
)


class RegulatoryDiscretionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = json.loads(SOURCE.read_text())
        cls.report = build_report(cls.cells)

    def test_pinned_and_counts(self):
        path = SOURCE.with_name("report.json")
        self.assertEqual(self.report, json.loads(path.read_text()))
        table = self.cells["table_ii"]
        self.assertEqual([len(table[p]["cells"]) for p in "ABC"], [3, 4, 11])
        self.assertEqual([table[p]["arm_n"] for p in "ABC"], [[480, 480], [388, 403], [480, 480]])
        self.assertEqual(self.cells["table_iii_b"]["n"], [4168, 4168])
        self.assertEqual(self.report["evidence"], "published_table_cells_not_microdata")

    def test_unadjusted_means_not_substituted(self):
        rows = self.report["selected_table_ii"]
        self.assertEqual(D(rows["any_reading"]["adjusted_itt"]), D("0.21"))
        self.assertEqual(D(rows["any_reading"]["treatment"]) - D(rows["any_reading"]["control"]), D("0.22"))
        self.assertEqual(rows["total_inspections"]["nominal_wald_95"], ["1.4944", "1.9256"])

    def test_penalty_contrasts_widen_for_family(self):
        rows = self.report["table_ii_citation_minus_each_penalty"]
        self.assertEqual(set(rows), set(PENALTIES))
        self.assertGreaterEqual(float(BONFERRONI_95_FOUR), NormalDist().inv_cdf(1 - .05/8))
        expected = {
            "closure_directions": D("-0.025"),
            "bank_guarantees": D("0.05325"),
            "equipment_mandates": D("0.0515"),
            "utility_disconnections": D("0.06535"),
        }
        for name, lower in expected.items():
            row = rows[name]
            a, b = map(D, row["family_95_four_contrasts_envelope"])
            c, d = map(D, row["nominal_95_unknown_covariance_rounding_envelope"])
            self.assertEqual(a, lower)
            self.assertTrue(a < c < d < b)
            self.assertEqual(row["strictly_positive_family_lower_bound"], lower > 0)

    def test_envelope_covers_rho_extremes_and_printed_rounding(self):
        result = contrast_interval("0.20", "0.037", "0.042", "0.033", NORMAL_95)
        self.assertEqual(result, (D(".01334"), D(".30266")))
        corners = []
        for a in (D(".195"), D(".205")):
            for b in (D(".0415"), D(".0425")):
                for se_a in (D(".0365"), D(".0375")):
                    for se_b in (D(".0325"), D(".0335")):
                        for rho in (D(-1), D("-.37"), D(0), D(".61"), D(1)):
                            se = (se_a**2 + se_b**2 - 2*rho*se_a*se_b).sqrt()
                            left, right = a-b-NORMAL_95*se, a-b+NORMAL_95*se
                            self.assertTrue(result[0] <= left <= right <= result[1])
                            corners.extend((left, right))
        self.assertEqual((min(corners), max(corners)), result)
        self.assertEqual(printed_radius("0.020"), D(".0005"))
        with self.assertRaises(ValueError):
            contrast_interval("0.20", "0", "0.042", "0.033", NORMAL_95)

    def test_factorial_joint_not_naive_addition(self):
        factorial = self.report["table_iii_b_factorial"]
        self.assertEqual(factorial["pollution_standardized"]["additive_no_interaction_point_only"], "-0.292")
        self.assertEqual(factorial["pollution_standardized"]["joint_vs_neither_point_only"], "-0.006")
        self.assertEqual(factorial["compliance_indicator"]["joint_vs_neither_point_only"], "0.0289")
        changed = deepcopy(self.cells)
        changed["table_iii_b"]["effects"]["interaction"][0] = "0.000"
        self.assertEqual(build_report(changed)["table_iii_b_factorial"]["pollution_standardized"]
                         ["joint_vs_neither_point_only"], "-0.292")

    def test_layout_parser_prevents_year_and_dummy_contamination(self):
        self.assertEqual(numeric_columns("  Perceived inspections, 2008     2\x0253  2\x0266  0\x0213"),
                         ["2.53", "2.66", "0.13"])
        self.assertEqual(numeric_columns("Audit treatment (=1)    −0·187∗∗    0.0288"),
                         ["-0.187", "0.0288"])
        self.assertEqual(wrapped_columns(" [0·49]  [0.49]  (0\x02032)", "[", "]"),
                         ["0.49", "0.49"])
        with self.assertRaises(ValueError):
            after_label(["Total", "se", "Total", "se"], "Total")
        with self.assertRaises(ValueError):
            after_label(["truncated"], "truncated")

    def test_factorial_parser_column_pairing(self):
        table = """Panel A. Irrelevant
   Inspection treatment (=1)     9.9    8.8
                                  (0.9)  (0.8)
   Panel B. Plant-by-Pollutant Level Pollution
   Inspection treatment (=1)     −0.16    0.05
                                  (0.11)   (0.021)
   Audit treatment (=1)          −0.31    0.019
                                  (0.07)   (0.023)
   Audit × inspection treatment (=1)    0.27    −0.03
                                        (0.12)  (0.03)
   Control mean                   0.65    0.63
   Observations                   3125    3125
   notes
"""
        result = parse_table_iii_b(table)
        self.assertEqual(result["effects"]["audit"], ["-0.31", "0.07", "0.019", "0.023"])
        self.assertEqual(result["effects"]["interaction"], ["0.27", "0.12", "-0.03", "0.03"])
        self.assertEqual(result["control_means"], ["0.65", "0.63"])
        with self.assertRaises(ValueError):
            parse_table_iii_b(table.replace("(0.12)  (0.03)", "(0.12)"))
