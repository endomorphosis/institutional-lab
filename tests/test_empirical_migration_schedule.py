"""Synthetic monthly schedule contract, numerical and accounting checks."""
from copy import deepcopy
from dataclasses import replace
import unittest
import hashlib
import json
from institutional_lab.empirical_demography import GrossMigrationSchedule, DemographyConfig, project_months
from tests.test_empirical_gross_migration import gross
from tests.test_empirical_migration import profile, migration


def schedule(*flows): return GrossMigrationSchedule('2024-07-01',flows)


class MigrationScheduleTests(unittest.TestCase):
    def test_constant_schedule_all_resolutions(self):
        p=profile(1000,q=.1)
        flow=gross(120,60)
        for k in (12,24,48,96):
            config=DemographyConfig(steps_per_year=k)
            fixed=project_months(p,2,config,gross_migration=flow)
            timed=project_months(p,2,config,gross_migration_schedule=schedule(flow,flow))
            for key in ('population_age_sex','person_years_age_sex','births','deaths','incoming_migration',
                        'outgoing_migration','net_migration','stock_balance_residual'):
                self.assertEqual(fixed[key],timed[key],(k,key))
            self.assertAlmostEqual(timed['gross_migration']['incoming_applied_minus_requested'],0)
            self.assertAlmostEqual(timed['gross_migration']['outgoing_applied_minus_requested'],0)

    def test_distinct_pulse_timing_units_and_provenance(self):
        first=replace(gross(120,in_age=0),provenance={'source':'first pulse','reference_period':'July scenario'})
        second=replace(gross(240,in_age=100),provenance={'source':'second pulse','reference_period':'August scenario'})
        for k in (12,24,48,96):
            out=project_months(profile(),2,DemographyConfig(steps_per_year=k),gross_migration_schedule=schedule(first,second))
            self.assertEqual(out['incoming_migration'],30)
            self.assertEqual(out['monthly_history'][0]['incoming_migration_cumulative'],10)
            self.assertEqual(out['monthly_history'][1]['incoming_migration_cumulative'],30)
            self.assertEqual(out['monthly_history'][0]['gross_migration_inputs']['provenance']['source'],'first pulse')
            self.assertEqual(out['monthly_history'][1]['gross_migration_inputs']['provenance']['source'],'second pulse')
            self.assertGreater(out['deaths'],0) # terminal tail arrivals are exposed
            self.assertAlmostEqual(out['final_population']+out['deaths'],30)
            self.assertGreater(out['person_years_age_sex']['male'][0],out['person_years_age_sex']['male'][100])

    def test_zero_months(self):
        out=project_months(profile(100),0,gross_migration_schedule=schedule())
        self.assertEqual(out['monthly_history'],[])
        self.assertEqual(out['final_population'],out['initial_population'])
        self.assertEqual(out['gross_migration']['requested_incoming'],0)

    def test_invalid_dates_lengths_types_exclusivity(self):
        for date in ('20240701','2024-7-01','bad',True,None):
            with self.assertRaises(ValueError): GrossMigrationSchedule(date,[])
        for flows in (None,True,{},[True],[None],[gross()]*1201):
            with self.assertRaises(ValueError): GrossMigrationSchedule('2024-07-01',flows)
        for seq in (schedule(),schedule(gross(),gross()),GrossMigrationSchedule('2024-08-01',[gross()])):
            with self.assertRaises(ValueError): project_months(profile(),1,gross_migration_schedule=seq)
        for extra in ({'migration':migration()},{'gross_migration':gross()}):
            with self.assertRaises(ValueError): project_months(profile(),1,gross_migration_schedule=schedule(gross()),**extra)
        with self.assertRaises(ValueError): project_months(profile(),True,gross_migration_schedule=schedule(gross()))
        with self.assertRaises(ValueError): project_months(profile(),1,gross_migration_schedule=True)

    def test_detachment_mutation_and_preflight_all_flows(self):
        flow=gross(120); source=[flow,flow];seq=GrossMigrationSchedule('2024-07-01',source)
        source.clear();flow.annual_incoming['male'][20]=999
        self.assertEqual(seq.flows[0].annual_incoming['male'][20],120)
        seq.flows[1].annual_incoming['male'][20]=500
        with self.assertRaises(ValueError): seq.to_dict()
        with self.assertRaises(ValueError): project_months(profile(),2,gross_migration_schedule=seq)
        with self.assertRaises(ValueError): schedule(flow)

    def test_infeasible_departure_does_not_modify_inputs(self):
        p=profile(100);seq=schedule(gross(120),gross(out=1e6))
        before=deepcopy((p.to_dict(),seq.to_dict()))
        with self.assertRaises(ValueError): project_months(p,2,gross_migration_schedule=seq)
        self.assertEqual((p.to_dict(),seq.to_dict()),before)

    def test_absent_schedule_preserves_fixed_report(self):
        p=profile(1000)
        # Digest independently calculated from immutable HEAD 72d7e90 implementation.
        retained=project_months(p,1,gross_migration=gross(12))
        digest=hashlib.sha256(json.dumps(retained,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        self.assertEqual(digest,'8e2b243a97e6ce1ccd03327e9b2b5f599af45a00ebf0751aac0f72ab7f4e9415')
        self.assertEqual(project_months(p,1,gross_migration=gross(12)),
                         project_months(p,1,gross_migration=gross(12),gross_migration_schedule=None))

    def test_cumulative_schedule_overflow(self):
        flow=gross(1e308)
        with self.assertRaisesRegex(ValueError,'overflow'):
            GrossMigrationSchedule('2024-07-01',[flow]*24)
