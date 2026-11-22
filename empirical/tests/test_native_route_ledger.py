from pathlib import Path
import unittest
from validation.native_route_ledger.assay import crossing_edges, evaluate, render
from validation.native_route_ledger.independent_review import review


class NativeRouteLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def test_full_reproduction(self):
        path = Path(__file__).parents[2]/'validation/native_route_ledger/report.json'
        self.assertEqual(render(self.result)+'\n', path.read_text())
        review()

    def test_roles_are_not_identical_to_residence(self):
        result = self.result['summary']
        self.assertEqual(result['households'], 504)
        self.assertEqual(result['movement_fee'], 504)
        self.assertEqual(result['phase_windows'], 112)
        self.assertEqual(result['migration_windows_with_office_changes'], 83)
        self.assertEqual(result['nonresident_mover_claim_slot_observations'], 206)

    def test_edges_require_two_living_endpoints(self):
        people = {0: (0,3,True,4,()), 1: (1,3,True,4,()), 2: (1,3,False,0,())}
        self.assertEqual(crossing_edges([(0,1),(0,2),(1,2)], people), [[0,1]])

    def test_scripted_parent_and_child_cross_and_other_parent_stays(self):
        from dataclasses import replace
        from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
        from institutional_lab.settled_diversion_exit import SETUP
        from validation.native_route_ledger.assay import snapshot

        w = IntegratedSocietyWorld(seed=520, config=IntegratedConfig(**SETUP))
        w.step()
        guardian, child, other_parent = w.living(group=0)[:3]
        child.age = 1
        child.parents = (guardian.pid, other_parent.pid)
        w.config = replace(w.config, exit_enabled=True)
        w.mechanism_config = w.config
        before = snapshot(w)
        result = w.apply_migration((guardian.pid, child.pid), 1, require_advantage=False)
        after = snapshot(w)
        self.assertTrue(result['accepted'])
        self.assertEqual(result['payment_sources'], [(guardian.pid, 1)])
        self.assertEqual(after['sink'], before['sink']+1)
        self.assertEqual(after['stable'], before['stable'])
        self.assertEqual((guardian.group, child.group, other_parent.group), (1,1,0))
        self.assertEqual(child.parents, (guardian.pid, other_parent.pid))
        self.assertEqual(crossing_edges([(child.pid, p) for p in child.parents],
                                        after['people']), [[child.pid, other_parent.pid]])
