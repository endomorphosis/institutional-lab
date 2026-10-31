import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from institutional_lab.empirical_demography import load_profile, project_months
from institutional_lab.empirical_society import run_baseline, retrospective_assessment, population_share_allocation, migration_for_period

ROOT=Path(__file__).resolve().parents[1]
V20=ROOT/'empirical/v20'
V21=ROOT/'empirical/v21'

class EmpiricalSocietyTests(unittest.TestCase):
    def test_default_links_are_limited_and_source_checked(self):
        result=run_baseline(V20,V21,months=1)
        self.assertFalse(result['whole_society_validated'])
        self.assertFalse(result['integrated_synthetic_engine_coupled'])
        self.assertFalse(result['physical_household_reconstruction_supported'])
        self.assertNotIn('household_closure',result)
        self.assertEqual(result['demographic_projection']['initial_population'],340110988)
        self.assertEqual(result['household_source_state']['source_targets']['population_total'],340110990)
        self.assertLess(abs(result['demographic_projection']['stock_balance_residual']),1e-5)
        json.dumps(result,allow_nan=False)

    def test_no_migration_matches_original_component(self):
        result=run_baseline(V20,V21,months=1,migration_mode='none')
        self.assertEqual(result['demographic_projection'],project_months(load_profile(V20),1))

    def test_explicit_closure_conserves_linked_masses(self):
        result=run_baseline(V20,V21,months=1,household_closure=True)
        for time in ('initial','final'):
            state=result['household_closure'][time]
            expected=result['demographic_projection'][time+'_population']
            self.assertAlmostEqual(state['household_population']+state['group_quarters_population'],expected,places=5)
            self.assertFalse(result['physical_household_reconstruction_supported'])
        self.assertEqual(result['household_closure']['initial']['bridge']['demographic_minus_source_population'],-2)
        self.assertIn('Fixed observed income-bin shares',result['economic_closure']['interpretation'])

    def test_retrospective_error_decomposes_with_fixed_allocation(self):
        result=retrospective_assessment(V20,V21)
        self.assertFalse(result['whole_society_validated'])
        self.assertIn('retrospective',result['assessment'])
        for name,case in result['cases'].items():
            self.assertAlmostEqual(case['observed_minus_modeled']['final_population'],case['endpoint_error_from_component_errors'],places=5)
        a=result['cases']['prior_period_migration_persistence']
        b=result['cases']['target_period_migration_forcing']
        self.assertFalse(a['uses_target_period_migration_information'])
        self.assertTrue(b['uses_target_period_migration_information'])
        self.assertNotEqual(a['projection']['births'],b['projection']['births'])

    def test_migration_allocation_and_residual_rejection(self):
        profile=load_profile(V20)
        weights=population_share_allocation(profile)
        self.assertAlmostEqual(math.fsum(v for a in weights.values() for v in a),1.)
        period={'net_domestic_migration':0,'residual':1,'net_international_migration':123,
                'start_date':'2023-07-01','end_date':'2024-07-01'}
        with self.assertRaisesRegex(ValueError,'residual'):
            migration_for_period(profile,period,'test source')
        period['residual']=0;period['net_domestic_migration']=1
        with self.assertRaisesRegex(ValueError,'domestic'):
            migration_for_period(profile,period,'test source')

    def test_invalid_arguments(self):
        for value in ('observed_future',None,True):
            with self.assertRaises(ValueError):run_baseline(V20,V21,migration_mode=value)
        with self.assertRaises(ValueError):run_baseline(V20,V21,household_closure=1)

    def test_measured_joint_preserves_cross_weight_gap(self):
        result=run_baseline(V20,V21,months=1,household_closure=True)
        joint=result['measured_household_joint']
        self.assertEqual(joint['source_totals']['households_wgtp'],132737145)
        self.assertEqual(joint['comparison']['source_roster_slots_minus_resident_person_control'],-5768986)
        self.assertTrue(result['measured_household_weighted_joint_available'])
        self.assertFalse(result['person_weighted_joint_microstructure_identified'])
        self.assertAlmostEqual(result['scaled_household_joint']['applied_totals']['households_wgtp'],result['household_closure']['final']['total_households'],places=5)
        self.assertFalse(result['pums_source_verification']['raw_reextraction_performed'])

    def test_pums_omission_is_explicit(self):
        result=run_baseline(V20,V21,months=0,include_pums=False)
        self.assertFalse(result['measured_household_weighted_joint_available'])
        self.assertNotIn('measured_household_joint',result)
        with self.assertRaises(ValueError):run_baseline(V20,V21,include_pums=1)

    def test_custom_weights_require_honest_basis(self):
        profile=load_profile(V20)
        period={'net_domestic_migration':0,'residual':0,'net_international_migration':123,
                'start_date':'2023-07-01','end_date':'2024-07-01'}
        weights=population_share_allocation(profile)
        with self.assertRaisesRegex(ValueError,'allocation_basis'):
            migration_for_period(profile,period,'test source',weights)
        flow=migration_for_period(profile,period,'test source',weights,allocation_basis='explicit test assumption')
        self.assertEqual(flow.allocation_basis,'explicit test assumption')

    def test_cli_outputs_and_protects_inputs(self):
        command=[sys.executable,'-m','institutional_lab.empirical_society','--demography-root',str(V20),'--data-root',str(V21)]
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'nested/run.json'
            process=subprocess.run(command+['--months','0','--output',str(output)],cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(process.returncode,0,process.stderr)
            self.assertEqual(json.loads(output.read_text())['demographic_projection']['births'],0)
        target=V21/'household_targets.json'
        before=target.read_bytes()
        process=subprocess.run(command+['--output',str(target)],cwd=ROOT,capture_output=True,text=True)
        self.assertNotEqual(process.returncode,0)
        self.assertEqual(target.read_bytes(),before)
        process=subprocess.run(command+['--retrospective','--months','2'],cwd=ROOT,capture_output=True,text=True)
        self.assertNotEqual(process.returncode,0)

if __name__=='__main__':unittest.main()
