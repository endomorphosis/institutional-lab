from fractions import Fraction as Q
import json
import unittest

from empirical.irs_county_mobility.open_policy import (
    complete, evaluate, metrics, policy_frontier, shift, DEVELOPMENT,
)


class OpenPolicyTests(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(DEVELOPMENT.read_text())["counties"]
        self.i = "41051"

    def test_only_one_unobserved_cell_and_all_directional_margins(self):
        for s in (0, 238, 5622340):
            table = complete(self.c, s)
            for i, counts in self.c.items():
                self.assertEqual(table[i], counts["outgoing"])
                self.assertEqual({j: table[j][i] for j in table}, counts["incoming"])
            self.assertEqual(table["outside"]["outside"], s)

    def test_identical_at_unit_multiplier(self):
        rows = complete(self.c, 31)
        self.assertEqual(rows, shift(rows, self.i, Q(1)))

    def test_mass_support_and_panel_balance(self):
        for s in (0, 1, 4321):
            rows = complete(self.c, s)
            v = shift(rows, self.i, Q(4, 5))
            for i in v:
                self.assertEqual(sum(v[i].values()), sum(rows[i].values()))
                self.assertTrue(all((v[i][j] > 0) == (rows[i][j] > 0) for j in v))
            a = metrics(v, self.i)
            self.assertEqual(a["panel_end"]-a["panel_start"],
                             a["panel_arrivals"]-a["panel_departures"])

    def test_strict_exterior_sensitivity_but_no_incumbent_response_difference(self):
        low, high = [metrics(shift(complete(self.c, s), self.i, Q(9, 10)), self.i)
                     for s in (0, 10)]
        self.assertGreater(low["focal_outside_arrivals"], high["focal_outside_arrivals"])
        self.assertEqual(low["focal_departures"], high["focal_departures"])
        self.assertEqual(low["focal_outside_departures"], high["focal_outside_departures"])
        self.assertEqual(low["focal_internal_arrivals"], high["focal_internal_arrivals"])

    def test_threshold_matches_ledger_on_both_sides(self):
        for site in ("41051", "41067"):
            k, premium = Q(9, 10), Q(3, 200)
            result = policy_frontier(self.c, site, k, premium)
            t = result["continuous_stayers_tie"]
            self.assertEqual(result["choice_region"], "extract_below_reform_above")
            s = t.numerator // t.denominator
            for n, sign in ((s, 1), (s+1, -1)):
                rows = complete(self.c, n)
                gap = metrics(shift(rows, site, k), site)["focal_end"]*(1+premium) \
                    - metrics(rows, site)["focal_end"]
                self.assertGreater(sign*gap, 0)

    def test_frontier_ties_respect_zero_and_unattained_limit(self):
        k = Q(9, 10)
        f = policy_frontier(self.c, self.i, k, Q(0))
        self.assertEqual(f["choice_region"], "all_reform")
        a = policy_frontier(self.c, self.i, k, f["premium_tie_at_zero"])
        b = policy_frontier(self.c, self.i, k, f["premium_tie_in_limit"])
        self.assertEqual(a["choice_region"], "tie_at_zero_else_reform")
        self.assertEqual(b["choice_region"], "all_extract")

    def test_zero_exterior_focal_baseline_removes_external_sensitivity(self):
        c = self.c
        r = c[self.i]
        r["destination_total"] -= r["incoming"]["outside"]
        r["incoming"]["outside"] = 0
        k = Q(9, 10)
        f = policy_frontier(c, self.i, k, Q(0))
        for delta, region in ((0, "all_tie"), (Q(1, 100000), "all_extract")):
            a = policy_frontier(c, self.i, k, f["premium_tie_at_zero"]+delta)
            self.assertEqual(a["choice_region"], region)

    def test_reject_bad_counts_and_approximate_policy_parameters(self):
        for s in (True, 0.0, -1):
            with self.assertRaises(ValueError):
                complete(self.c, s)
        with self.assertRaises(ValueError):
            shift(complete(self.c, 0), self.i, .9)
        self.c[self.i]["incoming"]["outside"] += 1
        with self.assertRaises(ValueError):
            complete(self.c, 0)

    def test_report_is_exact_and_reproducible(self):
        actual = json.loads(json.dumps(evaluate(), default=str))
        self.assertEqual(actual, json.loads(DEVELOPMENT.with_name("open_policy.json").read_text()))
        self.assertEqual(len(actual["runs"]), 18)
