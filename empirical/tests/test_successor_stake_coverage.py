from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import unittest

from empirical.succession import successor_stake_coverage as coverage
from empirical.succession.ruler_records import Record
from empirical.succession.successor_clock import report as family_only


def record(p, i, start, last, ended):
    return Record(p, i, i, start, last, start, last+int(not ended), ended, 0, 0, 0, 0, 0)


class SuccessorStakeCoverageTests(unittest.TestCase):
    def test_shared_completions_exhaustively_with_both_codes(self):
        records = (record(1, 1, 100, 101, 1), record(1, 2, 101, 102, 1),
                   record(2, 1, 100, 100, 1), record(2, 2, 101, 101, 0),
                   record(3, 1, 100, 100, 1))
        terminal = {(1, 1): 1, (1, 2): 0, (2, 1): 0, (3, 1): 1}
        cap, q, gain = 4, F(1, 2), 12
        case = coverage.matched_clocks(records, terminal, cap, q, 10, 5, gain,
                                       allow_next_year=True)

        def cost(h):
            return F(10)+5*sum(q**t for t in range(1, h))

        for a, b in product((F(0), F(1, 3), F(1)), repeat=2):
            levels, extra = [], []
            for censored, missing_family, missing_other in product(range(1, 5), range(1, 5), range(2, 5)):
                base = 2*cost(2)+2*cost(1)+cost(censored)
                fam = cost(3)-cost(2)+cost(missing_family)-cost(1)
                other = cost(min(cap, 1+censored))-cost(1)+cost(missing_other)-cost(2)
                levels.append((base+a*fam+b*other)/5)
                extra.append(b*other/5)
            result = coverage.decisions(case, a, b, gain)
            self.assertEqual(result["cost_bounds"], [min(levels), max(levels)])
            self.assertEqual(result["paired_increment_at_fixed_family_share"], [min(extra), max(extra)])

    def test_prior_family_clock_exact_and_missing_terminal_not_reclassified(self):
        current = coverage.report()
        self.assertEqual(current["cohort"], {"accession_reigns": 716,
                                             "observed_terminal": 702, "close_family_code": 482})
        for key, prior in family_only()["cases"].items():
            now = current["cases"][key]
            self.assertEqual(now["clock_counts"]["close_family"], prior["counts"])
            self.assertEqual(now["cost_without_retention"], prior["cost_without_retention"])
            self.assertEqual(now["additional_cost_per_unit_share"]["close_family"],
                             prior["additional_cost_per_unit_retention_bounds"])
            self.assertEqual(now["common_share_break_even"]["close_family"], prior["break_even_retention"])
        self.assertEqual(current["cases"]["45_bins_at_.99_same_or_next_year"]
                         ["equal_magnitude_scenarios"][".12"]["family_only"]["outcome"],
                         "strict_restraint_for_all_completions")
        nine = current["cases"]["45_bins_at_.99_same_or_next_year"]["equal_magnitude_scenarios"][".09"]
        self.assertEqual(nine["family_only"]["outcome"], "no_uniform_strict_decision")
        self.assertEqual(nine["all_observed_codes"]["outcome"], "strict_restraint_for_all_completions")


    def test_input_and_strict_tie_classification(self):
        with self.assertRaisesRegex(ValueError, "binary"):
            coverage.matched_clocks((), {(1, 1): True}, 2, 1, 0, 0, 0)
        case = {"cost_without_retention": [F(10), F(10)],
                "additional_cost_per_unit_share": {"close_family": [F(2), F(2)],
                                                   "other_code": [F(3), F(3)]}}
        self.assertEqual(coverage.decisions(case, 1, 0, 12)["outcome"], "tie_for_all_completions")
        with self.assertRaises(ValueError):
            coverage.decisions(case, 1, F(3, 2), 12)

    def test_deterministic_report(self):
        path = Path(coverage.__file__).with_name("successor_stake_coverage_report.json")
        self.assertEqual(path.read_text(encoding="utf-8"),
                         json.dumps(coverage.report(), indent=2, sort_keys=True, default=str)+"\n")


if __name__ == "__main__":
    unittest.main()
