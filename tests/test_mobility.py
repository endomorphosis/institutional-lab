from copy import deepcopy
import unittest

from institutional_lab.coupled import CoupledWorld
from institutional_lab.evolution import Allocation, Individual, Population
from institutional_lab.kernel import Infeasible, Order, Stock, World
from institutional_lab.mobility import Migration, migrate_and_step, voluntary_destination


def fixture(food=10, material=6, labor=20):
    world = World({site: Stock(food=food, material=material, labor=labor) for site in ("A", "B")})
    people = {p: Individual(p, 20, (0, 1)) for p in ("a", "b", "c")}
    return CoupledWorld(world, Population(people), {"a": "A", "b": "A", "c": "B"})


def meal():
    return {p: Allocation(food=1) for p in ("a", "b", "c")}


class MobilityTests(unittest.TestCase):
    def test_conserved_transfer_and_real_cost(self):
        sim = fixture()
        mineral = sim.world.initial_minerals
        out = migrate_and_step(sim, [Migration("a", "B", food=2, material=3)], [], meal())
        self.assertEqual(sim.residence["a"], "B")
        self.assertEqual(sim.world.sites["A"].food, 5)
        self.assertEqual(sim.world.sites["B"].food, 11)
        self.assertEqual((sim.world.sites["A"].material, sim.world.sites["B"].material), (3, 9))
        self.assertEqual(sim.world.biological_outflows, 4)
        self.assertEqual(out["physical"]["labor"]["A"], 1)
        self.assertEqual(sim.world.initial_minerals, mineral)
        self.assertEqual((sim.world.transit_food, sim.world.transit_material), (0, 0))
        sim.world.check()

    def test_order_invariance(self):
        x, y = fixture(), fixture()
        moves = [Migration("a", "B", food=1, material=2), Migration("c", "A", food=1, material=1)]
        migrate_and_step(x, moves, [], meal())
        migrate_and_step(y, list(reversed(moves)), [], meal())
        self.assertEqual(x.world.state(), y.world.state())
        self.assertEqual(x.residence, y.residence)

    def test_aggregate_outgoing_double_spend(self):
        sim = fixture(material=3)
        before = sim.world.state()
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B", material=2), Migration("b", "B", material=2)], [], meal())
        self.assertEqual(sim.world.state(), before)
        self.assertEqual(sim.population.tick, 0)

    def test_incoming_cannot_fund_outgoing(self):
        sim = fixture(material=0)
        sim.world.sites["A"].ore -= 3
        sim.world.sites["A"].material += 3
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B", material=3), Migration("c", "A", material=3)], [], meal())
        self.assertEqual(sim.world.tick, 0)

    def test_new_output_cannot_fund_transfer(self):
        sim = fixture(material=0)
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B", material=1)], [Order("A", "mine", 1)], meal())

    def test_reserved_assets_unavailable_to_production(self):
        sim = fixture(material=2)
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B", material=2)], [Order("A", "build_plant", 1)], meal())
        self.assertEqual(sim.world.transit_material, 0)

    def test_shared_labor_not_reused(self):
        sim = fixture(labor=1)
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B")], [Order("A", "mine", 1)], meal())
        self.assertEqual(sim.world.tick, 0)

    def test_denial_and_capacity_rollback(self):
        for kwargs in ({"admission": {"A": True}}, {"capacity": {"B": 1}}):
            sim = fixture()
            before = deepcopy(sim)
            with self.subTest(kwargs=kwargs), self.assertRaises(Infeasible):
                migrate_and_step(sim, [Migration("a", "B")], [], meal(), **kwargs)
            self.assertEqual(sim.world.state(), before.world.state())
            self.assertEqual(sim.residence, before.residence)
            self.assertEqual(sim.population._rng.getstate(), before.population._rng.getstate())

    def test_simultaneous_departure_frees_capacity(self):
        sim = fixture()
        migrate_and_step(sim, [Migration("a", "B"), Migration("c", "A")], [], meal(), capacity={"A": 2, "B": 1})
        self.assertEqual(sim.residence, {"a": "B", "b": "A", "c": "A"})

    def test_invalid_migrant_and_duplicate(self):
        for moves in ([Migration("unknown", "B")], [Migration("a", "A")],
                      [Migration("a", "B"), Migration("a", "B")]):
            sim = fixture()
            with self.subTest(moves=moves), self.assertRaises(ValueError):
                migrate_and_step(sim, moves, [], meal())
            self.assertEqual(sim.world.tick, 0)

    def test_dead_and_dies_in_transit_rejected(self):
        sim = fixture()
        sim.population.individuals["a"].alive = False
        with self.assertRaises(ValueError):
            migrate_and_step(sim, [Migration("a", "B")], [], {})
        sim = fixture()
        sim.population.individuals["a"].health = 1
        before = sim.world.state()
        with self.assertRaises(Infeasible):
            migrate_and_step(sim, [Migration("a", "B")], [], {})
        self.assertEqual(sim.world.state(), before)
        self.assertTrue(sim.population.individuals["a"].alive)

    def test_empty_batch_still_advances_once(self):
        sim = fixture()
        migrate_and_step(sim, [], [], meal())
        self.assertEqual((sim.world.tick, sim.population.tick), (1, 1))

    def test_numeric_validation(self):
        for amount in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                Migration("a", "B", food=amount)
        sim = fixture()
        for kwargs in ({"capacity": {"B": True}}, {"admission": {"B": 1}}):
            with self.assertRaises(ValueError):
                migrate_and_step(sim, [], [], meal(), **kwargs)

    def test_transit_is_in_accounting_boundary(self):
        world = World({"A": Stock()}, transit_food=3, transit_material=5)
        world.step([])
        world.check()
        self.assertEqual(world.initial_biology, 53)
        self.assertEqual(world.initial_minerals, 125)

    def test_voluntary_strict_gain_and_ties(self):
        self.assertIsNone(voluntary_destination(5, {"A": (6, 1)}))
        self.assertEqual(voluntary_destination(5, {"B": (8, 1), "A": (9, 2)}), "A")
        with self.assertRaises(ValueError):
            voluntary_destination(5, {"A": (8, -1)})
        with self.assertRaises(ValueError):
            voluntary_destination(float("nan"), {})


if __name__ == "__main__":
    unittest.main()
