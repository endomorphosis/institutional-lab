"""Small software controls for the admission-only policy, not a scientific panel."""

from dataclasses import replace
import unittest

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.migration_admission_ceiling import AdmissionCeilingWorld
from institutional_lab.paired_exit_assay import _rng_states


def control(cap, *, exit_enabled=False):
    config = IntegratedConfig(**dict(
        SETTINGS, group_capacity=16, exit_enabled=exit_enabled, horizon=2,
        maximum_age=100, fertility_probability_low=0., fertility_probability_high=0.,
        conflict_enabled=False, resistance_enabled=False,
        distribution_cash_limit=0, private_tax_per_adult=4,
    ))
    return AdmissionCeilingWorld(seed=0, config=config, migration_admission_ceiling=cap)


class IntegratedAdmissionCeilingTest(unittest.TestCase):
    def test_constructor_rejects_invalid_limits(self):
        for cap in (True, -1, 17, 10.0, "10"):
            with self.subTest(cap=cap), self.assertRaisesRegex(ValueError, "migration admission"):
                control(cap)

    def test_one_slot_is_separate_from_physical_capacity_and_cost(self):
        tight, wide = control(10), control(11)
        for w in (tight, wide):
            w.step()
            w.config = w.mechanism_config = replace(w.config, exit_enabled=True)
        household = next(h for h in tight.households(0) if len(h) == 1)
        for w in (tight, wide):
            self.assertEqual(len(w.living(group=1)), 10)
            self.assertEqual(w.config.group_capacity, 16)
        initial_tight, initial_wide = tight._accounts(), wide._accounts()
        self.assertEqual(initial_tight, initial_wide)
        states_before = (_rng_states(tight), _rng_states(wide))
        self.assertEqual(states_before[0], states_before[1])
        rejected = tight.apply_migration(household, 1, require_advantage=False)
        self.assertEqual(rejected["reason"], "admission:policy_capacity")
        self.assertEqual(tight._accounts(), initial_tight)
        self.assertEqual(tight.people[household[0]].group, 0)
        committed = wide.apply_migration(household, 1, require_advantage=False)
        self.assertTrue(committed["accepted"])
        self.assertEqual(committed["food_cost"], 1)
        self.assertEqual(len(wide.living(group=1)), 11)
        self.assertEqual(wide.outflows["migration"], 1)
        self.assertEqual((_rng_states(tight), _rng_states(wide)), states_before)
        for w in (tight, wide):
            w.check()

    def test_cap_is_not_a_population_invariant(self):
        baseline, zero = control(None), control(0)
        self.assertNotEqual(baseline.initial_integrated_state_hash, zero.initial_integrated_state_hash)
        for _ in range(2):
            for w in (baseline, zero):
                w.step()
                w.check()
            self.assertEqual(baseline._accounts(), zero._accounts())
            self.assertEqual(baseline.observations, zero.observations)
            self.assertEqual(baseline.mechanism_events, zero.mechanism_events)
            self.assertEqual(_rng_states(baseline), _rng_states(zero))
        self.assertTrue(zero.living(group=1))  # No eviction above the admission ceiling.
        self.assertNotIn("migration_admission_capacity", baseline.report())
        self.assertEqual(zero.report()["migration_admission_capacity"], dict(
            configured_ceiling=0, physical_capacity=16, effective_ceiling=0))

    def test_explicit_physical_ceiling_matches_unset_quote(self):
        left, right = control(None), control(16)
        for w in (left, right):
            w.step()
        home = next(h for h in left.households(0) if len(h) == 1)
        self.assertEqual(left.admission_quote(home, 1), right.admission_quote(home, 1))
        self.assertEqual(right.effective_migration_admission_ceiling, 16)
        legacy = IntegratedSocietyWorld(seed=0, config=left.config)
        legacy.step()
        self.assertEqual(left.report(), legacy.report())
        self.assertNotEqual(left.initial_integrated_state_hash, right.initial_integrated_state_hash)

    def test_ordinary_migration_phase_uses_same_veto(self):
        config = IntegratedConfig(**dict(
            SETTINGS, group_capacity=32, exit_enabled=True, horizon=2,
            conflict_enabled=False, resistance_enabled=False, status_threshold=100,
        ))
        legacy = IntegratedSocietyWorld(seed=0, config=config)
        veto = AdmissionCeilingWorld(seed=0, config=config, migration_admission_ceiling=0)
        for w in (legacy, veto):
            w.step()
            w.check()
        self.assertTrue(any(e["event"] == "migration_committed" for e in legacy.mechanism_events))
        self.assertFalse(any(e["event"] == "migration_committed" for e in veto.mechanism_events))
        rejected = [e for e in veto.mechanism_events if e.get("reason") == "admission:policy_capacity"]
        self.assertTrue(rejected)
        self.assertTrue(all(e["admission"]["admission_ceiling"] == 0 for e in rejected))
        self.assertEqual(legacy.config, veto.config)
        self.assertEqual(_rng_states(legacy), _rng_states(veto))

    def test_current_physical_limit_still_binds(self):
        w = control(16)
        w.step()
        w.config = w.mechanism_config = replace(w.config, group_capacity=10)
        home = next(h for h in w.households(0) if len(h) == 1)
        outcome = w.admission_quote(home, 1)
        self.assertEqual(outcome["reason"], "capacity")
        self.assertEqual(w.effective_migration_admission_ceiling, 10)
        self.assertNotIn("admission_ceiling", outcome)  # Original denial retains precedence.
        w.check()
