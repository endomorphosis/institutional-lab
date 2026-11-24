import itertools
import json
from pathlib import Path
import unittest

from validation.score_exit_capacity import assay as a


class ScoreExitCapacityTests(unittest.TestCase):
    def test_shared_routes_match_capacity_formula_and_policy(self):
        for b, c, m in itertools.product(range(7), range(7), range(5)):
            chosen, rows = a.choice(m, (b, c), True)
            first, extra = min(2, b + c), min(m, max(0, b + c - 2))
            self.assertEqual(sum(rows["service"].arrivals), first)
            self.assertEqual(sum(rows["display"].arrivals), first + extra)
            self.assertEqual(rows["display"].private_payoff_x8 - rows["service"].private_payoff_x8,
                             4 - 3 * extra)
            self.assertEqual(chosen, "service" if extra >= 2 else "display")

    def test_route_restriction_only_leaves_b_headroom_for_contestable_group(self):
        for b, c, m in itertools.product(range(7), range(7), range(5)):
            chosen, rows = a.choice(m, (b, c), False)
            extra = min(m, max(0, b - 2))
            self.assertEqual(sum(rows["display"].arrivals) - sum(rows["service"].arrivals), extra)
            self.assertEqual(chosen, "service" if extra >= 2 else "display")
            for row in rows.values():
                self.assertLessEqual(row.arrivals[0], b)
                self.assertLessEqual(row.arrivals[1], c)
                self.assertLessEqual(sum(row.arrivals), row.demand)

    def test_capacity_can_reduce_observed_exits_by_changing_policy(self):
        narrow, n = a.choice(4, (2, 1), True)
        wide, w = a.choice(4, (2, 2), True)
        self.assertEqual((narrow, n[narrow].arrivals, n[narrow].resident_value),
                         ("display", (2, 1), 14))
        self.assertEqual((wide, w[wide].arrivals, w[wide].resident_value),
                         ("service", (2, 0), 36))
        self.assertGreater(sum(w["display"].arrivals), sum(n["display"].arrivals))

    def test_saturated_capacity_and_no_information_are_distinct_failures(self):
        saturated, s = a.choice(4, (1, 1), True)
        uninformed, u = a.choice(0, (2, 4), True)
        self.assertEqual((saturated, uninformed), ("display", "display"))
        self.assertEqual((s["display"].demand, s["service"].demand), (6, 2))
        self.assertEqual((u["display"].demand, u["service"].demand), (2, 2))
        self.assertEqual(s["display"].arrivals, s["service"].arrivals)
        self.assertEqual(u["display"].arrivals, u["service"].arrivals)

    def test_report_exact_and_invalid_inputs_rejected(self):
        pinned = Path(a.__file__).with_name("report.json").read_text()
        self.assertEqual(pinned, a.render(a.report()))
        self.assertEqual(len(json.loads(pinned)["rows"]), 40)
        for bad in (-1, 5, True):
            with self.assertRaises(ValueError):
                a.choice(bad, (1, 1), True)
        for bad in [(-1, 0), (1,), (False, 1)]:
            with self.assertRaises(ValueError):
                a.choice(1, bad, True)
        with self.assertRaises(TypeError):
            a.choice(1, (1, 1), 1)
