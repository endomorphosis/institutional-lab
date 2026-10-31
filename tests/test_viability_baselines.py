import unittest
from copy import deepcopy
from institutional_lab.viability_baselines import food_demand,budget_margin,profiles,viability_gate,select_profiles,snapshot

class ViabilityTests(unittest.TestCase):
    def history(self):
        a=dict(tick=48,population=16,adults=8,matured=6,adult_deaths=2,biomass=[25,25],group_populations=[8,8],growth=0,harvest=0,group_growth=[0,0],group_harvest=[0,0],inventory=150,food_inventory=100,total_food_inventory=100,food_by_society=[50,50,0],site_populations=[8,8,0],founder_survivors=0)
        b=dict(tick=60,population=16,adults=8,matured=10,adult_deaths=5,biomass=[30,30],group_populations=[8,8],growth=100,harvest=90,group_growth=[50,50],group_harvest=[45,45],inventory=160,food_inventory=100,total_food_inventory=100,food_by_society=[50,50,0],site_populations=[8,8,0],founder_survivors=0)
        c=dict(tick=72,population=12,adults=6,matured=14,adult_deaths=9,biomass=[25,25],group_populations=[6,6],growth=200,harvest=200,group_growth=[100,100],group_harvest=[100,100],inventory=150,food_inventory=100,total_food_inventory=100,food_by_society=[50,50,0],site_populations=[6,6,0],founder_survivors=0)
        return [a,b,c]
    def test_food_transfers_not_double_counted(self):self.assertEqual(food_demand(6,6,3,0),24)
    def test_constrained_founder_full_feed_budget_deficit(self):self.assertEqual(budget_margin(20,6,6,3,0),-4)
    def test_imports_explicit(self):self.assertEqual(budget_margin(20,6,6,3,0,net_imports=4),0)
    def test_birth_sink_separate(self):self.assertEqual(food_demand(6,6,3,1),28)
    def test_input_validation(self):
        for x in (-1,True,1.5):
            with self.assertRaises(ValueError):food_demand(x,0,0,0)
    def test_fixed_profile_order(self):
        p=profiles();self.assertEqual(len(p),8);self.assertEqual(p[0]['profile_id'],'full_bond1_age12');self.assertEqual(p[3]['profile_id'],'full_bond0_age24');self.assertTrue(all(x['overrides']['initial_minerals']==0 for x in p))
    def test_exact_gate_boundaries(self):self.assertTrue(viability_gate(self.history())['passed'])
    def test_population_retention_boundary(self):
        h=self.history();h[-1]['population']=11;h[-1]['group_populations']=[5,6];h[-1]['site_populations']=[5,6,0];self.assertIn('population_retention',viability_gate(h)['failure_reasons'])
    def test_growth_boundary(self):
        h=self.history();h[-1]['growth']=199;h[-1]['group_growth']=[99,100];self.assertIn('occupied_resource_nondepletion',viability_gate(h)['failure_reasons'])
    def test_no_maturation_is_not_replacement(self):
        h=self.history();h[-1]['matured']=h[-2]['matured'];h[-1]['adult_deaths']=h[-2]['adult_deaths'];self.assertFalse(viability_gate(h)['passed'])
    def test_unoccupied_zero_stock_allowed(self):
        h=self.history();h[-1]['biomass'][0]=0;h[-1]['group_populations']=[0,12];self.assertTrue(viability_gate(h)['passed'])
    def test_occupied_zero_stock_fails(self):
        h=self.history();h[-1]['biomass'][0]=0;self.assertFalse(viability_gate(h)['passed'])
    def test_food_drawdown_fails(self):
        h=self.history();h[-1]['food_inventory']=99;h[-1]['food_by_society']=[49,50,0]
        self.assertIn('occupied_food_nondepletion',viability_gate(h)['failure_reasons'])
    def test_empty_society_food_cannot_mask_occupied_drawdown(self):
        h=self.history();h[-1]['food_inventory']=199;h[-1]['total_food_inventory']=199;h[-1]['food_by_society']=[49,50,100]
        self.assertIn('occupied_food_nondepletion',viability_gate(h)['failure_reasons'])
    def test_total_food_drawdown_cannot_hide_in_escrow_release(self):
        h=self.history();h[0]['total_food_inventory']=120;h[1]['total_food_inventory']=110
        result=viability_gate(h)
        self.assertTrue(result['checks']['occupied_food_nondepletion'])
        self.assertIn('global_total_food_nondepletion',result['failure_reasons'])
        self.assertEqual(result['metrics']['global_total_food_change_24'],-20)
    def test_total_food_cannot_be_less_than_available(self):
        h=self.history();h[-1]['total_food_inventory']=99
        with self.assertRaises(ValueError):viability_gate(h)
    def test_missing_or_duplicate_window_rejected(self):
        for h in ([self.history()[-1]],self.history()+[self.history()[-1]]):
            with self.assertRaises(ValueError):viability_gate(h)
    def test_invalid_census_or_boolean_rejected(self):
        for key,value in (('population',True),('adults',13),('group_populations',[1,1])):
            h=self.history();h[-1][key]=value
            with self.assertRaises(ValueError):viability_gate(h)
    def rows(self):
        return [dict(environment=e,profile_id=p['profile_id'],resident=r,seed=s,gate={'passed':False}) for e in ('abundant','constrained','scarce') for p in profiles() for r in ('00','01','10','11') for s in (100,101,102,103)]
    def test_none_is_retained(self):self.assertEqual(select_profiles(self.rows())['selected'],dict(abundant=None,constrained=None,scarce=None))
    def test_first_eligible_not_highest_score(self):
        rows=self.rows()
        for r in rows:
            if r['environment']=='abundant' and r['resident']=='10' and r['profile_id'] in ('full_bond1_age24','full_bond0_age12'):
                r['gate']['passed']=r['seed']!=103 or r['profile_id']=='full_bond0_age12'
        self.assertEqual(select_profiles(rows)['selected']['abundant'],'full_bond1_age24')
    def test_grid_validation(self):
        for rows in (self.rows()[:-1],self.rows()+[self.rows()[0]]):
            with self.assertRaises(ValueError):select_profiles(rows)
    def test_snapshot_is_readonly(self):
        from institutional_lab.reproductive_ecology import ReproductiveWorld
        w=ReproductiveWorld();before=w.report();s=snapshot(w);self.assertEqual(before,w.report());self.assertEqual(s['population'],36);self.assertEqual(s['founder_survivors'],36)

if __name__=='__main__':unittest.main()
