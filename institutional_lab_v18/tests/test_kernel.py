import unittest
from copy import deepcopy
from institutional_lab.kernel import Stock, World, Order, Infeasible
from institutional_lab.experiments import initial_world, portfolio_experiment, verify_certificate, matched_policy_sweep


class KernelTests(unittest.TestCase):
    def test_initial_invariants(self):
        self.assertTrue(all(initial_world().check().values()))

    def test_mining_conserves(self):
        w = initial_world()
        w.step([Order("A", "mine", 10), Order("B", "mine", 10)])
        self.assertEqual(w.sites["A"].material, 10)
        self.assertTrue(w.check())

    def test_harvest_and_consumption(self):
        w = World({"A": Stock()})
        w.step([Order("A", "harvest", 10)], {"A": 7})
        self.assertEqual(w.sites["A"].food, 3)
        self.assertEqual(w.biological_outflows, 7)
        self.assertTrue(w.check())

    def test_reject_energy_atomic(self):
        w = initial_world()
        before = deepcopy(w.state())
        with self.assertRaises(Infeasible):
            w.step([Order("A", "mine", 20)])
        self.assertEqual(w.state(), before)

    def test_reject_double_spend(self):
        w = World({"A": Stock(ore=2)})
        before = w.state()
        with self.assertRaises(Infeasible):
            w.step([Order("A", "mine", 2), Order("A", "mine", 2)])
        self.assertEqual(w.state(), before)

    def test_cannot_construct_from_same_batch_mine(self):
        w = World({"A": Stock()})
        with self.assertRaises(Infeasible):
            w.step([Order("A", "mine", 2), Order("A", "build_plant", 1)])
        self.assertEqual(w.tick, 0)

    def test_construct_next_tick(self):
        w = World({"A": Stock()})
        w.step([Order("A", "mine", 2)])
        w.step([Order("A", "build_plant", 1)])
        self.assertEqual(w.sites["A"].plants, 1)
        self.assertTrue(w.check())

    def test_labor_includes_care_governance(self):
        w = World({"A": Stock(labor=10)})
        with self.assertRaises(Infeasible):
            w.step([Order("A", "mine", 5), Order("A", "care", 4), Order("A", "governance", 2)])

    def test_no_new_solar_same_tick(self):
        w = World({"A": Stock(material=20, solar=0)})
        with self.assertRaises(Infeasible):
            w.step([Order("A", "build_solar", 1)])

    def test_biofuel_uses_existing_food(self):
        w = World({"A": Stock(food=10, solar=0)})
        r = w.step([Order("A", "biofuel", 2), Order("A", "mine", 4)])
        self.assertEqual(r["energy"], {"solar": 0, "biofuel": 4, "used": 4, "curtailed": 0})
        self.assertTrue(w.check())

    def test_no_same_batch_harvest_biofuel(self):
        w = World({"A": Stock()})
        with self.assertRaises(Infeasible):
            w.step([Order("A", "harvest", 2), Order("A", "biofuel", 2)])

    def test_invalid_consumption_rolls_back(self):
        w = initial_world()
        before = w.state()
        with self.assertRaises(Infeasible):
            w.step([Order("A", "mine", 1)], {"A": 3})
        self.assertEqual(w.state(), before)

    def test_order_permutation(self):
        a, b = initial_world(), initial_world()
        orders = [Order("A", "mine", 10), Order("B", "mine", 10)]
        a.step(orders)
        b.step(list(reversed(orders)))
        self.assertEqual(a.state(), b.state())

    def test_exhausted_biomass_stays_zero(self):
        w = World({"A": Stock(biomass=0)})
        w.step([])
        self.assertEqual(w.sites["A"].biomass, 0)

    def test_spoilage_depreciation(self):
        w = World({"A": Stock(food=40, plants=20)})
        w.step([])
        self.assertEqual(w.sites["A"].food, 38)
        self.assertEqual(w.sites["A"].scrap, 2)
        self.assertTrue(w.check())

    def test_rights_do_not_change_physics(self):
        w = initial_world()
        stocks = deepcopy(w.sites)
        w.change_control("A", "new owner", "new controller")
        self.assertEqual(w.sites, stocks)

    def test_detect_tampered_minerals(self):
        w = initial_world()
        w.sites["A"].material += 1
        with self.assertRaises(AssertionError):
            w.check()

    def test_detect_tampered_biology(self):
        w = initial_world()
        w.sites["A"].food += 1
        with self.assertRaises(AssertionError):
            w.check()

    def test_reject_noninteger_and_negative(self):
        for bad in [-1, 0.5, True]:
            with self.assertRaises(ValueError):
                World({"A": Stock(ore=bad)})
            w = initial_world()
            with self.assertRaises(ValueError):
                w.step([Order("A", "mine", bad)])

    def test_record_distinct_event_fields(self):
        w = initial_world()
        w.step([Order("A", "mine", 1, actor="worker", beneficiary="investor", entitlement="contract")])
        e = w.events[0]
        self.assertEqual(e["physical_contribution"]["actor"], "worker")
        self.assertEqual(e["realized_allocation"]["beneficiary"], "investor")
        self.assertEqual(e["contractual_entitlement"], "contract")

    def test_deterministic_certificate(self):
        self.assertEqual(portfolio_experiment(23), portfolio_experiment(23))

    def test_replay_certificate(self):
        self.assertTrue(verify_certificate(portfolio_experiment()))

    def test_certificate_rejects_tamper(self):
        cert = portfolio_experiment()
        cert["cases"]["P"]["alice"] += 1
        with self.assertRaises(ValueError):
            verify_certificate(cert)

    def test_exact_counterexample(self):
        c = portfolio_experiment()
        self.assertEqual((c["cases"]["P"]["alice"], c["cases"]["Q"]["alice"]), (90, 84))
        self.assertEqual((c["cases"]["P"]["bob"], c["cases"]["Q"]["bob"]), (40, 48))
        self.assertTrue(c["opposed_preferences"])

    def test_matched_initial_conditions(self):
        rows = matched_policy_sweep(range(3))["rows"]
        for seed in range(3):
            self.assertEqual(len({r["initial_sha256"] for r in rows if r["seed"] == seed}), 1)

    def test_energy_conservation_many_ticks(self):
        for seed in range(20):
            w = initial_world(seed)
            for _ in range(10):
                r = w.step([Order("A", "mine", 1), Order("B", "harvest", 1)], {"B": 1})
                e = r["energy"]
                self.assertEqual(e["solar"] + e["biofuel"], e["used"] + e["curtailed"])
                self.assertTrue(w.check())


if __name__ == "__main__":
    unittest.main()

class InstitutionTests(unittest.TestCase):
    def test_genome_inheritance_not_identity(self):
        from institutional_lab.institutions import InstitutionalGenome, succeed
        genome = InstitutionalGenome()
        child = genome.inherit(a_quota=12, b_quota=4)
        self.assertEqual(genome.a_quota, 10)
        self.assertEqual(child.a_quota, 12)
        w = initial_world()
        physical = deepcopy(w.sites)
        transmitted = succeed(w, "A", "next executive", genome)
        self.assertEqual(w.sites, physical)
        self.assertEqual(transmitted, genome)
        self.assertEqual(w.control["A"], "next executive")

    def test_unmodeled_biology_not_zero(self):
        from institutional_lab.institutions import IndividualOutcomes
        self.assertIsNone(IndividualOutcomes().surviving_descendants)

    def test_optimized_python_still_checks(self):
        import subprocess, sys
        code = 'from institutional_lab.experiments import initial_world; w=initial_world(); w.sites["A"].material+=1; w.check()'
        r = subprocess.run([sys.executable, "-O", "-c", code], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("AccountingError", r.stderr)


class LedgerTests(unittest.TestCase):
    def test_certificate_claim_resolves(self):
        import json
        from pathlib import Path
        ledger = json.loads((Path(__file__).resolve().parents[1] / "docs" / "claims.json").read_text())
        self.assertIn(portfolio_experiment()["source_claim_id"], {claim["id"] for claim in ledger["claims"]})
