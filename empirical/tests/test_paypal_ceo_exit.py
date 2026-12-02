from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.paypal_ceo_exit import assay


HERE = Path(assay.__file__).parent


def table(rows):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row) + "</tr>" for row in rows
    ) + "</table>"


PACKAGE_ROWS = [
    ("Severance Type", "Amount ($) 1"),
    ("Lump sum equal to a calculated amount", "3,001"),
    ("Up to 18 months of Company-paid coverage", "200"),
    ("Amount equal to the bonus", "1,500"),
    ("12 months of continued vesting of all RSUs in this toy table", "600", "1"),
    ("Continued vesting of PBRSUs when eligible", "—"),
    ("Outplacement services", "5"),
    ("TOTAL", "5,306"),
]
PACKAGE_BEFORE = "<p>Mr. Chriss remained an employee of the Company in a non-officer capacity through March 2, 2026</p>"
PACKAGE_AFTER = ("<p>1 RSUs are valued at $12.34 per share, which was our closing stock price on "
                 "March 2, 2026, Mr. Chriss’ last day of employment.</p>")


def package(rows=PACKAGE_ROWS, before=PACKAGE_BEFORE, after=PACKAGE_AFTER):
    return assay._Document(before + table(rows) + after)


EARNINGS_ROWS = [
    ("Three Months Ended March 31,",), ("2026", "2025"),
    ("(In millions, except percentages)",), ("(unaudited)",),
    ("GAAP operating income", "100", "100"),
    ("Other (1)", "7", "—"), ("Total non-GAAP operating income adjustments", "7", "0"),
]
EARNINGS_NOTE = ("<p>(1) Represents CEO exit costs associated with Alex Chriss' separation "
                 "agreement, including severance payments and acceleration of restricted stock awards.</p>")


class PayPalCEOExitTest(unittest.TestCase):
    def test_proxy_package_separate_amounts_and_decoy_table(self):
        decoy = table([("Level", "Amount"), ("TOTAL", "99,999")])
        parsed = assay.proxy_package(package(before=decoy + PACKAGE_BEFORE))
        self.assertEqual(parsed["cash_denominated_entitlements_usd"], 4501)
        self.assertEqual(parsed["coverage_and_services_listed_usd"], 205)
        self.assertEqual(parsed["continued_rsu_vesting_value_usd"], 600)
        self.assertEqual(parsed["total_reported_value_usd"], 5306)
        self.assertEqual(parsed["pbrsu_display"], "—")
        self.assertEqual(parsed["rsu_price_cents"], 1234)
        self.assertEqual(parsed["rsu_price_and_confirmed_last_employment_date"], "2026-03-02")

    def test_proxy_rejects_malformed_or_ambiguous_rows(self):
        for index, replacement in [
            (1, ("Lump sum equal to toy amount", "30,01")),
            (4, ("12 months of continued vesting of all RSUs", "600", "2")),
            (5, ("Continued vesting of PBRSUs when eligible", "0")),
            (7, ("TOTAL", "5,305")),
        ]:
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                assay.proxy_package(package([*PACKAGE_ROWS[:index], replacement, *PACKAGE_ROWS[index+1:]]))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            assay.proxy_package(package(before=table(PACKAGE_ROWS) + PACKAGE_BEFORE))
        with self.assertRaisesRegex(ValueError, "valuation dates differ"):
            assay.proxy_package(package(after=PACKAGE_AFTER.replace("March 2", "March 3")))

    def test_earnings_rejects_unrelated_row_or_detached_footnote(self):
        decoy = table([("Outflow", "dollars"), ("Other (1)", "99")])
        html = decoy + table(EARNINGS_ROWS) + EARNINGS_NOTE
        self.assertEqual(assay.parse_earnings(assay._Document(html))["other_1_usd_millions_displayed"], 7)
        with self.assertRaisesRegex(ValueError, "CEO exit-cost footnote"):
            assay.parse_earnings(assay._Document(EARNINGS_NOTE + table(EARNINGS_ROWS)))
        with self.assertRaisesRegex(ValueError, "exactly one"):
            assay.parse_earnings(assay._Document(table(EARNINGS_ROWS) * 2 + EARNINGS_NOTE))

    def test_pin_rejects_same_length_corruption(self):
        manifest = json.loads((HERE / "source.json").read_text())
        with TemporaryDirectory() as tmp:
            fake = Path(tmp) / "corrupt-current.html"
            fake.write_bytes(b"x" * manifest["current"]["bytes"])
            with self.assertRaisesRegex(ValueError, "^current: source byte pin mismatch$"):
                assay.evaluate(fake, fake, fake)

    def test_whole_unit_bounds_agree_with_exhaustive_tolerance_check(self):
        for displayed in range(5):
            for price in (*range(1, 25), 50, 151, 500):
                compatible = [
                    n for n in range(451) if abs(price * n - 100 * displayed) <= 50
                ]
                self.assertEqual(
                    assay.compatible_whole_unit_bounds(displayed, price),
                    (compatible[0], compatible[-1]) if compatible else None,
                    (displayed, price),
                )
        for bad in (0, -1, True, 4.0, "10"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                assay.compatible_whole_unit_bounds(10, bad)

    def test_retained_snapshot_separates_all_three_measures(self):
        report = json.loads((HERE / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["sources"], json.loads((HERE / "source.json").read_text()))
        self.assertEqual(report["transition_8k"]["office_and_board_exit"], "2026-02-02")
        self.assertEqual(report["transition_proxy"]["interim_start"], "2026-02-02")
        self.assertEqual(report["transition_proxy"]["permanent_start"], "2026-03-01")
        self.assertEqual(report["transition_8k"]["planned_nonofficer_employment_through"], "2026-03-02")
        p = report["proxy_package"]
        self.assertEqual((p["lump_sum_usd"], p["earned_2025_bonus_usd"]), (6075000, 2646000))
        self.assertEqual((p["cobra_premium_limit_usd"], p["outplacement_services_usd"]), (54237, 6750))
        self.assertEqual(p["cash_denominated_entitlements_usd"], 8721000)
        self.assertEqual(p["coverage_and_services_listed_usd"], 60987)
        self.assertEqual(p["continued_rsu_vesting_value_usd"], 5799664)
        self.assertEqual(p["total_reported_value_usd"], 14581651)
        self.assertEqual(p["pbrsu_display"], "—")
        self.assertEqual(p["rsu_price_cents"], 4563)
        self.assertEqual(assay.compatible_whole_unit_bounds(5799664, 4563), (127102, 127102))
        self.assertEqual(report["conditional_rsu_display_check"]["price_times_units_minus_display_cents"], 26)
        self.assertEqual(report["proxy_beneficial_ownership"]["beneficial_shares_reported"], 505191)
        self.assertEqual(report["proxy_beneficial_ownership"]["common_shares_outstanding_base"], 899673971)
        self.assertEqual(report["q1_issuer_cost_adjustment"]["other_1_usd_millions_displayed"], 10)
        self.assertNotIn("unpaid_usd", report)
