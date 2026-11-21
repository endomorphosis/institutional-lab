import json
from pathlib import Path
import unittest

from empirical.succession.handover import MealDeath, ObservedHandoverWorld
from validation.succession_handover.assay import evaluate
from validation.succession_vacancy_policy.assay import fixture


class HandoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(json.dumps(evaluate()))

    def test_receipt_reproduction_and_parity(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_handover/report.json"
        self.assertEqual(self.report, json.loads(path.read_text()))
        self.assertTrue(all(x["baseline_report_and_rng_parity"] == [True, True]
                            for x in self.report.values()))

    def test_death_is_bound_to_executed_opening_and_child_can_be_absent(self):
        w, old, _ = fixture(ObservedHandoverWorld, "eligible_children")
        w.step()
        self.assertFalse(w.people[old].alive)
        self.assertFalse(w.handovers())
        w.step()
        handover = next(h for h in w.handovers() if h.group == 0)
        self.assertEqual((handover.meal_death.tick, handover.opening), (1, 2))
        self.assertTrue(handover.direct_child)
        self.assertFalse(self.report["no_children"]["receipt"]["direct_child"])

    def test_funded_removal_does_not_inherit_death_evidence(self):
        receipt = self.report["funded_removal"]["receipt"]
        self.assertEqual(receipt["end"], "FUNDED_REMOVAL")
        self.assertIsNone(receipt["meal_death"])
        self.assertTrue(receipt["eligible_children"])
        self.assertFalse(receipt["direct_child"])

    def test_death_thresholds_are_not_mutually_exclusive(self):
        self.assertEqual(MealDeath(1, 0, 4, True, True).conditions, ("maximum_age", "starvation"))
        self.assertEqual(MealDeath(1, 0, 4, False, True).conditions, ("starvation",))
        self.assertEqual(MealDeath(1, 0, 4, False, False).conditions, ())
