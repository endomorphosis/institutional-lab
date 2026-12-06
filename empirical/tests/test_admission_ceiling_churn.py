"""Archive and synthetic controls for paired founder ceiling contrasts."""

from itertools import combinations
import subprocess
import sys
import unittest

from validation.regime_admission_exit_prospective import ceiling_churn as churn, score


class CeilingChurnTest(unittest.TestCase):
    def test_ordered_first_crossing_and_nonfounder_filter(self):
        founders = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
        tight = {"ticks": [["", "", [
            [score.POLICY, 0, 1, [0, 2, 3, 80], None],
            [score.COMMIT, 0, 2, [0, 1], 1],
            [score.POLICY, 2, 1, [1], None],
        ], 1], ["", "", [[score.POLICY, 2, 0, [0], None]], 0]]}
        wide = {"ticks": [["", "", [[score.COMMIT, 0, 2, [2, 4], 1]], 1],
                          ["", "", [[score.COMMIT, 0, 1, [0, 3], 1]], 1]]}
        t, w = churn.observed(tight, founders), churn.observed(wide, founders)
        c = churn.paired_counts(founders, t, w)
        self.assertEqual((c["neither"], c["tight_only"], c["wide_only"], c["both"]), (0, 1, 3, 1))
        self.assertEqual(c["both_changed_first_tick"], 1)
        self.assertEqual(c["both_changed_first_destination"], 1)
        self.assertEqual(c["tight_ever_policy_denied"], 4)
        self.assertEqual(c["tight_denied_only_after_first"], 1)
        self.assertEqual(c["tight_denied_before_first_then_crossed"], 1)
        self.assertEqual(c["tight_denied_never_crossed"], 2)
        self.assertEqual(c["wide_only_with_tight_policy_denial"], 2)
        self.assertEqual(c["wide_only_to_tight_denied_destination"], 1)
        self.assertNotIn(80, t[1])
        self.assertEqual(t[2][0], {1})  # Later repeat is not a pre-crossing denial.

    def test_inconsistent_origin_not_silently_repaired(self):
        arm = {"ticks": [["", "", [[score.COMMIT, 0, 1, [0], 1]], 1],
                         ["", "", [[score.POLICY, 0, 2, [0], None]], 0]]}
        with self.assertRaisesRegex(ValueError, "origin"):
            churn.observed(arm, {0: 0})

    def test_margin_only_bounds_are_sharp_for_all_small_pairs(self):
        for n in range(7):
            for low in range(n + 1):
                tight = set(range(low))
                a = ({i: (1, 2) for i in tight}, {}, {})
                for high in range(n + 1):
                    attainable = set()
                    bounds = None
                    for roster in combinations(range(n), high):
                        b = ({i: (1, 2) for i in roster}, {}, {})
                        c = churn.paired_counts(range(n), a, b)
                        lost = len(tight - set(roster))
                        self.assertEqual(c["tight_only"], lost)
                        attainable.add(lost)
                        bounds = c["lost_min_without_matching"], c["lost_max_without_matching"]
                    self.assertEqual(attainable, set(range(bounds[0], bounds[1] + 1)))

    def test_exact_cli_and_reference_pins(self):
        archive = (churn.HERE / "execution_trace.json.gz").read_bytes()
        prior = (churn.HERE / "execution_score.json").read_bytes()
        with self.assertRaisesRegex(ValueError, "archive"):
            churn.assess(archive + b"\n", prior)
        with self.assertRaisesRegex(ValueError, "score"):
            churn.assess(archive, prior + b"\n")
        report = churn.assess(archive, prior)
        self.assertEqual((report["validated_cells"], report["matched_exit_on_pairs"]), (192, 48))
        self.assertEqual(len(report["by_ecology_seed"]), 8)
        pooled = report["pooled"]
        self.assertEqual(pooled["tight_policy_denial_events_all_households"], 63)
        self.assertEqual(pooled["relative_change"]["resident_vote"]["net_change_per_opening_founder"], "1/48")
        self.assertEqual(pooled["relative_change"]["hereditary"]["net_change_per_opening_founder"], "7/480")
        for role, lost, gained, upper in (("neo_monarchy", 2, 10, 80),
                                         ("resident_vote", 4, 2, 84), ("hereditary", 1, 2, 99)):
            c = pooled["by_opening_regime"][role]
            self.assertEqual(c["tight_only"], lost)
            self.assertEqual(c["wide_only"], gained)
            self.assertEqual(c["wide_only_to_tight_denied_destination"], gained)
            self.assertEqual((c["lost_min_without_matching"], c["lost_max_without_matching"]), (lost, upper))
        output = subprocess.check_output([sys.executable, "-m", churn.__name__])
        self.assertEqual(output, (churn.HERE / "ceiling_churn_report.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
