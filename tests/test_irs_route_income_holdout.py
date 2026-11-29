import json
from pathlib import Path
import unittest

from empirical.irs_route_income_holdout import assay


class IRSRouteIncomeHoldoutTests(unittest.TestCase):
    def test_count_conditioning_common_support_and_frozen_fit(self):
        ab, ba, ac, cb = ("A", "B"), ("B", "A"), ("A", "C"), ("C", "B")
        train = {ab: (2, 3, 20), ba: (1, 2, 30), ac: (5, 10, 100)}
        test = {ab: (4, 7, 40), ba: (3, 4, 90), cb: (2, 4, 400)}
        r = assay.study(train, test)
        self.assertEqual(r["pooled_training_cents_per_return"], 1_875_000)
        self.assertEqual(r["common_named_routes"], 2)
        self.assertEqual(r["holdout_common_returns"], 7)
        self.assertEqual(r["holdout_named_returns"], 9)
        self.assertEqual(r["observed_state_net_returns"], {"A": -1, "B": 1})
        self.assertEqual(r["observed_state_net_cents"], {"A": 5_000_000, "B": -5_000_000})
        self.assertEqual(r["models"]["directed_route"]["route_l1_cents"], 0)
        self.assertEqual(r["models"]["pooled"]["state_net_sign_matches"], 0)

    def test_route_error_can_cancel_between_opposite_transfers(self):
        e = {("A", "B"): 70, ("B", "A"): 70, ("A", "C"): 10}
        net = assay.balance(e)
        self.assertEqual(dict(net), {"A": -10, "B": 0, "C": 10})
        self.assertLess(sum(map(abs, net.values())), 2*sum(map(abs, e.values())))

    def test_archived_support_and_exact_signed_endpoint_totals(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(r["common_named_routes"], 2543)
        self.assertEqual(r["holdout_published_domestic_returns"]-r["holdout_common_returns"], 53)
        reference = r["observed_state_net_cents"]
        self.assertEqual(sum(reference.values()), 0)
        for row in r["models"].values():
            self.assertEqual(sum(row["state_net_cents"].values()), 0)
            self.assertEqual(sum(assay.sign(reference[s]) == assay.sign(value)
                                 for s, value in row["state_net_cents"].items()),
                             row["state_net_sign_matches"])
