"""Bounded engineering controls, not a fresh outcome panel."""

from dataclasses import replace
from fractions import Fraction
from unittest.mock import patch
import unittest

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.migration_admission_ceiling import AdmissionCeilingWorld
from institutional_lab.migration_destination_admission import DestinationAdmissionWorld
from institutional_lab.paired_exit_assay import _rng_states


def settings(**overrides):
    values = dict(SETTINGS, group_capacity=16, exit_enabled=False, horizon=2,
                  maximum_age=100, fertility_probability_low=0., fertility_probability_high=0.,
                  conflict_enabled=False, resistance_enabled=False,
                  distribution_cash_limit=0, private_tax_per_adult=4)
    values.update(overrides)
    return IntegratedConfig(**values)


def world(vector, **kwargs):
    return DestinationAdmissionWorld(seed=0, config=settings(**kwargs),
                                     destination_admission_ceilings=vector)


class DestinationAdmissionTest(unittest.TestCase):
    def test_validation_and_immutable_snapshot(self):
        for bad in (True, "", {}, (1, 2), (1, 2, 3, 4), (False, 1, None), (17, 1, None), (-1, 1, None),
                    (1., 1, None), ("1", 1, None)):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "destination admission"):
                world(bad)
        source = [None, 10, 11]
        w = world(source)
        source[1] = 0
        self.assertEqual(w.destination_admission_ceilings, (None, 10, 11))
        with self.assertRaises(ValueError):
            w.effective_destination_admission_ceiling(True)
        self.assertEqual(w.report()["migration_destination_admission_capacity"], {
            "site_order": [0, 1, 2], "configured_ceilings": [None, 10, 11],
            "physical_capacity": 16, "effective_ceilings": [16, 10, 11],
        })

    def test_unset_exact_legacy_parity(self):
        native = IntegratedSocietyWorld(seed=0, config=settings(exit_enabled=True))
        left, right = world(None, exit_enabled=True), world([None, None, None], exit_enabled=True)
        for w in (native, left, right):
            w.step()
            w.check()
        self.assertEqual(left.report(), native.report())
        self.assertEqual(right.report(), native.report())
        self.assertEqual(_rng_states(left), _rng_states(native))
        self.assertEqual(_rng_states(right), _rng_states(native))

    def test_uniform_matches_scalar_native_trajectory(self):
        scalar = AdmissionCeilingWorld(seed=0, config=settings(exit_enabled=True),
                                       migration_admission_ceiling=10)
        vector = world([10, 10, 10], exit_enabled=True)
        for w in (scalar, vector):
            w.step()
            w.check()
        self.assertEqual(scalar.mechanism_events, vector.mechanism_events)
        self.assertEqual(scalar.observations, vector.observations)
        self.assertEqual(scalar._accounts(), vector._accounts())
        self.assertEqual(_rng_states(scalar), _rng_states(vector))
        self.assertNotEqual(scalar.initial_integrated_state_hash, vector.initial_integrated_state_hash)
        self.assertTrue(any(e.get("reason") == "admission:policy_capacity" for e in vector.mechanism_events))

    def test_site_assignment_changes_feasible_route_at_fixed_sum(self):
        left, right = world((16, 10, 11)), world((16, 11, 10))
        self.assertNotEqual(left.initial_integrated_state_hash, right.initial_integrated_state_hash)
        self.assertEqual(left.initial_integrated_state_hash, world([16, 10, 11]).initial_integrated_state_hash)
        self.assertNotEqual(world((16, None, 11)).initial_integrated_state_hash,
                            world((16, 16, 11)).initial_integrated_state_hash)
        for w in (left, right):
            w.step()
            self.assertEqual([len(w.living(group=i)) for i in range(3)], [10, 10, 10])
        home = next(h for h in left.households(0) if len(h) == 1)
        for w, blocked in ((left, 1), (right, 2)):
            other = 3 - blocked
            before = (w._accounts(), _rng_states(w), len(w.mechanism_events))
            veto = w.admission_quote(home, blocked)
            self.assertEqual((veto["reason"], veto["occupied"], veto["incoming"],
                              veto["physical_capacity"], veto["admission_ceiling"]),
                             ("policy_capacity", 10, 1, 16, 10))
            self.assertTrue(w.admission_quote(home, other)["accepted"])
            self.assertEqual((w._accounts(), _rng_states(w), len(w.mechanism_events)), before)

    def test_native_denial_precedes_policy(self):
        w = world((16, 0, None))
        w.step()
        self.assertEqual(len(w.living(group=1)), 10)  # A zero entry never evicts residents.
        home = next(h for h in w.households(0) if len(h) == 1)
        self.assertEqual(w.admission_quote(home, True)["reason"], "invalid_destination")
        self.assertEqual(w.admission_quote(home, 1, [])["reason"], "invalid_payment_quote")
        w.config = w.mechanism_config = replace(w.config, group_capacity=10)
        self.assertEqual(w.admission_quote(home, 1)["reason"], "capacity")
        self.assertEqual(w.effective_destination_admission_ceiling(2), 10)

    def test_first_choice_veto_can_leave_native_second_choice(self):
        w = world((16, 10, 11))
        w.step()
        w.config = w.mechanism_config = replace(w.config, exit_enabled=True)
        home = next(h for h in w.households(0) if len(h) == 1)
        w._migration_snapshot_tick = w.tick
        w._migration_household_snapshot = {0: (home,), 1: (), 2: ()}
        before = _rng_states(w)
        with patch.object(w, "migration_score", side_effect=lambda dest, cls: {"score": Fraction((0, 2, 1)[dest])}):
            first, second = w._migration_phase()
        self.assertEqual((first["destination"], first["reason"]), (1, "admission:policy_capacity"))
        self.assertEqual((second["destination"], second["accepted"], second["food_cost"]), (2, True, 1))
        self.assertEqual(w.people[home[0]].group, 2)
        self.assertEqual(w.outflows["migration"], 1)
        self.assertEqual(_rng_states(w), before)
        w.check()
