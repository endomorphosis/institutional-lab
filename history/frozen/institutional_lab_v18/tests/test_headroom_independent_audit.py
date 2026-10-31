"""Independent neutral-planner budgets; seed0 development, never a holdout."""
import unittest
from fractions import Fraction as F
from validation.v16_headroom.common_fixture import make_world

class IndependentHeadroomBudgetAudit(unittest.TestCase):
    def test_actual_first_tick_schedules_match_declared_conditional_budgets(self):
        cases=[({},13,20,72,59,4,3),
               ({'governance_workers':0,'governance_food':0},14,20,76,62,4,8),
               ({'service':3},13,12,64,51,F(16,5),-5),
               ({'energy':3},13,10,62,49,3,-7),
               ({'governance_workers':3},11,20,64,53,4,-3),
               ({'governance_food':6},13,20,72,59,4,-1)]
        for settings,h,q,gross,net,energy,margin in cases:
            with self.subTest(settings=settings):
                w,_=make_world(seed=0,**settings)
                initial_inventory=w.inventory();w.step();w.check()
                self.assertEqual(w.inventory()+sum(w.outflows.values()),initial_inventory+w.growth_total)
                self.assertEqual(w.outflows['maintenance'],144)
                for gi in range(3):
                    events=[e for e in w.reproductive_events if e.get('group')==gi]
                    harvest=[e for e in events if e['event']=='harvest']
                    self.assertEqual(len(harvest),h)
                    self.assertEqual(sum(e['amount'] for e in harvest),gross)
                    self.assertEqual(sum(e['amount']-min(1,e['amount']) for e in harvest),net)
                    self.assertEqual(len([e for e in events if e['event']=='birth']),1)
                    allocations=[e for e in w.circular_events if e['event']=='service_allocation' and e['group']==gi]
                    self.assertEqual(sum(e['paid'] for e in allocations),q)
                    self.assertEqual(sum(e['allocated'] for e in allocations),q)
                    self.assertEqual(w.resource_states[gi].cumulative_used,energy)
                    self.assertEqual(sum(p.food for p in w.people.values() if p.group==gi)+w.societies[gi]['bank']-188,margin)
                    plan=w.control_plans[-1]['sites'][gi]
                    named=list(map(int,plan['care']))+plan['governance']+plan['selected']['workers']
                    self.assertEqual(len(named),len(set(named)))
                    self.assertFalse(set(named)&{e['pid'] for e in harvest})
    def test_unfunded_target_remains_explicit_not_a_paid_service(self):
        for settings,reason in (({'governance_food':1000},'governance_food_shortfall'),
                                ({'governance_workers':30},'governance_labor_shortfall')):
            with self.subTest(settings=settings):
                w,_=make_world(seed=0,**settings);w.step();w.check()
                self.assertEqual(w.governance_assignments,())
                self.assertEqual(w.outflows['governance_activity'],0)
                self.assertFalse(any(e['event']=='governance_committed' for e in w.circular_events))
                self.assertTrue(all(s['governance_omission']==reason for s in w.control_plans[-1]['sites']))
                self.assertEqual(len(w.circular_care),12)
    def test_subset_planner_does_not_spend_same_tick_recycling_output(self):
        w,_=make_world(seed=0)
        # Explicit negative initialization: relocate existing refined mass into
        # inaccessible, preserving mass6. No people/food/resources are injected.
        for state in w.resource_states:
            state.inaccessible+=state.refined;state.refined=F(0)
        w.check();w.step();w.check()
        for state,site in zip(w.resource_states,w.control_plans[-1]['sites']):
            self.assertEqual(site['selected']['candidate'],'recycle')
            self.assertTrue(site['unmet_replacement'])
            self.assertNotIn('build',{o['operation'] for o in site['selected']['operations']})
            self.assertEqual(state.refined,1)
            self.assertEqual(len(state.equipment),3)
            self.assertEqual(state.initial_mass,6)
        self.assertEqual(w.outflows['circular_process'],0)
        self.assertEqual(w.outflows['governance_activity'],6)

if __name__=='__main__':unittest.main()
