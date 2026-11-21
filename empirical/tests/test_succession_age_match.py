import json
import unittest

from validation.succession_age_match.assay import run
from validation.succession_age_match.independent_review import audit_report


class SuccessionAgeMatchTests(unittest.TestCase):
    def test_report_against_original_panel_and_common_risk_sets(self):
        audit_report()

    def test_reproduce_first_seed(self):
        panel = audit_report()
        self.assertEqual(json.loads(json.dumps(run(0))), panel["trajectories"][0])
