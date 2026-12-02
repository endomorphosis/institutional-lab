import copy
import json
from itertools import permutations, product
from pathlib import Path
import unittest

from institutional_lab.stable_exit_admission import evaluate, report


class StableExitAdmissionTests(unittest.TestCase):
    def test_priority_flips_incentive_without_altering_feasible_frontier(self):
        first, second, _ = report()["cases"]
        for key in ("residents", "capacities", "gain", "feasible_assignments",
                    "maximum_feasible_count", "maximum_feasible_loss_range"):
            self.assertEqual(first[key], second[key])
        self.assertEqual(first["maximum_feasible_loss_range"], [11, 11])
        self.assertEqual(first["stable_assignments"], [
            dict(assignment={"flexible": "A"}, count=1, owner_loss=4, extraction_advantage=6)])
        self.assertEqual(second["stable_assignments"], [
            dict(assignment={"flexible": "B", "restricted": "A"}, count=2,
                 owner_loss=11, extraction_advantage=-1)])

    def test_distinct_stable_routes_not_a_single_route_prediction(self):
        case = report()["cases"][2]
        self.assertCountEqual([r["assignment"] for r in case["stable_assignments"]],
                              [{"flexible": "A", "restricted": "B"},
                               {"flexible": "B", "restricted": "A"}])
        self.assertEqual({r["owner_loss"] for r in case["stable_assignments"]}, {11})

    def test_independent_slot_partition_oracle(self):
        # Generate assignments via ordered slots, not resident choices. Check
        # hypothetical top-quota retention of a willing applicant after a proposal.
        def oracle(rows, caps, priorities):
            assignments = set()
            raw_slots = [d for d, quota in caps.items() for _ in range(quota)]
            for occupants in product((None, "x", "y"), repeat=len(raw_slots)):
                m = {i: d for i, d in zip(occupants, raw_slots) if i is not None}
                if len(m) != sum(i is not None for i in occupants):
                    continue
                if any(m.get(i) not in [*ds, None] for i, ds in rows.items()):
                    continue
                blocks = []
                for i, ds in rows.items():
                    willing = ds[:ds.index(m[i])] if i in m else ds
                    for d in willing:
                        contenders = {j for j in m if m[j] == d} | {i}
                        accepted = [j for j in priorities[d] if j in contenders][:caps[d]]
                        blocks.append(i in accepted)
                if not any(blocks):
                    assignments.add(tuple(sorted(m.items())))
            return assignments

        routes = [(), ("A",), ("B",), ("A", "B"), ("B", "A")]
        for dx, dy in product(routes, repeat=2):
            orders = {"x": dx, "y": dy}
            rows = [dict(id=i, loss=loss, destinations=orders[i]) for i, loss in (("x", -3), ("y", 5))]
            for qa, qb in product(range(3), repeat=2):
                caps = {"A": qa, "B": qb}
                for pa, pb in product(*(list(permutations([i for i, ds in orders.items() if d in ds]))
                                        for d in caps)):
                    priorities = {"A": pa, "B": pb}
                    got = evaluate(rows, caps, priorities, 2)["stable_assignments"]
                    self.assertEqual({tuple(sorted(r["assignment"].items())) for r in got},
                                     oracle(orders, caps, priorities))
                    for r in got:
                        loss = sum(x["loss"] for x in rows if x["id"] in r["assignment"])
                        self.assertEqual((r["owner_loss"], r["extraction_advantage"]), (loss, 2-loss))

    def test_validation_and_canonical_order(self):
        case = report()["cases"][0]
        rows, caps, prefs = [copy.deepcopy(case[k]) for k in ("residents", "capacities", "priorities")]
        baseline = evaluate(rows, caps, prefs, 10)
        self.assertEqual(baseline, evaluate(rows[::-1], dict(reversed(list(caps.items()))), prefs, 10))
        self.assertEqual((rows, caps, prefs), tuple(case[k] for k in ("residents", "capacities", "priorities")))
        for invalid in ({}, {"A": ["flexible", "flexible"], "B": ["flexible"]},
                        {"A": ["flexible", "restricted"], "B": ["restricted"]},
                        {"A": ["flexible", []], "B": ["flexible"]}):
            with self.assertRaises(ValueError):
                evaluate(rows, caps, invalid, 10)
        for invalid in (True, 1.5, 10**10):
            with self.assertRaises(ValueError):
                evaluate(rows, caps, prefs, invalid)
        with self.assertRaises(ValueError):
            evaluate(rows * 4, caps, prefs, 10)
        self.assertEqual(evaluate([], {"X": 0}, {"X": []}, 1)["stable_assignments"],
                         [dict(assignment={}, count=0, owner_loss=0, extraction_advantage=1)])
        capped = dict(caps, A=0, B=0)
        self.assertEqual(evaluate(rows, capped, prefs, 10)["maximum_feasible_count"], 0)

    def test_replay_checked_report(self):
        path = Path(__file__).resolve().parents[1] / "validation/stable_exit_admission/report.json"
        self.assertEqual(json.dumps(report(), indent=2, sort_keys=True) + "\n",
                         path.read_text(encoding="utf-8"))
