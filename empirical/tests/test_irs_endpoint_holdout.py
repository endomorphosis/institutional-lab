import json
from fractions import Fraction as F
from pathlib import Path
import unittest

from empirical.irs_endpoint_holdout import assay


class EndpointHoldoutTests(unittest.TestCase):
    def setUp(self):
        self.train = (
            {("A", "B"): (10, 10, 100), ("B", "C"): (2, 2, 20)},
            {"A": ("A", 1, 1, 0), "B": ("B", 10, 10, 99), "C": ("C", 2, 2, 20)},
            {"A": ("A", 10, 10, 100), "B": ("B", 2, 2, 20), "C": ("C", 1, 1, 0)},
        )
        self.holdout = (
            {("A", "B"): (12, 12, 90), ("C", "A"): (3, 3, 35)},
            {"A": ("A", 3, 3, 35), "B": ("B", 12, 12, 90), "C": ("C", 0, 0, 0)},
            {"A": ("A", 12, 12, 90), "B": ("B", 0, 0, 0), "C": ("C", 3, 3, 35)},
        )

    def test_bridge_accounts_for_support_turnover_and_signed_residual(self):
        r = assay.study(self.train, self.holdout)
        self.assertEqual(r["common_named_routes"], 1)
        counts = r["measures"]["returns"]
        a = counts["endpoints"]["A"]
        self.assertEqual(a["forecast_full"], (1, 10))
        self.assertEqual(a["forecast_named"], (0, 10))
        self.assertEqual(a["observed_full"], (3, 12))
        self.assertEqual(a["common_route_change"], (0, 2))
        self.assertEqual(a["named_support_change"], (3, 0))
        self.assertEqual(a["unallocated_change"], (-1, 0))
        self.assertEqual(counts["full_forecast"]["net_mae"], F(8, 3))
        self.assertEqual(counts["full_minus_common_net_l1"], 4)
        self.assertEqual(counts["bridge_net_l1"], 8)
        b = r["measures"]["agi_thousands"]["endpoints"]["B"]
        self.assertEqual(b["train_unallocated"], (-1, 0))

    def test_holdout_named_support_never_changes_the_frozen_forecasts(self):
        routes, inflow, outflow = self.holdout
        alt = ({("A", "B"): routes["A", "B"]}, inflow, outflow)
        base = assay.study(self.train, self.holdout)
        changed = assay.study(self.train, alt)
        for measure in assay.MEASURES:
            for k in ("named_forecast", "full_forecast"):
                self.assertEqual(base["measures"][measure][k], changed["measures"][measure][k])
            a = base["measures"][measure]["endpoints"]["A"]
            b = changed["measures"][measure]["endpoints"]["A"]
            self.assertNotEqual(a["named_support_change"], b["named_support_change"])

    def test_count_residual_cannot_be_negative(self):
        routes, inflow, outflow = self.holdout
        with self.assertRaisesRegex(ValueError, "margin below named"):
            assay.study(self.train, (routes, {**inflow, "B": ("B", 11, 11, 90)}, outflow))

    def test_full_margin_report_matches_prior_pinned_publication_extract(self):
        root = Path(assay.__file__).resolve().parent.parent
        result = json.loads((root/"irs_endpoint_holdout"/"report.json").read_text())
        prior = json.loads((root/"irs_state_income_mix"/"report.json").read_text())
        holdings = prior["waves"]["2324"]["endpoints"]
        fit = prior["waves"]["2223"]["endpoints"]
        self.assertEqual(len(holdings), len(assay.source.FIPS))
        self.assertEqual(len(fit), len(assay.source.FIPS))
        for key, holder, before in zip(sorted(assay.source.FIPS), holdings, fit):
            for field in ("returns", "agi_thousands"):
                ep = result["measures"][field]["endpoints"][key]
                self.assertEqual(ep["forecast_full"], before[field])
                self.assertEqual(ep["observed_full"], holder[field])
