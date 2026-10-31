import unittest
from copy import deepcopy
from institutional_lab.coupled import CoupledWorld
from institutional_lab.evolution import Allocation, DemographyConfig, Individual, Population
from institutional_lab.kernel import Infeasible, Order, Stock, World


def fixture(**stock):
    return CoupledWorld(World({"A": Stock(**stock)}),
                        Population({"kid": Individual("kid", 1, (0, 1))}), {"kid": "A"})


class CoupledTests(unittest.TestCase):
    def test_food_and_care_debit(self):
        sim = fixture(food=2)
        out = sim.step([], {"kid": Allocation(food=1, care=1)})
        self.assertEqual(sim.world.sites["A"].food, 1)
        self.assertEqual(out["physical"]["labor"]["A"], 1)
        self.assertEqual(sim.population.individuals["kid"].health, 3)

    def test_harvest_can_feed(self):
        sim = fixture()
        sim.step([Order("A", "harvest", 1)], {"kid": Allocation(food=1, care=1)})
        self.assertEqual(sim.world.sites["A"].food, 0)
        self.assertEqual(sim.world.biological_outflows, 1)

    def test_no_free_food_atomic(self):
        sim = fixture()
        before = deepcopy(sim)
        with self.assertRaises(Infeasible):
            sim.step([], {"kid": Allocation(food=1, care=1)})
        self.assertEqual(sim.world.state(), before.world.state())
        self.assertEqual(sim.population.tick, 0)

    def test_care_competes_for_labor(self):
        sim = fixture(food=2, labor=1)
        with self.assertRaises(Infeasible):
            sim.step([Order("A", "mine", 1)], {"kid": Allocation(food=1, care=1)})
        self.assertEqual(sim.world.tick, 0)

    def test_invalid_demography_rolls_back_physics(self):
        sim = fixture(food=2)
        before = sim.world.state()
        with self.assertRaises(ValueError):
            sim.step([], {"kid": Allocation(food=1, care=1)}, (("kid", "missing"),))
        self.assertEqual(sim.world.state(), before)

    def test_unknown_residence_rejected(self):
        sim = fixture(food=2)
        sim.residence.clear()
        with self.assertRaises(ValueError):
            sim.step([], {})

    def test_birth_inherits_site_after_paid_gestation(self):
        pop = Population({p: Individual(p, 20, (0, 1)) for p in ("a", "b")},
                         config=DemographyConfig(gestation=1, conception_probability=1))
        sim = CoupledWorld(World({"A": Stock(food=10)}), pop, {"a": "A", "b": "A"})
        allocation = {p: Allocation(food=1) for p in ("a", "b")}
        sim.step([], allocation, (("a", "b"),))
        sim.step([], allocation)
        self.assertEqual(sim.population.births, 1)
        child = next(p for p in sim.population.individuals if p not in ("a", "b"))
        self.assertEqual(sim.residence[child], "A")
        self.assertEqual(sim.world.biological_outflows, 4)


if __name__ == "__main__":
    unittest.main()
