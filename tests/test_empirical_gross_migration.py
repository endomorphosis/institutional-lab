"""Synthetic gross-flow accounting tests, not observed migration calibration."""
from copy import deepcopy
from dataclasses import replace
import unittest
from institutional_lab.empirical_demography import (
    SEXES, DemographyConfig, GrossInternationalMigration, project_months, _apply_gross_migration_half_step,
)
from tests.test_empirical_migration import profile, migration


def arrays(amount=0., age=20, sex='male'):
    values = {s:[0.]*101 for s in SEXES}
    values[sex][age] = amount
    return values


def gross(inc=0., out=0., in_age=20, out_age=20):
    return GrossInternationalMigration(arrays(inc,in_age), arrays(out,out_age),
        'synthetic fixed persons allocation', {'source':'synthetic', 'reference_period':'one year'})


class GrossMigrationTests(unittest.TestCase):
    def test_absent_and_zero_parity(self):
        p=profile(1000,q=.1)
        closed=project_months(p,2)
        self.assertEqual(closed,project_months(p,2,gross_migration=None))
        opened=project_months(p,2,gross_migration=gross())
        for key in ('final_population','births','deaths','population_age_sex','person_years_age_sex','stock_balance_residual'):
            self.assertEqual(closed[key],opened[key])

    def test_one_direction_net_equivalence(self):
        for sign in (1,-1):
            old=project_months(profile(1000,q=.1),2,migration=migration(sign*120))
            new=project_months(profile(1000,q=.1),2,gross_migration=gross(120 if sign==1 else 0,120 if sign==-1 else 0))
            for key in ('final_population','births','deaths','net_migration'):
                self.assertAlmostEqual(old[key],new[key],places=9)

    def test_zero_net_changes_composition_and_conserves(self):
        result=project_months(profile(1000),1,gross_migration=gross(120,120,30,20))
        self.assertAlmostEqual(result['final_population'],1000)
        self.assertEqual(result['net_migration'],0)
        self.assertGreater(result['population_age_sex']['male'][30],0)
        self.assertAlmostEqual(result['incoming_migration'],10)
        self.assertAlmostEqual(result['outgoing_migration'],10)
        self.assertAlmostEqual(result['stock_balance_residual'],0)
        h=result['monthly_history'][0]
        self.assertEqual(h['incoming_migration_age_sex'],result['incoming_migration_age_sex'])
        self.assertAlmostEqual(sum(sum(v) for v in h['net_migration_age_sex'].values()),0)

    def test_atomic_infeasibility_and_arrivals_cannot_fund_exits(self):
        masses={s:[0.]*1201 for s in SEXES}
        ins=arrays();outs=arrays();before=deepcopy((masses,ins,outs))
        with self.assertRaisesRegex(ValueError,'infeasible gross departure'):
            _apply_gross_migration_half_step(masses,gross(24,24),12,ins,outs,0,'start')
        self.assertEqual((masses,ins,outs),before)
        flow=gross(24,24,0,99)  # earlier valid arrival must not commit
        with self.assertRaises(ValueError):
            _apply_gross_migration_half_step(masses,flow,12,ins,outs,0,'end')
        self.assertEqual((masses,ins,outs),before)

    def test_atomic_total_overflow(self):
        masses={s:[0.]*1201 for s in SEXES};masses['male'][0]=1.78e308
        ins=arrays();outs=arrays();before=deepcopy((masses,ins,outs))
        with self.assertRaises(ValueError):
            _apply_gross_migration_half_step(masses,gross(1.7e308),12,ins,outs,0,'start')
        self.assertEqual((masses,ins,outs),before)

    def test_validation_mutation_and_exclusivity(self):
        for value in (True,-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError): gross(value)
        for values in ({}, {'male':[],'female':[]}, {'male':[0]*100,'female':[0]*101}):
            with self.assertRaises(ValueError): replace(gross(),annual_outgoing=values)
        source=arrays(12);g=GrossInternationalMigration(source,arrays(),'synthetic',{'source':'test','reference_period':'year'})
        source['male'][20]=500
        self.assertEqual(g.annual_incoming['male'][20],12)
        g.annual_incoming['male'][20]=20
        with self.assertRaises(ValueError): project_months(profile(),gross_migration=g)
        with self.assertRaises(ValueError): g.to_dict()
        with self.assertRaises(ValueError): project_months(profile(),migration=migration(),gross_migration=gross())

    def test_mortality_exposure_and_boundaries(self):
        for age in (0,99,100):
            result=project_months(profile(q=.2),1,gross_migration=gross(120,0,age))
            self.assertGreater(result['deaths'],0)
            self.assertLess(result['final_population'],10)
            self.assertGreater(sum(result['person_years_age_sex']['male']),0)
            self.assertAlmostEqual(result['final_population']+result['deaths'],10,places=9)

    def test_proportional_departure_uniform_arrival(self):
        masses={s:[0.]*1201 for s in SEXES};masses['male'][240]=3;masses['male'][241]=1
        ins=arrays();outs=arrays()
        _apply_gross_migration_half_step(masses,gross(24,48),12,ins,outs,0,'start')
        self.assertAlmostEqual(masses['male'][240],1.5+1/12)
        self.assertAlmostEqual(masses['male'][241],.5+1/12)
        self.assertAlmostEqual(masses['male'][242],1/12)

    def test_zero_months_resolutions_and_detached_history(self):
        for k in (12,24,48,96):
            config=DemographyConfig(steps_per_year=k)
            empty=project_months(profile(1000),0,config,gross_migration=gross(120,120))
            self.assertEqual(empty['final_population'],empty['initial_population'])
            self.assertEqual(empty['monthly_history'],[])
            result=project_months(profile(1000),2,config,gross_migration=gross(120,120,30,20))
            self.assertAlmostEqual(result['stock_balance_residual'],0,places=8)
            self.assertAlmostEqual(result['gross_migration']['incoming_applied_minus_requested'],0)
            self.assertAlmostEqual(result['gross_migration']['outgoing_applied_minus_requested'],0)
            result['monthly_history'][0]['incoming_migration_age_sex']['male'][30]=-5
            self.assertGreater(result['monthly_history'][1]['incoming_migration_age_sex']['male'][30],0)
            self.assertGreater(result['incoming_migration_age_sex']['male'][30],0)
