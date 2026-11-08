"""Gross scenario propagation into marginal closure, not physical households."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.empirical_demography import GrossMigrationSchedule, project_months, load_profile
from institutional_lab.empirical_society import run_baseline,load_gross_migration_scenario
from tests.test_empirical_society import V20,V21,ROOT

EXAMPLE=ROOT/'examples/empirical_society/zero_net_gross_pulse.json'


class SocietyGrossTests(unittest.TestCase):
    def test_zero_net_vitals_and_closure_propagation(self):
        scenario=load_gross_migration_scenario(EXAMPLE);before=deepcopy(scenario.to_dict())
        base=run_baseline(V20,V21,migration_mode='none',household_closure=True)
        out=run_baseline(V20,V21,migration_mode='none',household_closure=True,gross_migration_schedule=scenario)
        a,b=base['demographic_projection'],out['demographic_projection']
        self.assertEqual(b['incoming_migration'],6000);self.assertEqual(b['outgoing_migration'],6000)
        self.assertEqual(b['net_migration'],0)
        self.assertGreater(b['births'],a['births']);self.assertLess(b['deaths'],a['deaths'])
        self.assertGreater(b['final_population'],a['final_population'])
        self.assertNotEqual(b['population_age_sex'],a['population_age_sex'])
        self.assertGreater(out['household_closure']['final']['total_households'],base['household_closure']['final']['total_households'])
        self.assertNotEqual(out['economic_closure']['final'],base['economic_closure']['final'])
        for key in ('economic_calibration','household_marginal_calibration','measured_household_joint','pums_source_verification'):
            self.assertEqual(out[key],base[key])
        self.assertFalse(out['physical_household_reconstruction_supported'])
        self.assertEqual(scenario.to_dict(),before)
        self.assertEqual(b,project_months(load_profile(V20),12,gross_migration_schedule=scenario))

    def test_fixed_mode_disabled_closure_and_invalid(self):
        scenario=load_gross_migration_scenario(EXAMPLE);flow=scenario.flows[0]
        out=run_baseline(V20,V21,months=1,migration_mode='none',gross_migration=flow,include_pums=False)
        self.assertNotIn('household_closure',out);self.assertNotIn('economic_closure',out)
        self.assertEqual(out['demographic_projection'],project_months(load_profile(V20),1,gross_migration=flow))
        self.assertEqual(out['migration_scenario_integration']['kind'],'fixed')
        for kwargs in ({'gross_migration':flow},{'gross_migration':flow,'gross_migration_schedule':scenario,'migration_mode':'none'},
                       {'gross_migration_schedule':scenario,'migration_mode':'none','months':1},
                       {'gross_migration_schedule':replace(scenario,start_date='2024-08-01'),'migration_mode':'none'},
                       {'gross_migration':True,'migration_mode':'none'}):
            with self.assertRaises(ValueError):run_baseline(V20,V21,include_pums=False,**kwargs)
        scenario.flows[-1].annual_incoming['female'][25]=5
        with self.assertRaises(ValueError):run_baseline(V20,V21,migration_mode='none',gross_migration_schedule=scenario)

    def test_strict_loader(self):
        original=json.loads(EXAMPLE.read_text())
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'input.json'
            invalid=[]
            for change in ('unknown','bool','missing','wrong_schema','exported'):
                data=deepcopy(original)
                if change=='unknown':data['unknown']=1
                elif change=='bool':data['flows'][0]['annual_incoming']['male'][0]=True
                elif change=='missing':del data['flows'][0]['provenance']
                elif change=='wrong_schema':data['schema']='wrong'
                else:data=load_gross_migration_scenario(EXAMPLE).to_dict()
                invalid.append(json.dumps(data))
            invalid+=['{"schema":"a","schema":"b"}',EXAMPLE.read_text().replace('12000','NaN',1)]
            for text in invalid:
                path.write_text(text)
                with self.assertRaises(ValueError):load_gross_migration_scenario(path)
            fixed=dict(schema=original['schema'],kind='fixed',flow=original['flows'][0]);path.write_text(json.dumps(fixed))
            self.assertEqual(load_gross_migration_scenario(path).annual_incoming['female'][25],12000)

    def test_cli_execution_hash_and_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json'
            cmd=[sys.executable,'-m','institutional_lab.empirical_society','--gross-migration-scenario',str(EXAMPLE),
                 '--migration','none','--no-pums','--household-closure','--output',str(output)]
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(output.read_text());self.assertEqual(len(report['migration_scenario_integration']['input_file_sha256']),64)
            before=output.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(output.read_bytes(),before)
            for args in (['--retrospective'],['--migration','persistence'],['--output',str(EXAMPLE)],['--output',str(V21/'forbidden.json')]):
                failed=subprocess.run(cmd+args,capture_output=True,text=True)
                self.assertNotEqual(failed.returncode,0)
            self.assertFalse((V21/'forbidden.json').exists())
