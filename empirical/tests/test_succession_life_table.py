from fractions import Fraction
import json
from pathlib import Path
import unittest

from validation.succession_life_table.benchmark import evaluate, hard_cap_fit, survival


class SuccessionLifeTableTests(unittest.TestCase):
    def test_survival_conditions_on_reaching_entry_age(self):
        cohort = {20: 80, 30: 40, 40: 30}
        self.assertEqual(survival(cohort, 20, 40), Fraction(3, 8))
        self.assertEqual(survival(cohort, 20, 30) * survival(cohort, 30, 40),
                         survival(cohort, 20, 40))
        with self.assertRaises(ValueError):
            survival(cohort, 20, 35)
        with self.assertRaises(ValueError):
            survival({20: 10, 30: 11}, 20, 30)

    def test_hard_cap_fit_and_edge_cutpoints(self):
        self.assertEqual(hard_cap_fit([Fraction(3, 4), Fraction(1, 4)]), Fraction(1, 4))
        self.assertEqual(hard_cap_fit([Fraction(1, 9)]), Fraction(1, 9))
        self.assertEqual(hard_cap_fit([Fraction(8, 9)]), Fraction(1, 9))
        with self.assertRaises(ValueError):
            hard_cap_fit([])

    def test_benchmark_receipt(self):
        here = Path(__file__).resolve().parents[2]
        path = here / "validation/succession_life_table/report.json"
        self.assertEqual(evaluate(), json.loads(path.read_text()))
        self.assertEqual(evaluate()["results"]["1751–1790"]["male"]
                         ["conditional_survival_from_age_20"]["60"], 0.488642)
