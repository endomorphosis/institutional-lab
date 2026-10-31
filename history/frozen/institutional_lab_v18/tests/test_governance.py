import unittest
from copy import deepcopy
from institutional_lab.evolution import Individual, Population
from institutional_lab.governance import Constituent, Policy, decide, ExecutiveAuthority
from institutional_lab.kernel import World, Stock, Order, Infeasible


def fixture(rule="shareholder", labor=100):
    population = Population({p: Individual(p, 20, (0,)) for p in ("a", "b", "boss", "next")})
    world = World({"A": Stock(labor=labor)}, ownership={"A": "owners"}, control={"A": "boss"})
    electorate = (Constituent("a", True, 6), Constituent("b", True, 4))
    auth = ExecutiveAuthority(rule, "boss", ("A",), electorate, "P")
    menu = (Policy("P", (Order("A", "mine", 1),)), Policy("Q", (Order("A", "mine", 2),)))
    utilities = {"a": {"P": 90, "Q": 84}, "b": {"P": 40, "Q": 48}}
    return world, population, auth, menu, utilities


class GovernanceDecisionTests(unittest.TestCase):
    def setUp(self):
        self.world, self.pop, self.auth, self.menu, self.u = fixture()

    def test_shareholder_conflict_and_minority_record(self):
        d = decide("shareholder", self.menu, self.auth.constituents, self.u, default_policy="P")
        self.assertEqual(d.selected_policy, "P")
        self.assertEqual(d.tally, {"P": 6, "Q": 4})
        self.assertEqual(d.dissenters, ("b",))

    def test_resident_vote_not_share_weights(self):
        cs = (*self.auth.constituents, Constituent("c", True, 0))
        u = dict(self.u, c={"P": 0, "Q": 1})
        self.assertEqual(decide("resident_vote", self.menu, cs, u, default_policy="P").selected_policy, "Q")
        self.assertEqual(decide("shareholder", self.menu, cs, u, default_policy="P").selected_policy, "P")

    def test_nonresident_shareholder_can_vote(self):
        cs = (Constituent("a", False, 10),)
        self.assertEqual(decide("shareholder", self.menu, cs, self.u, default_policy="Q").selected_policy, "P")
        self.assertEqual(decide("resident_vote", self.menu, cs, {}, default_policy="Q").selected_policy, "Q")

    def test_technocratic_declared_objective(self):
        d = decide("technocratic", self.menu, self.auth.constituents, self.u,
                   objective={"P": 1, "Q": 2}, default_policy="P")
        self.assertEqual(d.selected_policy, "Q")
        self.assertEqual(d.dissenters, ("a",))

    def test_voluntary_disagreement_uses_default(self):
        d = decide("voluntary", self.menu, self.auth.constituents, self.u, default_policy="Q")
        self.assertEqual(d.selected_policy, "Q")
        self.assertEqual(d.dissenters, ("a",))

    def test_voluntary_unanimous_change(self):
        u = {p: {"P": 1, "Q": 2} for p in ("a", "b")}
        self.assertEqual(decide("voluntary", self.menu, self.auth.constituents, u,
                                default_policy="P").selected_policy, "Q")

    def test_ties_input_order_invariant(self):
        d = decide("resident_vote", self.menu, self.auth.constituents, self.u, default_policy="Q")
        r = decide("resident_vote", self.menu[::-1], self.auth.constituents[::-1], self.u, default_policy="Q")
        self.assertEqual(d, r)
        self.assertEqual(d.selected_policy, "P")

    def test_indifference_is_not_dissent(self):
        u = {p: {"P": 1, "Q": 1} for p in ("a", "b")}
        d = decide("technocratic", self.menu, self.auth.constituents, u,
                   objective={"P": 0, "Q": 1}, default_policy="P")
        self.assertEqual(d.dissenters, ())

    def test_missing_or_noninteger_utilities_rejected(self):
        for u in ({}, {"a": {"P": 1, "Q": True}, "b": self.u["b"]}):
            with self.assertRaises(ValueError):
                decide("shareholder", self.menu, self.auth.constituents, u, default_policy="P")

    def test_duplicate_constituents_and_policies_rejected(self):
        with self.assertRaises(ValueError):
            decide("shareholder", self.menu, self.auth.constituents * 2, self.u, default_policy="P")
        with self.assertRaises(ValueError):
            decide("shareholder", self.menu * 2, self.auth.constituents, self.u, default_policy="P")

    def test_invalid_default_and_objective_rejected(self):
        with self.assertRaises(ValueError):
            decide("resident_vote", self.menu, self.auth.constituents, self.u, default_policy="missing")
        with self.assertRaises(ValueError):
            decide("technocratic", self.menu, self.auth.constituents, self.u, default_policy="P")


class ExecutiveTests(unittest.TestCase):
    def setUp(self):
        self.world, self.pop, self.auth, self.menu, self.u = fixture()

    def test_authorized_execution_charges_governance(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        out = self.auth.execute("boss", self.pop, self.world, d)
        self.assertEqual(self.world.sites["A"].material, 1)
        self.assertEqual(out["labor"]["A"], 2)
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d)

    def test_unauthorized_actor_rejected(self):
        with self.assertRaises(PermissionError):
            self.auth.submit("next", self.pop, self.menu, self.u, world=self.world)
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        with self.assertRaises(PermissionError):
            self.auth.execute("next", self.pop, self.world, d)
        self.assertEqual(self.world.tick, 0)

    def test_dead_executive_rejected(self):
        self.pop.individuals["boss"].alive = False
        with self.assertRaises(PermissionError):
            self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)

    def test_forged_or_mutated_decision_rejected(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, deepcopy(d))
        d.tally["P"] = 100
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d)

    def test_out_of_scope_order_and_consumption_rejected(self):
        with self.assertRaises(PermissionError):
            self.auth.submit("boss", self.pop, (Policy("P", (Order("B", "mine", 1),)),),
                             {"a": {"P": 1}, "b": {"P": 1}}, world=self.world)
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d, {"B": 0})

    def test_rejection_does_not_consume_approval(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        before = self.world.state()
        with self.assertRaises(Infeasible):
            self.auth.execute("boss", self.pop, self.world, d, {"A": 10000})
        self.assertEqual(self.world.state(), before)
        self.auth.execute("boss", self.pop, self.world, d)
        self.assertEqual(self.world.tick, 1)

    def test_world_tick_change_invalidates_approval(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        self.world.step([])
        before = self.world.state()
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d)
        self.assertEqual(self.world.state(), before)

    def test_foreign_world_rejected_even_when_identical(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        foreign = deepcopy(self.world)
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, foreign, d)
        foreign.ownership["A"] = "foreign owners"
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, foreign, d)
        self.assertEqual(foreign.tick, 0)

    def test_world_context_changes_require_new_approval(self):
        for field, replacement in (("ownership", {"A": "other"}),
                                   ("transit_food", 1), ("growth", 1)):
            with self.subTest(field=field):
                self.setUp()
                d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
                setattr(self.world, field, replacement)
                with self.assertRaises(PermissionError):
                    self.auth.approved_orders("boss", self.pop, self.world, d)
        self.setUp()
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        self.world.sites["A"].labor += 1
        with self.assertRaises(PermissionError):
            self.auth.approved_orders("boss", self.pop, self.world, d)

    def test_removed_executive_loses_command_and_stocks_preserved(self):
        before = deepcopy(self.world.sites)
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        votes = {p: {"boss": 0, "next": 1} for p in ("a", "b")}
        self.auth.replace_executive("a", self.pop, self.world, ("boss", "next"), votes)
        self.assertEqual(self.auth.controller, "next")
        self.assertEqual(self.world.control["A"], "next")
        self.assertEqual(self.world.sites, before)
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d)
        with self.assertRaises(PermissionError):
            self.auth.execute("next", self.pop, self.world, d)
        n = self.auth.submit("next", self.pop, self.menu, self.u, world=self.world)
        self.auth.execute("next", self.pop, self.world, n)

    def test_unenfranchised_petitioner_rejected(self):
        with self.assertRaises(PermissionError):
            self.auth.replace_executive("next", self.pop, self.world, ("boss", "next"), {})

    def test_dead_candidate_rejected(self):
        self.pop.individuals["next"].alive = False
        with self.assertRaises(ValueError):
            self.auth.replace_executive("a", self.pop, self.world, ("next",), {})

    def test_vacancy_requires_default_and_can_succeed(self):
        self.pop.individuals["boss"].alive = False
        u = {p: {"next": 1} for p in ("a", "b")}
        with self.assertRaises(ValueError):
            self.auth.replace_executive("a", self.pop, self.world, ("next",), u)
        self.auth.replace_executive("a", self.pop, self.world, ("next",), u, default_candidate="next")
        self.assertEqual(self.auth.controller, "next")

    def test_lifecycle_change_invalidates_approval(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        self.pop.individuals["b"].alive = False
        with self.assertRaises(PermissionError):
            self.auth.execute("boss", self.pop, self.world, d)

    def test_franchise_change_invalidates_approval(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        self.auth.constituents = (Constituent("a", True, 1), Constituent("b", True, 10))
        with self.assertRaises(PermissionError):
            self.auth.approved_orders("boss", self.pop, self.world, d)

    def test_batch_reservation_does_not_step(self):
        d = self.auth.submit("boss", self.pop, self.menu, self.u, world=self.world)
        orders = self.auth.approved_orders("boss", self.pop, self.world, d)
        self.assertEqual(self.world.tick, 0)
        self.world.step(list(orders))
        self.auth.acknowledge(d)
        self.assertEqual(self.world.tick, 1)
        with self.assertRaises(PermissionError):
            self.auth.approved_orders("boss", self.pop, self.world, d)


if __name__ == "__main__":
    unittest.main()
