import json
import unittest
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from validation.eligibility_retention import assay


class EligibilityRetentionTests(unittest.TestCase):
    def test_action_switch_and_exact_ties(self):
        for rent, want in [
            (0, "idle"), (2, "idle"), (Q(2001, 1000), "service"),
            (4, "service"), (Q(4001, 1000), "display"), (6, "display"),
        ]:
            got = assay.choose("capable", "gameable", True, rent)
            self.assertEqual(assay.ACTIONS[got], want)
        self.assertEqual(assay.choose("capable", "service_aligned", True, 6), 1)
        self.assertEqual(assay.choose("costly", "service_aligned", True, 6), 0)
        self.assertEqual(assay.choose("costly", "gameable", True, 6), 2)

    def test_legal_eligibility_is_not_retention_or_a_score_pass(self):
        miss = assay.replay("capable", "service_aligned", True, 6, 6)
        pass_ineligible = assay.replay("capable", "service_aligned", False, 6, 1)
        pass_eligible = assay.replay("capable", "service_aligned", True, 6, 1)
        self.assertEqual((miss.action, miss.score_passed, miss.retained), (1, False, False))
        self.assertEqual(
            (pass_ineligible.action, pass_ineligible.score_passed, pass_ineligible.retained),
            (0, True, False),
        )
        self.assertEqual((pass_eligible.action, pass_eligible.retained), (1, True))

    def test_welfare_signs_and_selection_interaction(self):
        vals = assay.report()["results"]
        self.assertEqual(vals["service_aligned"]["interaction"]["total_welfare"], 3)
        self.assertEqual(vals["gameable"]["interaction"]["total_welfare"], Q(7, 4))
        for roster, (retention, net_good, net_bad) in {
            "unselected": (Q(3, 8), 1, Q(-15, 8)),
            "screened": (Q(5, 8), 4, Q(-1, 8)),
        }.items():
            good = vals["service_aligned"]["eligibility_effect"][roster]
            bad = vals["gameable"]["eligibility_effect"][roster]
            self.assertEqual((good["retained"], good["total_welfare"]), (retention, net_good))
            self.assertEqual((bad["retained"], bad["total_welfare"]), (Q(7, 8), net_bad))
            self.assertEqual(bad["service"], 0)

    def test_all_cells_match_independent_expected_value_not_draw_counts(self):
        for roster, signal, eligible, rent in product(
            assay.ROSTERS, assay.SIGNALS, (False, True), (0, 2, 3, 4, 6, 100)
        ):
            reference = [0] * 6
            types = assay.ROSTERS[roster]
            for kind in set(types):
                shares = Q(types.count(kind), len(types))
                probabilities = [Q(v, 8) * eligible for v in assay.SIGNALS[signal]]
                a = sorted(range(3), key=lambda i: (assay.COSTS[kind][i] - rent * probabilities[i], i))[0]
                now = assay.CURRENT[a]
                later = probabilities[a] * assay.CONTINUITY[kind]
                metrics = [a == 1, a == 2, probabilities[a], now, later, now + later]
                reference = [u + shares * v for u, v in zip(reference, metrics, strict=True)]
            matched = assay.mean_for_roster(roster, signal, eligible, rent)
            self.assertEqual(list(matched.values()), reference)

    def test_report_bytes_match_renderer(self):
        pinned = Path(assay.__file__).with_name("report.json").read_text()
        expected = json.dumps(assay.report(), indent=2, sort_keys=True, default=str) + "\n"
        self.assertEqual(pinned, expected)

    def test_invalid_inputs(self):
        for bad in (True, -1, 1.5):
            with self.assertRaises(ValueError):
                assay.choose("capable", "gameable", True, bad)
        with self.assertRaises(TypeError):
            assay.choose("capable", "gameable", 1, 6)
        for bad in (8, -1, False):
            with self.assertRaises(ValueError):
                assay.replay("capable", "gameable", True, 6, bad)


if __name__ == "__main__":
    unittest.main()
