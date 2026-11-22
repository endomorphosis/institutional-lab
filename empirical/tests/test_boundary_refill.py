from pathlib import Path
import json
import unittest

from institutional_lab.boundary_mobility import Person, World, Window, advance
from institutional_lab.open_endpoint_observer import OUTSIDE, observe
from validation.boundary_refill.assay import evaluate

CAP = {"a": 1, "b": 1, "c": 1}


class BoundaryRefillTests(unittest.TestCase):
    def setUp(self):
        self.world = World((Person("r","a",2), Person("x",OUTSIDE,1), Person("y",OUTSIDE,2)))

    def test_new_vacancy_and_explicit_priority(self):
        end, events = advance(self.world, CAP, Window(("r",), (("y","a"),("x","a"))))
        self.assertEqual([e["result"] for e in events], ["exit","admitted","capacity"])
        self.assertEqual(end.spending,2)
        self.assertEqual({p.id:p.site for p in end.people},{"r":OUTSIDE,"x":OUTSIDE,"y":"a"})

    def test_timing_releases_capacity_only_next_window(self):
        w, events = advance(self.world, CAP, Window(("r",), (("x","a"),)), reuse_vacancies=False)
        self.assertEqual([e["result"] for e in events], ["exit","capacity"])
        after, no_events = advance(w,CAP,Window())
        self.assertEqual((after,no_events),(w,[]))
        with_app, _ = advance(w,CAP,Window(applications=(("x","a"),)),reuse_vacancies=False)
        self.assertEqual(next(p for p in with_app.people if p.id=="x").site,"a")

    def test_budget_constraint_without_partial_charge(self):
        w, events = advance(self.world, CAP, Window(("r",), (("x","a"),)),moving_cost=3)
        self.assertEqual(w,self.world)
        self.assertEqual([e["result"] for e in events],["unaffordable","unaffordable"])
        self.assertEqual([e["cost"] for e in events],[0,0])

    def test_reentry_has_same_id_and_needs_new_window(self):
        with self.assertRaises(ValueError):
            advance(self.world,CAP,Window(("r",),(("r","b"),)))
        after,_ = advance(self.world,CAP,Window(("r",)))
        final,_ = advance(after,CAP,Window(applications=(("r","a"),)))
        self.assertEqual(final.spending,2)
        self.assertEqual(final.people[0],Person("r","a",0))
        obs=observe(CAP,((p.id,p.site) for p in self.world.people),
                    ((p.id,p.site) for p in final.people),unit_kind="simulated_person")
        self.assertEqual(obs["counties"]["a"]["domestic_out"],0)
        self.assertEqual(obs["counties"]["a"]["domestic_in"],0)

    def test_no_phantom_population_or_moves(self):
        scenarios = (Window(("missing",)),Window(("x",)),Window(applications=(("r","b"),)),
                     Window(applications=(("x","a"),("x","b"))))
        for w in scenarios:
            with self.assertRaises(ValueError):
                advance(self.world,CAP,w)
        with self.assertRaises(ValueError):
            advance(World(self.world.people+(Person("z","a",0),)),CAP,Window())

    def test_paired_report_is_reproducible(self):
        report = json.loads(json.dumps(evaluate(),default=str))
        path=Path(__file__).resolve().parents[2]/"validation/boundary_refill/report.json"
        self.assertEqual(report,json.loads(path.read_text()))
        self.assertEqual([r["owner_choice"] for r in report["contrasts"]],
                         ["reform","extract","reform"])
