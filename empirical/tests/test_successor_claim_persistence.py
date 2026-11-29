from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.succession import successor_claim_persistence as claim
from empirical.succession.ruler_records import Record


def record(p, r, first, last, ended):
    return Record(p, r, r, first, last, first, last+int(not ended), ended, 0, 0, 0, 0, 0)


class SuccessorClaimPersistenceTests(unittest.TestCase):
    def test_elapsed_clock_shared_year_and_censor(self):
        r = (record(1, 1, 10, 11, 1), record(1, 2, 11, 13, 1),
             record(2, 1, 10, 10, 1), record(2, 2, 11, 11, 0))
        terminal = {(1, 1): 1, (1, 2): 0, (2, 1): 0}
        n, h = claim.exposure_counts(r, terminal, 4, 1)
        self.assertEqual(n, 4)
        self.assertEqual(h[1], ({(2, 1): 1, (3, 2): 1}, {(2, 1): 1, (3, 2): 1}))
        self.assertEqual(h[0], ({(1, 1): 1}, {(1, 1): 1, (2, 2): 1, (3, 3): 1, (3, 1): 1}))
        self.assertEqual(claim.exposure_counts(r, terminal, 4, 0)[1][0][0], {})
        c = claim.coefficients(h[1][0], 4, F(1, 2), F(8), n)
        self.assertEqual(claim.polynomial(c, F(1, 2)), F(5, 16))
        self.assertEqual(sum(c), F(3, 4))
        with self.assertRaisesRegex(ValueError, "binary"):
            claim.exposure_counts(r, {**terminal, (2, 2): 0}, 4, 1)

    def test_grid_edges_and_strict_equality(self):
        self.assertEqual(claim.first_true_grid(lambda i: i > 5, 10),
                         {"status": "bracketed", "last_false": 5, "first_true": 6})
        self.assertEqual(claim.first_true_grid(lambda i: i >= 0, 10)["first_true"], 0)
        self.assertIsNone(claim.first_true_grid(lambda i: i > 10, 10)["first_true"])
        self.assertEqual(claim.outcome(1, 2, 1), "no_uniform_strict_decision")
        self.assertEqual(claim.outcome(1, 1, 1), "tie_for_all_completions")

    def test_archive_and_two_scope_endpoints(self):
        result = claim.report()
        path = Path(claim.__file__).with_name("successor_claim_persistence_report.json")
        self.assertEqual(path.read_text(encoding="utf-8"),
                         json.dumps(result, default=str, sort_keys=True, indent=2)+"\n")
        for case in result["cases"].values():
            one, recurring = (case["modes"][m] for m in
                              ("one_time_realization", "per_period_survival"))
            self.assertEqual(one["probes"]["0"], recurring["probes"]["0"])
            self.assertEqual(one["probes"]["1"], recurring["probes"]["1"])
            for p in (".95", ".99", ".995", ".999"):
                self.assertTrue(all(a < b for a, b in zip(
                    recurring["probes"][p]["loss_minus_gain_bounds"],
                    one["probes"][p]["loss_minus_gain_bounds"])))
            self.assertGreater(recurring["grid_crossings"]["strict_restraint"]["first_true"],
                               one["grid_crossings"]["strict_restraint"]["first_true"])


        for name, expected in (("same_or_next_year", 993710), ("same_year", 997527)):
            cross = result["cases"][name]["modes"]["per_period_survival"]["grid_crossings"]["strict_restraint"]
            self.assertEqual((cross["last_false"], cross["first_true"]), (expected-1, expected))


if __name__ == "__main__":
    unittest.main()
