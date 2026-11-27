from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path
import unittest

from validation.audit_budget_censoring.assay import affordable_count, report, simulate
from validation.audit_workload_budget.assay import report as workload_report


def remaining_budget_oracle(costs, budget):
    completed = []
    for cost in costs:
        if cost > budget:
            break
        budget -= cost
        completed.append(cost)
    return len(completed)


class AuditBudgetCensoringTest(unittest.TestCase):
    def test_exhaustive_prefixes_agree_with_remaining_budget_oracle(self):
        for length in range(5):
            for costs in product(range(1, 5), repeat=length):
                for budget in range(17):
                    self.assertEqual(affordable_count(costs, budget),
                                     remaining_budget_oracle(costs, budget))

    def test_no_skip_and_right_at_budget(self):
        self.assertEqual(affordable_count([2, 5, 1], 3), 1)
        self.assertEqual(affordable_count([2, 5, 1], 7), 2)
        self.assertEqual(affordable_count([2, 5, 1], 8), 3)

    def test_exchangeable_orders_overrepresent_the_cheaper_case(self):
        ids = range(4)
        costs = (2, 6, 3, 5)
        for budget in range(sum(costs) + 1):
            counts = [0] * 4
            for order in permutations(ids):
                n = remaining_budget_oracle((costs[i] for i in order), budget)
                for i in order[:n]:
                    counts[i] += 1
            self.assertLessEqual(counts[1], counts[0])
            if budget == 4:
                self.assertLess(counts[1], counts[0])

    def test_no_data_has_no_flag_rate_and_complete_review_preserves_scores(self):
        exp = simulate([5, 30], 2, 10, (0, 55), trials=8, seed=0)
        empty, complete = exp["hard_caps"]
        self.assertIsNone(empty["a_expected_flag_rate"])
        self.assertIsNone(empty["b_expected_flag_rate"])
        self.assertEqual(complete["full_draws"], 8)
        self.assertEqual(complete["work_spent"], 440)
        self.assertEqual(complete["a_expected_flag_rate"], Fraction(1, 2))

    def test_invalid_inputs(self):
        for bad_weights in ([], [0], [-4], [True], [2.5]):
            with self.assertRaises(ValueError):
                simulate(bad_weights, 1, 0, (0,), trials=1, seed=0)
        with self.assertRaises(ValueError):
            simulate([4], 1, 0, (-1,), trials=1, seed=0)

    def test_replay_and_overlap_with_uncensored_workload_run(self):
        actual = report()
        artifact = (Path(__file__).resolve().parents[1]
                    / "validation/audit_budget_censoring/report.json")
        self.assertEqual(json.dumps(actual, indent=2, sort_keys=True, default=str) + "\n",
                         artifact.read_text())
        exp = actual["paired_observation_experiment"]
        caps = exp["hard_caps"]
        self.assertEqual(exp["population"]["heavy_case_count"], 4543)
        for row in caps:
            self.assertLessEqual(row["work_spent"], row["budget"] * exp["trials"])
        prev = workload_report()["fixed_random_draw_experiment"]["budget_checks"]
        self.assertEqual({r["budget"]: r["full_draws"] for r in caps[2:]},
                         {r["budget"]: r["simulated_draws_fitting_budget"] for r in prev})
        self.assertGreater(exp["full_review_control"]["a_expected_flag_rate"], Fraction(81, 100))
        self.assertLess(caps[0]["a_expected_flag_rate"], Fraction(81, 100))
