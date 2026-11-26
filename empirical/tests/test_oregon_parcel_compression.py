from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import oregon_parcel_compression as c


class OregonParcelCompressionTest(unittest.TestCase):
    def test_vary_market_and_claims_against_independent_cap_oracle(self):
        for market in range(0, 100001, 10000):
            for base in (0, 330, 500, 1100):
                for park, child in ((0, 0), (50, 0), (40, 40), (150, 420)):
                    result = c.parcel(market, base, park, child)
                    self.assertEqual(result["nonoption_charge"] + result["joint_option_charge"],
                                     min(F(market, 100), base+park+child))
                    self.assertEqual(result["parks_charge"]+result["children_charge"],
                                     result["joint_option_charge"])
                    self.assertEqual(result["parks_charge"]*child, result["children_charge"]*park)

    def test_matched_aggregate_inputs_and_different_increment(self):
        a, b = (c.matched(values) for values in ((161000, 161000), (157000, 165000)))
        for key, expected in (("total_rmv", 322000), ("total_av", 200000),
                              ("old_joint_options", 240), ("pooled_headroom_proxy_increment", 80)):
            self.assertEqual(a[key], expected)
            self.assertEqual(a[key], b[key])
        self.assertEqual((a["net_parks_increment"], b["net_parks_increment"]), (80, 60))
        self.assertEqual((a["modeled_reimbursement"], b["modeled_reimbursement"]), (F(80, 9), F(40, 3)))
        self.assertEqual((a["unfunded_expansion"], b["unfunded_expansion"]), (0, 10))
        self.assertEqual(b["rows"][0]["parks_net_increment"], 0)

    def test_reimbursement_restores_children_without_creating_revenue(self):
        for m in range(130000, 173001, 1000):
            row = c.matched([m])["rows"][0]
            self.assertGreaterEqual(row["children_loss_reimbursed"], 0)
            self.assertEqual(row["after"]["children_charge"]+row["children_loss_reimbursed"],
                             row["before"]["children_charge"])
            self.assertEqual(row["parks_net_increment"],
                             row["after"]["joint_option_charge"]-row["before"]["joint_option_charge"])

    def test_guards_and_report_replay(self):
        for args in ((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, -1)):
            with self.assertRaises(ValueError):
                c.parcel(*args)
        with self.assertRaises(ValueError):
            c.matched([])
        expected = json.dumps(c.report(), indent=1, sort_keys=True, default=str)+"\n"
        self.assertEqual(Path(c.__file__).with_name("oregon_parcel_compression_report.json").read_text(),
                         expected)
