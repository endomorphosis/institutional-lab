import json
from pathlib import Path
import unittest

from validation.matched_agenda_override.assay import Arm, World, replay, report


class MatchedAgendaOverrideTests(unittest.TestCase):
    def test_literal_exact_grid(self):
        data = report()
        keys = set()
        for row in data["rows"]:
            arm, yes, ready, deadline = (row[k] for k in
                                         ("arm", "yes", "operating_ready", "deadline"))
            keys.add((arm, yes, ready, deadline))
            high = yes in (3, 5)
            if arm == "central_schedules":
                filed, qualifying, agenda, vote, passed = None, None, 1, 2, 2 if high else None
            elif arm == "veto_executable_bypass" and high:
                filed, qualifying, agenda, vote, passed = 1, 1, 3, 4, 4
            else:
                filed, qualifying, agenda, vote, passed = 1, 1 if high else None, None, None, None
            service = {2: 3, 4: 5}.get(passed) if ready else None
            for key, day in dict(filed_day=filed, qualified_day=qualifying,
                                 agenda_day=agenda, vote_day=vote,
                                 passage_day=passed, service_day=service).items():
                self.assertEqual(row[key], day)
            for name, day in dict(qualification=qualifying, agenda=agenda, vote=vote,
                                  passage=passed, service=service).items():
                self.assertEqual(row[name + "_by_deadline"], day in range(deadline + 1))
                self.assertEqual(row[name + "_before_deadline"], day in range(deadline))
        self.assertEqual(len(keys), 96)
        self.assertEqual(len(data["rows"]), 96)
        self.assertEqual(data["worlds"], 32)

    def test_delivery_cutoffs_and_worked_controls(self):
        data = report()["summary"]
        for arm, pass_counts, service_counts in (
            (Arm.CENTRAL, (12, 12), (6, 4)),
            (Arm.EXECUTABLE, (8, 4), (2, 0)),
            (Arm.NOMINAL, (0, 0), (0, 0)),
        ):
            summary = data[arm.value]
            for name, counts in (("passage", pass_counts), ("service", service_counts)):
                self.assertEqual(tuple(summary[f"{name}_{rule}"] for rule in
                                       ("by_deadline", "before_deadline")), counts)
        self.assertEqual(replay(Arm.NOMINAL, World(3, True, 5)).qualified_day, 1)
        self.assertIsNone(replay(Arm.NOMINAL, World(3, True, 5)).vote_day)
        self.assertEqual(replay(Arm.CENTRAL, World(2, True, 5)).vote_day, 2)
        self.assertIsNone(replay(Arm.CENTRAL, World(2, True, 5)).passage_day)
        self.assertEqual(replay(Arm.EXECUTABLE, World(3, False, 5)).passage_day, 4)
        self.assertIsNone(replay(Arm.EXECUTABLE, World(3, False, 5)).service_day)

    def test_changing_only_horizon_never_changes_full_trace(self):
        for arm in Arm:
            self.assertEqual(replay(arm, World(3, True, 0)),
                             replay(arm, World(3, True, 100)))

    def test_out_of_domain_is_rejected(self):
        for args in ((True, True, 3), (6, True, 3), (-1, True, 3),
                     (3, 1, 3), (3, True, True), (3, True, -1)):
            with self.assertRaises(ValueError):
                World(*args)
        with self.assertRaises(ValueError):
            replay("central_schedules", World(3, True, 5))

    def test_published_report_matches_exact_serialization(self):
        path = Path(__file__).resolve().parents[1] / "validation/matched_agenda_override/report.json"
        self.assertEqual(path.read_bytes(),
                         (json.dumps(report(), indent=2, sort_keys=True) + "\n").encode())
