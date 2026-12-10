import gzip
import json
from pathlib import Path
import unittest

from validation.agenda_service_capacity.assay import Arm, Case, replay, report


def run(arm, a=5, b=4, slots=1, rule="standing", order="ABC", ready=True, yes=3):
    return replay(arm, Case(yes, ready, a, b, slots, rule, order))


class AgendaServiceCapacityTests(unittest.TestCase):
    def test_passage_is_not_service_and_preserves_late_events(self):
        slow = run(Arm.EXECUTABLE, a=4)
        self.assertEqual(slow["agenda_trace"]["passage_day"], 4)
        self.assertEqual(slow["eligibility"]["A"], 5)
        self.assertEqual(slow["appointments"], {"A": None, "B": 3, "C": 5})
        self.assertEqual(run(Arm.NOMINAL)["agenda_trace"]["qualified_day"], 1)
        self.assertIsNone(run(Arm.NOMINAL)["agenda_trace"]["vote_day"])
        self.assertIsNone(run(Arm.EXECUTABLE, ready=False)["eligibility"]["A"])
        self.assertEqual(run(Arm.EXECUTABLE, ready=False)["agenda_trace"]["passage_day"], 4)
        self.assertEqual(run(Arm.CENTRAL, yes=2)["agenda_trace"]["vote_day"], 2)
        self.assertIsNone(run(Arm.CENTRAL, yes=2)["agenda_trace"]["passage_day"])

    def test_earlier_eligibility_can_help_harm_or_shift_incidence(self):
        def outcomes(a, b):
            return [run(arm, a, b)["appointments"] for arm in (Arm.CENTRAL, Arm.EXECUTABLE)]

        self.assertEqual(outcomes(5, 4), [{"A": 3, "B": None, "C": 5},
                                          {"A": 5, "B": 3, "C": 6}])
        self.assertEqual(outcomes(4, 4), [{"A": 3, "B": None, "C": 5},
                                          {"A": None, "B": 3, "C": 5}])
        self.assertEqual(outcomes(4, 5), [{"A": 3, "B": 5, "C": 6},
                                          {"A": None, "B": 3, "C": 5}])
        self.assertEqual([run(arm)["possible_total"] for arm in
                          (Arm.CENTRAL, Arm.EXECUTABLE)], [3, 3])
        self.assertEqual(run(Arm.CENTRAL)["max_attainments"], 1)
        self.assertEqual(run(Arm.EXECUTABLE)["max_attainments"], 1)

    def test_priority_and_headroom_controls(self):
        expected = {"A": 5, "B": 3, "C": 6}
        self.assertEqual(run(Arm.CENTRAL, rule="earliest_deadline")["appointments"], expected)
        self.assertEqual(run(Arm.CENTRAL, order="BAC")["appointments"], expected)
        self.assertEqual(run(Arm.CENTRAL, slots=2)["appointments"], {"A": 3, "B": 3, "C": 5})
        self.assertEqual(run(Arm.EXECUTABLE, slots=2)["queue_trace"][0]["unused_slots"], 1)
        self.assertEqual(run(Arm.CENTRAL, a=4, rule="earliest_deadline")["appointments"]["A"], 3)
        self.assertIsNone(run(Arm.CENTRAL, a=4, rule="earliest_deadline",
                              order="BAC")["appointments"]["A"])

    def test_grid_conservation_and_same_slots_across_arms(self):
        data = report()
        keys = set()
        self.assertEqual((data["worlds"], data["cells"]), (192, 576))
        for world in data["rows"]:
            keys.add(tuple(world["inputs"].items()))
            fast, slow, nominal = world["arms"]
            self.assertGreaterEqual(fast["possible_total"], slow["possible_total"])
            self.assertGreaterEqual(fast["feasible_assignments"], slow["feasible_assignments"])
            self.assertEqual(nominal["appointments"], {"A": None, "B": 3, "C": 5})
            for row in world["arms"]:
                self.assertEqual(row["a_completed"] + row["other_completed"], row["actual_total"])
                self.assertLessEqual(row["actual_total"], row["possible_total"])
                seen = {}
                for evt in row["queue_trace"]:
                    self.assertEqual(len(evt["served"]) + evt["unused_slots"], evt["capacity"])
                    self.assertEqual(evt["served"], evt["queue"][:evt["capacity"]])
                    for person in evt["served"]:
                        self.assertNotIn(person, seen)
                        self.assertLessEqual(row["eligibility"][person], evt["day"])
                        self.assertLessEqual(evt["day"], row["deadlines"][person])
                        seen[person] = evt["day"]
                self.assertEqual(row["appointments"], {k: seen.get(k) for k in ("A", "B", "C")})
                self.assertEqual([e["capacity"] for e in row["queue_trace"]],
                                 [world["inputs"]["slots_day3"], 1, 1])
        self.assertEqual(len(keys), 192)

    def test_summary_and_frozen_report(self):
        data = report()
        self.assertEqual(data["central_vs_executable_a_earlier_then_actual_total"], {
            "positive/positive": 11, "positive/negative": 2, "positive/zero": 21,
            "zero/zero": 158,
        })
        path = (Path(__file__).resolve().parents[1] /
                "validation/agenda_service_capacity/report.json.gz")
        self.assertEqual(gzip.decompress(path.read_bytes()),
                         (json.dumps(data, indent=2, sort_keys=True) + "\n").encode())
