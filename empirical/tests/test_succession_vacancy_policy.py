import json
from pathlib import Path
import unittest

from empirical.succession.vacancy_policy import ChildPriorityWorld
from validation.succession_vacancy_policy.assay import evaluate, fixture


class VacancyPolicyTests(unittest.TestCase):
    def test_paired_executed_control_spells(self):
        report = json.loads(json.dumps(evaluate()))
        path = Path(__file__).resolve().parents[2] / "validation/succession_vacancy_policy/report.json"
        self.assertEqual(report, json.loads(path.read_text()))
        eligible = report["eligible_children"]
        self.assertEqual(eligible["outcomes"]["old_office_end"], "DEATH")
        self.assertEqual(eligible["outcomes"]["original"]["current"], 6)
        self.assertEqual(eligible["outcomes"]["priority"]["current"], 23)
        for case in ("no_children", "funded_removal"):
            data = report[case]
            self.assertEqual(data["outcomes"]["original"], data["outcomes"]["priority"])
            self.assertFalse(data["selection"]["used_child_priority"])

    def test_ineligible_child_cannot_bypass_candidate_filter(self):
        world, old, (younger, older) = fixture(ChildPriorityWorld, "eligible_children")
        world.step()
        selected = world._select_executive_replacement(0, old, (younger,), 2)
        self.assertEqual(selected, younger)
        self.assertNotEqual(selected, older)
        self.assertIsNone(world._select_executive_replacement(0, old, (), 2))

    def test_age_tie_uses_smallest_id_not_input_order(self):
        world, old, (one, two) = fixture(ChildPriorityWorld, "eligible_children")
        world.step()
        world.people[two].age = world.people[one].age
        self.assertEqual(world._select_executive_replacement(0, old, (two, one), 2), one)
