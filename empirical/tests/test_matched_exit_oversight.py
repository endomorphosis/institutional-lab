import unittest
from fractions import Fraction as F
from itertools import product

from validation.matched_exit_oversight.assay import build_world, compare, enforcement, report
from institutional_lab.empirical_exit_capacity import load_capacity_profile


class MatchedOversightTests(unittest.TestCase):
    def test_outcome_ledger_recounted_from_individual_allocations(self):
        r = report()
        for channel, penalties in {
            "residual_ownership": (200, 800),
            "same_state_oversight": (200, 800),
            "swapped_oversight": (800, 200),
            "swapped_oversight_budget_shortfall": (0, 0),
        }.items():
            per_state, settled, denied = [], [], []
            for count, penalty in zip((100, 400), penalties):
                extraction = penalty < 500
                # Rebuild the entire origin cohort: 1,200 status quo;
                # under extraction 1,000 after moving and 800 if staying.
                utilities = (([1000]*count+[800]*(1000-count)) if extraction else [1200]*1000)
                per_state.append(sum(1200-x for x in utilities))
                settled.append(count if extraction else 0)
                denied.append([a-count if extraction else 0 for a in (680, 695)])
            arm = r["arms"][channel]
            self.assertEqual(arm["mean_resident_loss_per_origin_adult"], F(sum(per_state), 2000))
            self.assertEqual(arm["mean_private_consequence_if_extraction"], F(sum(penalties), 2))
            self.assertEqual(arm["mean_departure_mass"], F(sum(settled), 2))
            self.assertEqual(arm["mean_capacity_denied_bounds"], [F(sum(a),2) for a in zip(*denied)])
        a, b = (r["arms"][k] for k in ("same_state_oversight", "swapped_oversight"))
        self.assertEqual(a["extraction_probability"], b["extraction_probability"])
        self.assertEqual(a["mean_oversight_resource_cost"], F(45, 2))
        self.assertEqual(a["mean_oversight_resource_cost"], b["mean_oversight_resource_cost"])

    def test_funding_gates_separately_across_probability_grid(self):
        for budget, quarters in product(range(51), range(5)):
            result = enforcement(F(quarters, 4), budget)
            self.assertEqual(result["detection"], 0 if budget < 20 else F(4, 5))
            self.assertEqual(result["private_expected_penalty"], 0 if budget < 45 else 200*quarters)
            cost = result["fixed_monitoring_cost"]+result["expected_response_cost_if_extraction"]
            self.assertLessEqual(cost, budget)

    def test_input_boundaries_and_ties(self):
        with self.assertRaises(ValueError):
            enforcement(F(3, 2), 45)
        with self.assertRaises(ValueError):
            build_world(load_capacity_profile(), "incomplete", (340, 350))
        with self.assertRaises(ValueError):
            compare(report()["matched_worlds"], implementation={"tight": F(5, 8), "roomy": F(1)})
