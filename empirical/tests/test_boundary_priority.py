from fractions import Fraction
import json
from pathlib import Path
import unittest

from validation.boundary_priority.assay import ATTRIBUTES, best, evaluate, pareto, run


class BoundaryPriorityTests(unittest.TestCase):
    def test_all_reform_applicants_denied_at_full_site(self):
        r = run(tuple(ATTRIBUTES),extract=False)
        self.assertEqual((r["cash"],r["access"]),(96,0))
        self.assertTrue(all(not w["admitted"] for w in r["flow"]))

    def test_receipts_are_cash_and_obey_executed_priority(self):
        r = run(("e3","e4","e1","e2"),extract=True)
        self.assertEqual([w["admitted"] for w in r["flow"]],[["e3"],["e4"],["e1"]])
        self.assertEqual([w["focal_count"] for w in r["flow"]],[4,4,4])
        self.assertEqual([(w["total_focal_cash"],w["transport_spending"]) for w in r["flow"]],
                         [(34,2),(60,4),(88,6)])
        self.assertEqual(r["access"],44)

    def test_chooser_preserves_ties_and_infeasibility(self):
        pool = [dict(access=8,cash=5,priority=[p]) for p in ("a","b")]
        pool.append(dict(access=9,cash=Fraction(9,2),priority=["c"]))
        self.assertEqual(best(pool,8),dict(cash=5,priorities=[["a"],["b"]]))
        self.assertEqual(best(pool,10),dict(cash=None,priorities=[]))
        self.assertEqual(pareto(pool),[["a"],["b"],["c"]])

    def test_exact_report_and_access_floor_reversal(self):
        r = json.loads(json.dumps(evaluate(),default=str))
        fixture = Path(__file__).resolve().parents[2]/"validation/boundary_priority/report.json"
        self.assertEqual(r,json.loads(fixture.read_text()))
        self.assertEqual(len(r["all_priorities"]),24)
        table = r["conditional_access_floors"]
        self.assertEqual((table["0"]["choice"],table["41"]["choice"]),("extract","reform"))
