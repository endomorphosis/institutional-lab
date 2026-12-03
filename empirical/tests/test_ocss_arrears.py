from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from empirical.ocss_arrears import build_benchmark as b


REPORT = Path(b.__file__).with_name("benchmark.json")


def layout():
    """Synthetic 54-region layout; exact labels but invented low cell amounts."""
    pages = []
    for table, printed, line_no, _ in b.TABLES:
        rows = [f"Table P-{table} Example", "STATES  2020  2021  2022  2023  2024"]
        for jur in sorted(b.JURISDICTIONS):
            marker = " ¹" if line_no == 28 and jur == "PUERTO RICO" else ""
            rows.append(jur + marker + "  2  2  2  2  2")
        rows.append("TOTALS  108  108  108  108  108")
        rows.append(f"Source: Form OCSE-157, line {line_no}.")
        if line_no == 28:
            rows.append(b.PR_NOTE)
        if line_no in (28, 29):
            rows.append(b.NO_QA_NOTE)
        rows.append(str(printed))
        pages.append("\n".join(rows))
    return "\f".join(pages)


class OcssArrearsTest(unittest.TestCase):
    def test_parser_reconciles_labels_and_preserves_reliability_marker(self):
        data = b.parse_layout(layout())
        self.assertEqual(len(data), 4)
        self.assertEqual({k for k in data["cases_with_arrears_during_fiscal_year"]},
                         b.JURISDICTIONS | {b.TOTAL})
        self.assertEqual(data["cases_with_arrears_during_fiscal_year"]["PUERTO RICO"], (2,)*5)
        summary = b.analyze(data)
        self.assertEqual(summary["annual_jurisdiction_pair_orderings"]["2022"]["all_pairs"], 1378)
        self.assertEqual(summary["annual_jurisdiction_pair_orderings"]["2022"]["tie_in_either"], 1378)
        self.assertEqual(summary["annual_jurisdiction_pair_orderings"]["2022"][
            "published_numeric_sensitivity_including_unreliable_row"]["all_pairs"], 1431)

    def test_malformed_layout_and_totals_fail_closed(self):
        source = layout()
        for old, new, expected in [
            ("ALABAMA  2", "ALABAMA  NR", "invalid data row"),
            ("ALABAMA  2", "ALASKA  2", "duplicate"),
            ("ALABAMA  2", "ALABAMA  $1,00", "invalid data row"),
            ("TOTALS  108", "TOTALS  107", "sum differs"),
            ("2020  2021", "2021  2020", "fiscal-year header"),
            ("PUERTO RICO ¹", "PUERTO RICO", "reliability marker"),
            (b.PR_NOTE, "Other note", "reliability note"),
            ("line 28.", "line 30.", "bad source line"),
        ]:
            with self.subTest(old=old, new=new), self.assertRaisesRegex(ValueError, expected):
                b.parse_layout(source.replace(old, new, 1))

    def test_measures_are_separate_and_refuse_undefined_ratios(self):
        high_reach = b.measure(100, 1, 10, 8)
        high_flow = b.measure(7, 8, 10, 1)
        self.assertEqual(high_reach, (Fraction(4, 5), Fraction(1, 100)))
        self.assertEqual(high_flow, (Fraction(1, 10), Fraction(8, 7)))  # Flow/stock is not a probability.
        self.assertEqual(b.opposite_orderings([high_reach, high_flow, high_reach]), {
            "all_pairs": 3, "strict_opposite": 2, "same_direction": 0, "tie_in_either": 1,
        })
        for args in ((0, 3, 1, 1), (1, 3, 0, 0), (1, 3, 1, 2), (1, -1, 1, 1), (True, 1, 1, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                b.measure(*args)

    def test_same_length_pdf_tamper_rejected_before_poppler(self):
        record = json.loads(REPORT.read_text())["source"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "wrong.pdf"
            path.write_bytes(b"x" * record["bytes"])
            with self.assertRaisesRegex(ValueError, "SHA256"):
                b.evaluate(path)

    def test_retained_snapshot_observed_orderings_and_direction(self):
        data = json.loads(REPORT.read_text())
        annual = data["annual_jurisdiction_pair_orderings"]
        for year, opposite, pairs in [(2020, 513, 1431), (2021, 457, 1431), (2022, 399, 1378),
                                      (2023, 390, 1431), (2024, 385, 1431)]:
            row = annual[str(year)]
            self.assertEqual((row["strict_opposite"], row["all_pairs"], row["tie_in_either"]),
                             (opposite, pairs, 0))
        self.assertEqual(annual["2022"]["published_numeric_sensitivity_including_unreliable_row"]["strict_opposite"], 404)
        self.assertEqual(data["fiscal_2020_to_2024_opposite_direction_jurisdictions"],
                         ["NORTH DAKOTA", "VIRGIN ISLANDS", "WYOMING"])

    def test_retained_snapshot_national_reconciliation_and_exact_arithmetic(self):
        data = json.loads(REPORT.read_text())
        published = data["published_series"]
        self.assertEqual(len(published), 55)
        total = published["TOTALS"]
        self.assertEqual(total["arrears_unpaid_fiscal_year_end_dollars"][-1], 115729967634)
        self.assertEqual(total["cases_with_qualifying_payment_during_fiscal_year"][-1], 5525587)
        for j in range(5):
            for _, _, _, field in b.TABLES:
                self.assertEqual(total[field][j], sum(published[k][field][j] for k in b.JURISDICTIONS))
            for label in published:
                row = published[label]
                self.assertEqual(Fraction(row["case_payment_reach_fraction"][j]),
                                 Fraction(row["cases_with_qualifying_payment_during_fiscal_year"][j],
                                          row["cases_with_arrears_during_fiscal_year"][j]))
                self.assertEqual(Fraction(row["dollar_flow_over_end_stock_fraction"][j]),
                                 Fraction(row["support_distributed_as_arrears_during_fiscal_year_dollars"][j],
                                          row["arrears_unpaid_fiscal_year_end_dollars"][j]))
