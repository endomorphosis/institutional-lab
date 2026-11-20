import json
import unittest

from empirical.succession.kin_roles import ROOT, evaluate, load_roles, validate
from empirical.succession.ruler_records import load_extract


class KinRolesTests(unittest.TestCase):
    def test_preserve_directional_misclassification(self):
        report = evaluate(load_extract(), load_roles())
        actual = json.loads(json.dumps(report, default=str))
        self.assertEqual(actual, json.loads((ROOT / "report.json").read_text()))
        all_events = report["all_observed_events"]
        self.assertEqual(all_events["actor_by_successor_matrix_0_1"], [[91,34],[6,55]])
        self.assertEqual((all_events["coded_close_actor_events"],
                          all_events["counts_using_close_successor_as_proxy"]), (61,89))

    def test_missing_and_duplicate_roles_fail_instead_of_becoming_outsiders(self):
        events = load_roles()
        rows = load_extract()
        with self.assertRaisesRegex(ValueError,"does not match"):
            validate(rows, events[1:])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            validate(rows, (*events,events[0]))
