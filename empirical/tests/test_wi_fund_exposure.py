"""Checks of the common-weight projection and one held offer design."""
from fractions import Fraction
import os
from pathlib import Path
import unittest

from empirical.wi_open_enrollment import exposure as e
from empirical.wi_open_enrollment import replay


class WiFundExposureTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        self.assertEqual(e.render().encode(), (replay.HERE / "exposure_report.json").read_bytes())

    def test_historical_only_one_sign_switch(self):
        p = e.report()["booked_balance_sensitivity"]
        self.assertEqual(p["classification"], dict(always_negative=229, always_positive=190,
                         always_zero=1, endpoint_tie=0, strict_sign_switch=1))
        self.assertEqual(p["cents_by_fund_statewide"], [0, 0])
        [b] = p["finite_boundaries"]
        self.assertEqual((b["district"], b["weight"]), ("Mosinee", "5555/13744"))
        self.assertEqual([x["zero"] for x in p["endpoint_and_tie_weights"]], [1, 2, 1])

    def test_endpoint_interior_and_no_root(self):
        self.assertEqual(e.crossing(0, -4), 0)
        self.assertEqual(e.crossing(-4, 4), 1)
        self.assertEqual(e.crossing(3, -6), Fraction(1, 2))
        self.assertIsNone(e.crossing(-5, 4))
        self.assertIsNone(e.crossing(0, 0))
        with self.assertRaises(TypeError):
            e.crossing(False, 2)

    def test_exact_common_weight_retains_simultaneous_ties(self):
        accounts = {1: ("a", 0, 2), 2: ("b", 2, -2), 3: ("c", 1, -2), 4: ("d", -1, 2)}
        x = e.common_weight_profile(accounts)
        self.assertEqual(x["classification"]["endpoint_tie"], 2)
        self.assertEqual(x["classification"]["strict_sign_switch"], 2)
        self.assertEqual(x["endpoint_and_tie_weights"],
                         [{"weight": "0", "negative": 1, "zero": 1, "positive": 2},
                          {"weight": "1/2", "negative": 0, "zero": 2, "positive": 2},
                          {"weight": "1", "negative": 1, "zero": 1, "positive": 2}])
        self.assertTrue(all(y["zero"] == 0 for y in x["open_intervals"]))

    def test_source_rows_fail_closed(self):
        rows = replay.read_projection(replay.HERE / "projection.csv")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            e.account_profiles([rows[0], rows[0]])
        with self.assertRaisesRegex(ValueError, "integer"):
            e.account_profiles([dict(rows[0], f27_revenue_cents=None)])

    def test_held_specialization_matches_literal_cash_account(self):
        f = e.report()["synthetic_offer_weights"]
        self.assertEqual(f["live_tie_weight"], "3555/13744")
        for r in f["rows"]:
            w = Fraction(r["weight_f27"])
            live = (r["deadline"] == "live")
            net = -555500 + 1374400*w
            margin = 600000 - Fraction(1000000, 2) + (net/2 if live else 0)
            self.assertEqual(Fraction(r["owner_margin_cents"]), margin)
            self.assertEqual(r["exit_given_extraction"], "1" if live else "1/2")
            self.assertEqual(r["draw_routes"], {"success": "C", "failure": "B" if live else "stay"})
            self.assertEqual(r["resident"], "wait")
            self.assertEqual(r["owner_comparison"],
                             "extract" if margin > 0 else "restrain" if margin < 0 else "tie")

    def test_zero_private_exposure_is_not_zero_exit(self):
        f = e.report()["synthetic_zero_private_link"]
        self.assertIsNone(f["live_tie_weight"])
        self.assertEqual({y["owner_margin_cents"] for y in f["rows"]}, {"600000"})
        self.assertEqual({y["exit_given_extraction"] for y in f["rows"]}, {"1", "1/2"})

    @unittest.skipUnless(os.environ.get("WI_OPEN_ENROLLMENT_SOURCE_DIR"), "raw DPI originals required")
    def test_raw_source_profiles_match_frozen(self):
        raw = Path(os.environ["WI_OPEN_ENROLLMENT_SOURCE_DIR"])
        import json
        meta, rows = replay.extract(raw, json.loads((replay.HERE / "sources.json").read_text()))
        replay.render(meta, rows)
        self.assertEqual(e.common_weight_profile(e.account_profiles(rows)),
                         e.report()["booked_balance_sensitivity"])
