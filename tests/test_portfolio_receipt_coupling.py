from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.portfolio_receipt_coupling import assay


class PortfolioReceiptCouplingTests(unittest.TestCase):
    def test_pinned_replay_and_common_state_marginals(self):
        report = assay.report()
        self.assertEqual(report, json.loads(Path(assay.__file__).with_name("report.json").read_text()))
        for q, row in report["cases_by_high_high_probability"].items():
            ll, lh, hl, hh = map(F, row["state_probabilities"])
            self.assertEqual(sum((ll, lh, hl, hh)), 1)
            self.assertEqual(lh + hh, F(1, 2))
            self.assertEqual(hl + hh, F(1, 2))
            self.assertEqual(hh, F(q))

    def test_expected_deviation_margins_and_mean_inputs(self):
        report = assay.report()
        for q, row in report["cases_by_high_high_probability"].items():
            want = {"against_R": str(-F(3, 8) + F(3, 2)*F(q)), "against_X": "0"}
            self.assertEqual(row["unilateral_extraction_margins"], [want, want])
        central = report["cases_by_high_high_probability"]["1/4"]
        proxy = report["mean_inputs_comparator"]
        self.assertEqual(proxy["expected_controller_payoffs"], central["expected_controller_payoffs"])
        self.assertEqual(proxy["unilateral_extraction_margins"], central["unilateral_extraction_margins"])

    def test_mixed_cells_agree_with_independent_best_response_rule(self):
        def member(x, interval):
            lo, hi = F(interval["lower"]), F(interval["upper"])
            return ((lo < x or x == lo and interval["lower_closed"])
                    and (x < hi or x == hi and interval["upper_closed"]))

        for q, row in assay.report()["cases_by_high_high_probability"].items():
            for a, b in product((F(n, 8) for n in range(9)), repeat=2):
                cells = row["all_independent_equilibrium_probability_cells"]
                membership = sum(all(member(x, r) for x, r in
                                     zip((a, b), cell["extraction_probability_intervals"]))
                                 for cell in cells)
                qv = F(q)
                expected = ((a, b) in ((F(0), F(0)), (F(1), F(1))) if qv < F(1, 4)
                            else True if qv == F(1, 4)
                            else a == 1 or b == 1)
                self.assertEqual(membership, int(expected))

    def test_resource_claims_and_movement_on_each_profile(self):
        report = assay.report()
        expected_moves = {"RR": 0, "RX": 1, "XR": 1, "XX": 0}
        for p, positions in report["fixed_mobility_by_policy"].items():
            self.assertEqual(sum(positions[f"resident_{i}"] != i for i in (0, 1)), expected_moves[p])
        for state in report["state_order"]:
            v, s = state["receiving_value"], F(state["rival_share"])
            self.assertEqual(state["passive_shares"], [str(F(1, 2) - s)] * 2)
            enterprise = {"RR": (4, 4), "RX": (4+v, 3), "XR": (3, 4+v), "XX": (7, 7)}
            for p, ent in enterprise.items():
                self.assertEqual(state["enterprise_receipts"][p], list(map(str, ent)))
                expected = [str(F(ent[i], 2) + s*ent[1-i]) for i in (0, 1)]
                self.assertEqual(state["controller_payoffs"][p], expected)

    def test_invalid_overlap(self):
        for q in (F(-1, 8), F(5, 8), 0.25, True):
            with self.assertRaises(ValueError):
                assay.state_law(q)
