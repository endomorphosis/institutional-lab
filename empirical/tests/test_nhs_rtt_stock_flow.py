import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.nhs_rtt_stock_flow.replay import HERE, MONTHS, Row, balance, extract, parse_table, render


class RttStockFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = json.loads((HERE / "sources.json").read_text())
        cls.report = json.loads((HERE / "report.json").read_text())
        cls.tables = {
            month: {name: Row(**r) for name, r in snapshot.items()}
            for month, snapshot in cls.report["published_tables"].items()
        }

    def test_published_replay_without_pdfs(self):
        self.assertEqual(render(self.tables, self.pins), self.report)

    def test_national_components_not_interchangeable(self):
        v = self.report["national"]
        self.assertEqual([v[k] for k in ("opening", "closing", "starts", "completed",
                                          "starts_less_completed", "stock_decline", "signed_residual")],
                         [7124952, 7014879, 1925831, 1689985, 235846, 110073, 345919])

    def test_negative_residual_survives_disaggregation(self):
        functions = self.report["paired_treatment_functions"]
        negative = {k: v["signed_residual"] for k, v in functions.items() if v["signed_residual"] < 0}
        self.assertEqual(len(functions), 23)
        self.assertEqual(negative, {"Other - Mental Health Services": -375})
        self.assertEqual(sum(r["signed_residual"] for r in functions.values()), 345919)
        self.assertEqual(self.report["directional_minima_if_balanced_by_function"], {
            "sum_minimum_net_outflow_component": 346294, "sum_minimum_net_inflow_component": 375,
        })

    def test_both_reported_treatment_endpoints_hold_same_rtt_totals(self):
        a = self.report["within_reported_completions_only"]
        self.assertEqual((a["treatment_start_lower"], a["treatment_start_upper"]), (319211, 1689985))
        v = self.report["national"]
        for treated_non_admitted in (0, v["non_admitted"]):
            with self.subTest(treated=treated_non_admitted):
                untreated = v["non_admitted"] - treated_non_admitted
                self.assertEqual(v["admitted"] + treated_non_admitted + untreated, v["completed"])

    def test_signed_balance_and_cancellation(self):
        for delta in range(-10, 11):
            with self.subTest(delta=delta):
                r = balance(20, Row(20 - delta, 2, 3, 5))
                self.assertEqual(r["signed_residual"], delta)
                outflow, inflow = (r["minimum_net_outflow_component"], r["minimum_net_inflow_component"])
                self.assertGreaterEqual(outflow, 0)
                self.assertGreaterEqual(inflow, 0)
                self.assertEqual((outflow + 7) - (inflow + 7), delta)

    def test_invalid_counts_and_mismatched_functions_fail(self):
        for wrong in (-1, 1.0, True):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                Row(3, 0, wrong, 5)
        altered = self.tables[MONTHS[1]].copy()
        altered.pop("Urology Service")
        with self.assertRaisesRegex(ValueError, "names differ"):
            render({MONTHS[0]: self.tables[MONTHS[0]], MONTHS[1]: altered}, self.pins)

    def test_wrong_table_and_duplicate_rejected(self):
        title = ("Table 1 – RTT pathways by treatment function, not including estimates for\n"
                 "missing acute trusts, March 2026, England\n")
        with self.assertRaisesRegex(ValueError, "wrong submitted-only table"):
            parse_table(title, "February 2026")
        row = "General Surgery Service   1   0.0%  2  3  4\n"
        with self.assertRaisesRegex(ValueError, "duplicate treatment function"):
            parse_table(title + row + row, "March 2026")

    def test_rejects_nonmatching_pdf_before_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            for pin in self.pins.values():
                (Path(d) / pin["local_name"]).write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                extract(Path(d), self.pins)

    @unittest.skipUnless(os.environ.get("NHS_RTT_STOCK_FLOW_SOURCE_DIR"), "optional pinned NHS PDFs")
    def test_pinned_pdf_replay(self):
        raw = extract(Path(os.environ["NHS_RTT_STOCK_FLOW_SOURCE_DIR"]), self.pins)
        self.assertEqual(raw, self.tables)
        self.assertEqual(render(raw, self.pins), self.report)
