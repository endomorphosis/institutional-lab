from dataclasses import replace
from fractions import Fraction
import unittest

from empirical.succession.deposition import RecordedEnd, Reign, describe_candidate
from empirical.succession.observer import (
    ControlSpell, ExitEvidence, ObservedExecutiveWorld, Opening, control_spells,
)
from validation.v17_mechanisms.common_fixture import make_world


def observed(**kwargs):
    return make_world(world_class=ObservedExecutiveWorld, **kwargs)[0]


def actions(w, divert=False):
    w.set_actions([dict(rebate=0, divert=(i == 0 and divert)) for i in range(3)])


class ExecutiveObserverTests(unittest.TestCase):
    def test_paired_engine_parity_and_funded_actual_turnover(self):
        ordinary, _ = make_world()
        instrumented = observed()
        previous = instrumented.executives[0]
        for world in (ordinary, instrumented):
            actions(world, True)
            world.step()
        at_stop = next(s for s in instrumented.executive_control_spells() if s.group == 0)
        self.assertEqual(at_stop.candidate(), Reign(2, RecordedEnd.RIGHT_CENSORED))
        self.assertEqual(instrumented.pending_removals[0]["pid"], previous)
        for world in (ordinary, instrumented):
            actions(world)
            world.step()
        self.assertEqual(ordinary.report(), instrumented.report())
        opening = next(o for o in instrumented.executive_openings()
                       if (o.effective_tick, o.group) == (2, 0))
        self.assertEqual(opening.previous, previous)
        self.assertEqual(opening.due_target, previous)
        self.assertNotEqual(opening.current, previous)
        records = [s for s in instrumented.executive_control_spells() if s.group == 0]
        self.assertEqual([s.candidate() for s in records], [
            Reign(3, RecordedEnd.DEPOSITION), Reign(1, RecordedEnd.RIGHT_CENSORED)])
        self.assertEqual(describe_candidate([s.candidate() for s in records], horizon=3)
                         ["recorded_deposition_by_horizon_share"], Fraction(1, 2))
        self.assertEqual(describe_candidate([s.candidate() for s in records], horizon=2)
                         ["recorded_deposition_by_horizon_share"], 0)

    def test_observed_departure_or_death_precedes_stale_due_label(self):
        # Inject only the incumbent's state at an opening. These are controlled
        # observation fixtures, not a natural mortality or mobility experiment.
        for change, reason in (({"alive": False}, ExitEvidence.DEATH),
                               ({"group": 1}, ExitEvidence.DEPARTURE)):
            w = observed()
            actions(w, True)
            w.step()
            old = w.executives[0]
            for key, value in change.items():
                setattr(w.people[old], key, value)
            w._apply_executive_transitions(2)
            row = next(o for o in w.executive_openings() if (o.effective_tick, o.group) == (2, 0))
            self.assertEqual(row.due_target, old)
            self.assertEqual(row.exit_evidence(), reason)
            records = control_spells(w.executive_openings(), completed_steps=2)
            spell = next(s for s in records if (s.group, s.executive) == (0, old))
            self.assertEqual(spell.candidate(), Reign(3, RecordedEnd.NON_DEPOSITION))

    def test_empty_office_and_zero_time_are_not_exposure(self):
        w = observed()
        previous = w.executives[0]
        self.assertTrue(all(s.candidate() is None for s in w.executive_control_spells()))
        w._eligible = lambda p: p.pid == previous
        w.pending_removals[0] = dict(pid=previous, effective_tick=1)
        w._apply_executive_transitions(1)
        records = control_spells(w.executive_openings(), completed_steps=1)
        records = [s for s in records if s.group == 0]
        self.assertEqual(records, [ControlSpell(0, previous, 0, 1, ExitEvidence.FUNDED_REMOVAL)])
        self.assertEqual(records[0].candidate(), Reign(1, RecordedEnd.DEPOSITION))
        self.assertIsNone(w.executives[0])
        self.assertIsNone(Opening(1, 0, None, None, None, None, None).exit_evidence())

    def test_reject_incomplete_forged_continuity_and_unsupported_ends(self):
        w = observed()
        w.step()
        openings = w.executive_openings()
        with self.assertRaisesRegex(ValueError, "opening grid"):
            control_spells(openings[:-1], completed_steps=1)
        with self.assertRaisesRegex(ValueError, "continuity"):
            control_spells((*openings[:3], replace(openings[3], previous=None), *openings[4:]),
                           completed_steps=1)
        ambiguous = Opening(2, 0, 1, 2, True, 0, 3)
        self.assertEqual(ambiguous.exit_evidence(), ExitEvidence.UNCLASSIFIED)
        with self.assertRaisesRegex(ValueError, "unsupported terminal"):
            ControlSpell(0, 1, 0, 1, ambiguous.exit_evidence()).candidate()
