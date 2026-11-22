from dataclasses import replace
import unittest

from institutional_lab.household_boundary_ledger import commit, project, quote
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.settled_diversion_exit import SETUP


class HouseholdBoundaryLedgerTests(unittest.TestCase):
    def setUp(self):
        self.world = world = IntegratedSocietyWorld(seed=520, config=IntegratedConfig(**SETUP))
        world.step()
        self.guardian = g = world.executives[0]
        co, child = [p for p in world.living(group=0) if p.pid > g][:2]
        self.co, self.child = co.pid, child.pid
        # A controlled two-parent/child extension of one settled native state.
        child.age, child.parents = 1, (g, self.co)
        self.opening = project(world)
        self.out = quote(self.opening, event='exit-1', members=(g, self.child),
                         origin=0, destination=None)

    def leave(self):
        return commit(self.opening, self.opening, self.out, route_authorized=True)

    def come_back(self, outside, site):
        back = quote(outside, event='return-1', members=(self.guardian, self.child),
                     origin=None, destination=site)
        return commit(outside, outside, back, route_authorized=True)

    def test_roundtrip_reconciles_every_person_and_local_account(self):
        outside = self.leave()
        for site in (0, 2):
            final = self.come_back(outside, site)
            prior, middle, after = [{m.pid: m for m in x.members}
                                    for x in (self.opening, outside, final)]
            self.assertEqual(prior.keys(), middle.keys())
            self.assertEqual(prior.keys(), after.keys())
            for pid, before in prior.items():
                if pid not in self.out.members:
                    self.assertEqual((middle[pid], after[pid]), (before, before))
                    continue
                self.assertEqual((middle[pid].site, after[pid].site), (None, site))
                self.assertEqual((middle[pid].episode, after[pid].episode), ('exit-1', None))
                # Independently specified native fixture: adult funds both fees, child none.
                self.assertEqual(after[pid].food, before.food - (2 if pid == self.guardian else 0))
                self.assertEqual((after[pid].parents, after[pid].alive, after[pid].age),
                                 (before.parents, before.alive, before.age))
            self.assertEqual(after[self.child].parents, (self.guardian, self.co))
            self.assertEqual((after[self.co].site, self.opening.sink, outside.sink, final.sink),
                             (0, 0, 1, 2))
            held_slots = [s for s in outside.titles if s.beneficiary == self.guardian]
            self.assertTrue(any(s.issuer == 0 for s in held_slots))
            self.assertTrue(any(self.guardian in edge for edge in self.opening.bonds))
            for field in ('titles', 'bonds', 'localized_accounts'):
                self.assertEqual(getattr(self.opening, field), getattr(outside, field))
                self.assertEqual(getattr(self.opening, field), getattr(final, field))
            self.assertEqual(outside.offices, (None, *self.opening.offices[1:]))
            self.assertEqual(final.offices, outside.offices)
            self.assertEqual(project(self.world), self.opening)

    def test_no_child_separation_and_no_cross_episode_household_merger(self):
        g, child, co = self.guardian, self.child, self.co
        with self.assertRaisesRegex(ValueError, 'complete'):
            quote(self.opening, event='partial', members=(g,), origin=0, destination=None)
        with self.assertRaisesRegex(ValueError, 'guardian'):
            quote(self.opening, event='child', members=(child,), origin=0, destination=None)
        outside = self.leave()
        other = quote(outside, event='exit-2', members=(co,), origin=0, destination=None)
        both = commit(outside, outside, other, route_authorized=True)
        with self.assertRaisesRegex(ValueError, 'complete'):
            quote(both, event='partial', members=(g,), origin=None, destination=0)
        with self.assertRaisesRegex(ValueError, 'complete'):
            quote(both, event='merge', members=(co, child), origin=None, destination=0)
        final = self.come_back(both, 0)
        self.assertEqual(next(m.episode for m in final.members if m.pid == co), 'exit-2')

    def test_rejects_unauthorized_replayed_stale_and_forged_crossings(self):
        with self.assertRaisesRegex(ValueError, 'separate decision'):
            commit(self.opening, self.opening, self.out, route_authorized=False)
        outside = self.leave()
        moved_snapshot = replace(self.opening, members=tuple(
            replace(m, food=m.food+1) if m.pid == self.guardian else m for m in self.opening.members))
        with self.assertRaisesRegex(ValueError, 'stale'):
            commit(moved_snapshot, self.opening, self.out, route_authorized=True)
        with self.assertRaisesRegex(ValueError, 'stale'):
            commit(outside, self.opening, self.out, route_authorized=True)
        for charges in ((), ((self.co, 1),), ((self.guardian, True),)):
            with self.assertRaisesRegex(ValueError, 'does not match'):
                commit(self.opening, self.opening, replace(self.out, charges=charges),
                       route_authorized=True)
        returned = self.come_back(outside, 0)
        with self.assertRaisesRegex(ValueError, 'invalid boundary'):
            commit(returned, returned, self.out, route_authorized=True)

    def test_round_trip_can_be_insolvent_even_when_exit_works(self):
        g, c = self.out.members
        state = replace(self.opening, members=tuple(
            replace(m, food=3 if m.pid == c else 2) if m.pid in (g, c) else m
            for m in self.opening.members))
        outward = quote(state, event='exit', members=(g,c), origin=0, destination=None)
        self.assertEqual(outward.charges, ((c, 1),))
        outside = commit(state, state, outward, route_authorized=True)
        with self.assertRaisesRegex(ValueError, 'cannot fund'):
            quote(outside, event='return', members=(g,c), origin=None, destination=0)
