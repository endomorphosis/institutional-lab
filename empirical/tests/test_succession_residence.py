import json
from pathlib import Path
import unittest

from validation.succession_residence.assay import evaluate
from validation.succession_residence.independent_review import check


class SuccessionResidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(json.dumps(evaluate()))
        cls.scenarios = cls.report["scenarios"]

    def test_reproduces_report_and_passes_separate_receipt_audit(self):
        artifact = Path(__file__).resolve().parents[2] / "validation/succession_residence/report.json"
        self.assertEqual(self.report, json.loads(artifact.read_text()))
        check(self.report)

    def test_retention_differs_with_same_physical_fee(self):
        arms = self.scenarios["retention_flip"]["arms"]
        self.assertEqual([arms[a]["residence_after"] for a in ("original", "priority")], [[1], [0]])
        self.assertIsNone(arms["priority"]["receipt"])

    def test_departure_changes_realized_child_priority_nomination(self):
        arm = self.scenarios["both_request"]["arms"]["priority"]
        self.assertTrue(arm["receipt"]["accepted"])
        self.assertEqual(self.report["conditional_no_move_choices"]["priority"], 23)
        self.assertNotIn(23, arm["priority_receipt"]["eligible"])
        self.assertEqual(arm["opening"]["current"], 22)

    def test_physical_rejection_is_not_voluntary_retention(self):
        arms = self.scenarios["both_request_unaffordable_fee"]["arms"]
        for arm in arms.values():
            self.assertTrue(arm["requested"])
            self.assertEqual(arm["receipt"]["reason"], "moving_food")
            self.assertEqual(arm["residence_after"], [0])
            self.assertEqual(arm["inventory_loss"], 0)
        self.assertEqual(arms["priority"]["opening"]["current"], 23)
