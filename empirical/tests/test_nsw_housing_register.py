from fractions import Fraction as F
import unittest

from empirical.nsw_housing_register.replay import closure_witness, report


class TestNSWHousingRegister(unittest.TestCase):
    def test_total_bridge(self):
        r = report()
        t = r["bridge_total"]
        self.assertEqual([t[k] for k in ("opening_active", "additions", "new_tenancies",
                                         "ending_active", "net_other_reductions")],
                         [55880, 18345, 8257, 56332, 9636])
        self.assertEqual(sum(x["net_other_reductions"] for x in r["bridge_by_category"].values()),
                         t["net_other_reductions"])

    def test_audit_figure5_arithmetic(self):
        r = report()["bridge_by_category"]
        self.assertEqual(r["general"]["housed_divided_by_opening_plus_additions"], F(1979, 57995))
        self.assertEqual(r["priority"]["housed_divided_by_opening_plus_additions"], F(6278, 16230))
        self.assertEqual([round(100*x["housed_divided_by_opening_plus_additions"])
                          for x in r.values()], [3, 39])

    def test_reclassification_range(self):
        r = report()["compatible_simplified_accounting"]
        self.assertEqual(r["signed_net_general_to_priority_range"], [-524, 9112])
        for w in r["endpoints_and_no_net_reclassification"]:
            x, g, p = (w[k] for k in ("net_general_to_priority", "other_general_reductions",
                                      "other_priority_reductions"))
            self.assertEqual(g+x, 9112)
            self.assertEqual(p-x, 524)
            self.assertEqual(g+p, 9636)
        for impossible in (-525, 9113):
            with self.assertRaises(ValueError):
                closure_witness(9112, 524, impossible)

    def test_placement_mix_conservation(self):
        r = report()["tenancy_mix_arithmetic"]
        self.assertEqual((r["all_tenancies_change"], r["general_tenancy_change"],
                          r["priority_tenancy_change"]), (-1097, -1740, 643))
        for key in ("volume_first_volume_and_mix", "mix_first_volume_and_mix",
                    "symmetric_volume_and_mix"):
            self.assertEqual(sum(r[key]), -1740)
            self.assertTrue(all(x < 0 for x in r[key]))
            self.assertGreater(abs(r[key][1]), abs(r[key][0]))

    def test_replay_preserves_stock_age_and_offer_units(self):
        r = report()
        self.assertEqual(r["age_stock"]["strict_lower_share_of_active_register"][5],
                         F(18800, 56332))
        self.assertEqual(r["offer_records_separate_denominator"]["refused"], 4478)
        self.assertNotIn("offer_acceptance_as_household_probability", r)
