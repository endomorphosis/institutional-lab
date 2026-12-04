from copy import deepcopy
from hashlib import sha256
import json
import os
import subprocess
import sys
import unittest

from validation.regime_admission_exit_prospective import protocol as plan


def opening(design, key):
    env, _, placement, policy, gate = key
    return dict(
        config=dict(design["fixed_settings"], horizon=design["ticks"], environment=env,
                    exit_enabled=gate, group_capacity=36, unassigned_mark="fixed"),
        configured_admission_ceiling=policy,
        sites=[{"regime": role, "initial_regime": role, "bank": i}
               for i, role in enumerate(placement)],
        people=[{"pid": 4, "group": 1}],
        groups=[{"society": i} for i in range(3)],
        office=[1, 2, 3], claims=[], politics=[], resources=[], rng=[], trait_hashes=[],
    )


class AdmissionExitFreezeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design = plan.load_design()
        cls.keys = plan.world_keys(cls.design)

    def test_plan_exact_and_prior_seed_disjoint(self):
        old = {s for row in self.design["checked_reference_seeds"].values() for s in row}
        self.assertEqual(len(old), 24)
        self.assertTrue(old.isdisjoint(self.design["seeds"]))
        self.assertEqual(len(set(self.keys)), 192)
        counts = {k[:2]: 0 for k in self.keys}
        for env, seed, *_ in self.keys:
            counts[env, seed] += 1
        self.assertEqual(sorted(counts.values()), [24] * 8)
        self.assertEqual(sha256(plan.DESIGN.read_bytes()).hexdigest(), plan.DESIGN_SHA256)

    def test_preflight_bytes_and_contains_no_engine_import(self):
        self.assertEqual(json.loads(plan.PREFLIGHT.read_bytes()), plan.preflight())
        code = """
import sys
from validation.regime_admission_exit_prospective import protocol
assert protocol.preflight()["planned_worlds"] == 192
assert not any(n == "institutional_lab" or n.startswith("institutional_lab.") for n in sys.modules)
"""
        subprocess.run([sys.executable, "-c", code], cwd=plan.prior.ROOT,
                       check=True, env=dict(os.environ, PYTHONPATH=str(plan.prior.ROOT)))

    def test_only_declared_arm_fields_are_normalized(self):
        block = self.keys[:24]
        hashes = {plan.opening_digest(opening(self.design, key), key, self.design) for key in block}
        self.assertEqual(len(hashes), 1)
        ref = block[0]
        original = opening(self.design, ref)
        for field, key, new in [("sites", "bank", 999), ("config", "unassigned_mark", "changed")]:
            altered = deepcopy(original)
            entry = altered[field][0] if field == "sites" else altered[field]
            entry[key] = new
            self.assertNotIn(plan.opening_digest(altered, ref, self.design), hashes)

    def test_fixed_physical_budget_and_arm_metadata_fails_closed(self):
        ref = self.keys[0]
        original = opening(self.design, ref)
        for config_change in (
            dict(group_capacity=32), dict(group_capacity=36.0), dict(exit_enabled=0),
            dict(conflict_enabled=True), dict(founders_per_group=11),
        ):
            changed = deepcopy(original)
            changed["config"].update(config_change)
            with self.assertRaises(ValueError):
                plan.opening_digest(changed, ref, self.design)
        for altered in (dict(original, configured_admission_ceiling=36),
                        dict(original, undeclared=0)):
            with self.assertRaises(ValueError):
                plan.opening_digest(altered, ref, self.design)

    def test_labels_must_match_plan_before_omission(self):
        ref = self.keys[0]
        world = opening(self.design, ref)
        world["sites"][0]["initial_regime"] = "invalid"
        with self.assertRaisesRegex(ValueError, "site rules"):
            plan.opening_digest(world, ref, self.design)
        env, seed, place, cap, _ = ref
        with self.assertRaisesRegex(ValueError, "frozen plan"):
            plan.opening_digest(opening(self.design, ref), (env, seed, place, cap, 0), self.design)
