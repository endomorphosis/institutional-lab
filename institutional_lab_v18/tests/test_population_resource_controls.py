"""Independent controls remain separate from ordinary stochastic births."""
import unittest
from fractions import Fraction
from validation.v14_controls.population_reference import run_reference
from validation.v14_controls.hunger_controls import run_case
from validation.v14_controls.whole_worker_reference import run_whole_worker_reference

class PopulationResourceControls(unittest.TestCase):
    def test_exact_stationary_reference_ten_lifetimes(self):
        r=run_reference()
        self.assertIsNone(r['failure'])
        self.assertEqual((r['births'],r['deaths']),(240,240))
        self.assertEqual(r['born_matured'],236)
        self.assertEqual(r['born_actually_worked'],235)
        self.assertEqual(r['born_actually_parented'],235)
        for row in r['rows']:
            self.assertEqual(tuple(row[k] for k in ('population','adults','children','food','biomass','capital')),
                             (24,20,4,24,144,4))
            self.assertEqual((row['refined'],row['scrap'],row['inaccessible']),('1','1','0'))
            self.assertEqual(row['labor'],'20')
        self.assertEqual(r['state']['energy']['cumulative_used'],'480')
        self.assertEqual(r['state']['material']['balance'],'0')

    def test_whole_worker_reference_is_separate_and_stationary(self):
        r=run_whole_worker_reference()
        self.assertIsNone(r['failure'])
        self.assertEqual((r['births'],r['deaths']),(240,240))
        self.assertEqual(r['born_actually_worked'],235)
        self.assertEqual(r['born_actually_parented'],221)
        for row in r['rows']:
            self.assertEqual((row['food'],row['biomass'],row['capital']),(24,144,4))
            self.assertEqual(row['equipment_expiry_offsets'],[1,2,3,4])
            totals={key:sum(Fraction(a[key]) for a in row['assignments'].values())
                    for key in ('harvest','care','industry','reproduction')}
            self.assertEqual(totals,dict(harvest=14,care=4,industry=2,reproduction=0))
            for assignment in row['assignments'].values():
                self.assertEqual(sum(map(Fraction,assignment.values())),1)

    def test_energy_loss_and_food_are_separate_binding_constraints(self):
        self.assertEqual(run_reference(energy=1)['failure'],{'tick':1,'reason':'energy'})
        loss=run_reference(recovery=Fraction(1,2))
        self.assertEqual(loss['failure'],{'tick':2,'reason':'stock:refined'})
        self.assertEqual(loss['state']['stocks']['inaccessible'],'1/2')
        food=run_reference(growth_rate=60)
        self.assertEqual(food['failure'],{'tick':15,'reason':'food_budget','available':42,'required':54})
        self.assertEqual(food['rows'][-1]['food'],0)
        self.assertEqual(food['rows'][-1]['biomass'],0)

    def test_meal_access_restores_actual_work_next_tick_only(self):
        for age in (3,5):
            rescued=run_case(True,4,age)
            self.assertFalse(rescued['initially_can_work'])
            self.assertEqual(rescued['rows'][0]['harvest'],0)
            self.assertEqual(rescued['rows'][0]['hunger'],0)
            self.assertTrue(rescued['rows'][1]['alive'])
            self.assertEqual(rescued['rows'][1]['harvest'],4)
            for rescue,available in ((False,4),(True,0),(False,0)):
                failed=run_case(rescue,available,age)
                self.assertFalse(failed['rows'][0]['alive'])
                self.assertEqual(failed['rows'][1]['harvest'],0)

if __name__=='__main__':unittest.main()
