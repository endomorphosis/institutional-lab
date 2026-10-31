"""One frozen actual-adapter feasibility fixture, not a parameter search."""
import unittest
import copy
import hashlib
import json
from validation.v14_controls.coupled_control import make_world, controller, run_case

class CoupledPopulationControlTests(unittest.TestCase):
    def test_initial_inventory_and_nonempty_real_parent_assignments(self):
        w,initial=make_world(1,2)
        self.assertEqual(w.inventory(),w.initial_inventory)
        self.assertEqual([g['biomass'] for g in w.groups],[400]*3)
        self.assertEqual([sorted(p.age for p in w.living(group=i)) for i in range(3)],[list(range(24))]*3)
        plan=controller(w)
        self.assertEqual(len(plan.care),12)
        snapshot=copy.deepcopy(initial)
        w.step()
        self.assertEqual(initial,snapshot)
        for assignment in plan.care:
            self.assertTrue(assignment.children)
            for pid in assignment.children:self.assertIn(assignment.caregiver,w.people[pid].parents)
        self.assertEqual(len({a.caregiver for a in plan.care}),12)
        self.assertFalse({a.caregiver for a in plan.care}&{pid for s in plan.sites for pid in s.workers})

    def test_actual_ordinary_births_and_paid_industry_complete_bounded_control(self):
        result=run_case(1,2);s=result['summary']
        self.assertEqual((s['ticks'],s['population'],s['births'],s['deaths']),(120,72,360,360))
        self.assertEqual([g['biomass'] for g in result['initial']['groups']],[400]*3)
        self.assertEqual(result['initial_hash'],hashlib.sha256(json.dumps(result['initial'],sort_keys=True).encode()).hexdigest())
        self.assertEqual(s['committed_site_plans'],360)
        self.assertEqual(s['plan_rejections'],{})
        self.assertEqual(s['born_positive_harvest'],345)
        self.assertEqual(s['born_reproduced'],292)
        for row in result['rows']:
            self.assertEqual(row['population'],72)
            self.assertEqual(row['births'],row['deaths'])
            reserved=set()
            for site in result['control_plans'][row['tick']-1]['sites']:
                reserved.update(map(int,site['care']))
                reserved.update(site['industry'])
            self.assertFalse(reserved & set(row['harvest_workers']))
            for resource in row['resources']:
                self.assertEqual(resource['material']['balance'],'0')
                self.assertEqual(resource['stocks']['virgin'],'0')
        self.assertNotIn('report_error',result['final_report'])
        self.assertIn('lineage_ancestry_boundary',result['final_report'])
        self.assertIn('lineage_success',result['final_report'])

    def test_negative_energy_is_resource_rejection_not_forced_death(self):
        w,_=make_world(1,1);w.step();w.check()
        rejected=[e for e in w.circular_events if e['event']=='plan_rejected']
        self.assertEqual(rejected[0]['reason'],'energy')
        self.assertFalse(w.circular_reserved)
        self.assertEqual(w.outflows['circular_process'],0)
        self.assertEqual(len(w.living()),72)
        self.assertTrue(all(s.refined==1 and s.scrap==1 for s in w.resource_states))

if __name__=='__main__':unittest.main()
