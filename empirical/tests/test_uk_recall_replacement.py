"""Regression cases for endpoint identity and source classification."""
from copy import deepcopy
import json
import unittest

from empirical.uk_recall_replacement import replay


class UkRecallReplacementTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(replay.CASES.read_text())
        self.cases = self.data["cases"]

    def test_exact_published_replay(self):
        report = json.loads((replay.HERE/"report.json").read_text())
        self.assertEqual(replay.build(self.data),report)

    def test_threshold_and_vacancy_have_different_counts(self):
        r = replay.build(self.data)
        self.assertEqual(r["route_counts"],
                         dict(threshold_failed=1,threshold_passed=4,early_resignation=1))
        self.assertEqual(r["threshold_only"]["previous_party_changed"],3)
        self.assertEqual(r["threshold_only"]["final_affiliation_changed"],4)
        self.assertEqual(r["naive_resignation_as_success"]["episodes"],5)
        self.assertEqual(r["naive_resignation_as_success"]["previous_party_changed"],4)

    def test_personal_turnover_is_not_party_turnover(self):
        p = replay.classify(self.cases[1])
        self.assertTrue(p["person_changed"])
        self.assertFalse(p["previous_party_changed"])
        self.assertTrue(p["final_affiliation_changed"])
        b = replay.classify(self.cases[2])
        self.assertTrue(b["incumbent_ran"])
        self.assertTrue(b["person_changed"])

    def test_clock_starts_are_distinct(self):
        rows = replay.build(self.data)["rows"]
        self.assertEqual([r["days_from_petition_end"] for r in rows],[None,36,42,66,58,38])
        self.assertEqual([r["days_from_recorded_career_end"] for r in rows],[None,36,41,65,58,38])

    def test_return_is_possible_in_schema_but_requires_candidacy(self):
        row = deepcopy(self.cases[2])
        row["by_election"]["winner"] = row["incumbent"]
        self.assertFalse(replay.classify(row)["person_changed"])
        row["by_election"]["incumbent_ran"] = False
        with self.assertRaises(ValueError):
            replay.classify(row)

    def test_reject_bad_seat_or_date_join(self):
        self.cases[1]["by_election"]["poll"] = "2019-04-30"
        with self.assertRaises(ValueError):
            replay.build(self.data)
        self.cases.append(deepcopy(self.cases[0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):
            replay.build(self.data)
