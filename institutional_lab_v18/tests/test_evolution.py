import unittest
from copy import deepcopy
from institutional_lab.evolution import (
    Allocation, DemographyConfig, Individual, InstitutionLineage, Population,
    TEMPLATES, succession,
)
from institutional_lab.kernel import World, Stock


class EvolutionTests(unittest.TestCase):
    def population(self, ages=(18, 18)):
        return Population({
            "a": Individual("a", ages[0], (0, 1)),
            "b": Individual("b", ages[1], (1, 0)),
        }, seed=42, config=DemographyConfig(conception_probability=1))

    def feed(self, p, request=()):
        allocations = {pid: Allocation(food=1, care=1) for pid, x in p.individuals.items() if x.alive}
        return p.step(allocations, len(allocations), len(allocations), request)

    def test_gestation_delay(self):
        p = self.population()
        self.feed(p, (("a", "b"),))
        self.assertEqual(p.births, 0)
        self.feed(p); self.feed(p)
        self.assertEqual(p.births, 0)
        self.feed(p)
        self.assertEqual(p.births, 1)
        child = next(x for x in p.individuals.values() if x.parents)
        self.assertEqual(child.age, 0)
        self.assertEqual(child.parents, ("a", "b"))
        self.assertEqual(child.learned_strategy, "unassigned")

    def test_immature_no_conception(self):
        p = self.population((1, 2))
        self.feed(p, (("a", "b"),))
        self.assertEqual(p.individuals["a"].gestation_remaining, 0)

    def test_seed_reproducible(self):
        p, q = self.population(), self.population()
        for tick in range(12):
            req = (("a", "b"),) if tick % 4 == 0 else ()
            self.feed(p, req); self.feed(q, req)
        self.assertEqual(p.individuals, q.individuals)
        self.assertEqual(p.metrics(), q.metrics())

    def test_missing_care_reduces_survival(self):
        p = Population({"child": Individual("child", 0, (0,))})
        for _ in range(3):
            p.step({"child": Allocation(food=1)}, 1, 0)
        self.assertFalse(p.individuals["child"].alive)
        self.assertEqual(p.deaths, 1)

    def test_budget_validation_atomic(self):
        p = self.population()
        before = deepcopy(p.individuals)
        with self.assertRaises(ValueError):
            p.step({"a": Allocation(food=2)}, 1, 0)
        self.assertEqual(p.individuals, before)
        self.assertEqual(p.tick, 0)
        with self.assertRaises(ValueError):
            p.step({"a": Allocation(care=2)}, 0, 1)
        with self.assertRaises(ValueError):
            Allocation(food=-1)
        with self.assertRaises(ValueError):
            p.step({"ghost": Allocation()}, 0, 0)

    def test_returns_distinct_from_reproduction(self):
        p = self.population()
        p.step({"a": Allocation(food=1, economic_return=1000), "b": Allocation(food=1)}, 2, 0)
        self.assertEqual(p.metrics()["individuals"]["a"]["economic_return"], 1000)
        self.assertEqual(p.births, 0)

    def test_institutional_inheritance_independent(self):
        p = self.population()
        before = deepcopy(p.individuals)
        original = InstitutionLineage("initial", TEMPLATES["monarchic"])
        child = original.replicate("next", 7, 1)
        self.assertEqual(child.parent_lineage, "initial")
        self.assertEqual(child.genome.exit_cost, original.genome.exit_cost + 1)
        self.assertEqual(p.individuals, before)
        self.assertEqual(original.replications, 1)
        original.advance()
        self.assertEqual(original.persistence_ticks, 1)

    def test_succession_preserves_stocks(self):
        w = World({"A": Stock()})
        before = deepcopy(w.sites)
        succession(w, "A", "shareholders", "successor", ("successor",))
        self.assertEqual(before, w.sites)
        self.assertEqual(w.control["A"], "successor")
        with self.assertRaises(ValueError):
            succession(w, "A", "shareholders", "ineligible", ("successor",))

    def test_maturation_count_is_not_birth_count(self):
        p = Population({"a": Individual("a", 20, (0,)),
                        "child": Individual("child", 17, (1,), parents=("a",))})
        self.feed(p)
        self.assertEqual(p.individuals["a"].offspring_matured, 1)
        self.assertEqual(p.individuals["a"].offspring_born, 0)  # pre-existing pedigree
        self.feed(p)
        self.assertEqual(p.individuals["a"].offspring_matured, 1)

    def test_reject_invalid_live_initial_state(self):
        for kwargs in ({"age": 80}, {"age": 81}, {"health": 0}, {"alive": 1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                args = {"identifier": "a", "age": 18, "genotype": (0,)}
                args.update(kwargs)
                Population({"a": Individual(**args)})

    def test_dead_record_at_maximum_age_is_valid(self):
        p = Population({"a": Individual("a", 80, (0,), alive=False)})
        p.step({}, 0, 0)
        self.assertFalse(p.individuals["a"].alive)
        self.assertEqual(p.individuals["a"].age, 80)

    def test_reject_invalid_initial_gestation(self):
        for kwargs in ({"gestation_remaining": 4, "gestation_partner": "b"},
                       {"gestation_remaining": 1, "gestation_partner": "unknown"},
                       {"gestation_remaining": 1, "gestation_partner": "a"},
                       {"gestation_remaining": 1, "gestation_partner": "b", "alive": False},
                       {"gestation_remaining": 1, "gestation_partner": "b", "age": 2},
                       {"gestation_partner": "b"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                args = {"identifier": "a", "age": 18, "genotype": (0,)}
                args.update(kwargs)
                Population({"a": Individual(**args), "b": Individual("b", 18, (1,))})

    def test_gestation_can_retain_deceased_adult_partner(self):
        p = Population({"a": Individual("a", 20, (0,), gestation_remaining=1,
                                         gestation_partner="b"),
                        "b": Individual("b", 20, (1,), alive=False)})
        p.step({"a": Allocation(food=1)}, 1, 0)
        self.assertEqual(p.births, 1)

    def test_reject_malformed_pedigree(self):
        for parents in (("a",), ("x", "x"), ("",), ["x"], ("x", "y", "z")):
            with self.subTest(parents=parents), self.assertRaises(ValueError):
                Population({"a": Individual("a", 18, (0,), parents=parents)})

if __name__ == "__main__":
    unittest.main()
