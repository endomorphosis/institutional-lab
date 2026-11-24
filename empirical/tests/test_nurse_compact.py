from fractions import Fraction
from itertools import product
import unittest

from empirical.licensure_portability.nurse_compact import activation_bounds, dossier, measures


class NurseCompactTest(unittest.TestCase):
    def test_dossier_preserves_outcome_and_specification(self):
        study = dossier()["published_observation"]
        self.assertEqual(study["states"], study["first_time_adopters"] + study["comparison_states"])
        rows = study["outcomes"]
        self.assertEqual(rows["interstate_rn_inflow"]["controlled_twfe"], (27, 61, 310, "0.67"))
        self.assertEqual(rows["license_employment_mismatch"]["controlled_twfe"],
                         (-330, 163, 206, "0.054"))
        self.assertEqual(rows["interstate_rn_inflow"]["baseline_twfe"], (18, 56, 364, "0.76"))
        self.assertEqual(rows["license_employment_mismatch"]["baseline_twfe"],
                         (-532, 204, 234, "0.015"))

    def test_ratio_witness_holds_acs_weights_fixed(self):
        rows = dossier()["synthetic_ratio_witness"]["frames"]
        base, jobs, records = (rows[k] for k in ("opening", "employment_count_only",
                                                "license_record_count_only"))
        self.assertEqual(jobs["shares"], records["shares"])
        self.assertEqual(Fraction(base["shares"]["interstate_rn_inflow"]), Fraction(77, 2500))
        self.assertEqual(base["shares"]["interstate_rn_inflow"], jobs["shares"]["interstate_rn_inflow"])
        self.assertEqual(Fraction(jobs["shares"]["license_employment_mismatch"])
                         - Fraction(base["shares"]["license_employment_mismatch"]), -Fraction(33, 1000))
        self.assertEqual(jobs["counts"][2]-base["counts"][2], 0)
        self.assertEqual(jobs["counts"][3]-base["counts"][3], 1749)
        self.assertEqual(records["counts"][2]-base["counts"][2], -3000)
        self.assertEqual(records["counts"][3]-base["counts"][3], 0)

    def test_activation_bounds_against_individual_histories(self):
        for population in range(6):
            masks = range(1 << population)
            histories = {}
            for before, after in product(masks, repeat=2):
                key = before.bit_count(), after.bit_count()
                histories.setdefault(key, set()).add(((~before) & after).bit_count())
            for (before, after), feasible in histories.items():
                result = activation_bounds(population, before, after)
                for key, count in (("minimum_activation", min(feasible)),
                                   ("maximum_activation", max(feasible))):
                    w = result[key]
                    self.assertTrue(all(v >= 0 for v in w.values()))
                    self.assertEqual(sum(w.values()), population)
                    self.assertEqual(w["inactive_to_employed"], count)
                    self.assertEqual(w["employed_to_inactive"]+w["remained_employed"], before)
                    self.assertEqual(w["inactive_to_employed"]+w["remained_employed"], after)
        f = dossier()["synthetic_closed_cohort"]["bounds"]
        self.assertEqual(f["minimum_activation"]["inactive_to_employed"], 3300)
        self.assertEqual(f["maximum_activation"]["inactive_to_employed"], 45000)
        self.assertEqual(f["maximum_activation"]["employed_to_inactive"], 41700)

    def test_validity_guards_and_independent_zero_denominators(self):
        self.assertEqual(measures(0, 0, 3, 5),
                         dict(interstate_rn_inflow=None, license_employment_mismatch=Fraction(-2, 3)))
        self.assertEqual(measures(1, 4, 0, 0),
                         dict(interstate_rn_inflow=Fraction(1, 4), license_employment_mismatch=None))
        for case in ((2, 1, 0, 0), (0, 1, -1, 0), (False, 1, 1, 1), (0, 0, 1, 10**12+1)):
            with self.subTest(case=case), self.assertRaises(ValueError):
                measures(*case)
        for case in ((4, 0, 5), (4, 5, 0), (False, 0, 0), (4, 0, -1)):
            with self.subTest(case=case), self.assertRaises(ValueError):
                activation_bounds(*case)


if __name__ == "__main__":
    unittest.main()
