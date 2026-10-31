import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.integrated_runner import run_integrated


class IntegratedCLITests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, '-m', 'institutional_lab.cli', 'integrated', *args],
                              capture_output=True, text=True)

    def test_one_tick_json(self):
        result=self.cli('--ticks','1','--seed','0')
        self.assertEqual(result.returncode,0,result.stderr)
        value=json.loads(result.stdout)
        self.assertEqual(value['ticks_completed'],1)
        self.assertEqual(value['configuration']['horizon'],1)
        self.assertEqual(value['report']['model'],'integrated_society_v1')
        self.assertIn('not independent heldout',value['evidence_scope'])
        for field in ('conflict_enabled','resistance_enabled','social_genetics_enabled','reproductive_enabled'):
            self.assertTrue(value['configuration'][field])

    def test_config_and_file_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            config=Path(tmp)/'config.json';target=Path(tmp)/'sub/run.json'
            config.write_text(json.dumps({'initial_food':30,'private_tax_per_adult':1}))
            result=self.cli('--ticks','1','--config',str(config),'--environment','abundant','--output',str(target))
            self.assertEqual(result.returncode,0,result.stderr)
            value=json.loads(target.read_text())
            self.assertEqual(value['configuration']['initial_food'],30)
            self.assertEqual(value['configuration']['environment'],'abundant')
            self.assertEqual(result.stdout,'')

    def test_bad_ticks(self):
        for ticks in ('0','-1','word'):
            with self.subTest(ticks=ticks):self.assertNotEqual(self.cli('--ticks',ticks).returncode,0)

    def test_bad_configs(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.json'
            for value in ('[]','{"unknown_option":1}','{"private_tax_per_adult":true}','not-json'):
                with self.subTest(value=value):
                    p.write_text(value)
                    self.assertNotEqual(self.cli('--ticks','1','--config',str(p)).returncode,0)

    def test_reproducible(self):
        self.assertEqual(run_integrated(0,2),run_integrated(0,2))

    def test_input_not_mutated(self):
        value={'initial_food':30}
        run_integrated(0,1,value)
        self.assertEqual(value,{'initial_food':30})

    def test_strict_runner_inputs(self):
        for seed,ticks,options in [(True,1,None),(0,True,None),(0,0,None),(0,1,[])]:
            with self.subTest(args=(seed,ticks,options)),self.assertRaises(ValueError):
                run_integrated(seed,ticks,options)

    def test_actions_and_regimes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'actions.json'
            actions=[{'rebate':1,'divert':False,'protect_resource':True} for _ in range(3)]
            p.write_text(json.dumps(actions))
            result=self.cli('--ticks','1','--actions',str(p),'--regimes','resident_vote','resident_vote','resident_vote')
            self.assertEqual(result.returncode,0,result.stderr)
            value=json.loads(result.stdout)
            self.assertEqual(value['initial_regimes'],['resident_vote']*3)
            self.assertTrue(all(a['protect_resource'] for a in value['announced_actions']))
            p.write_text('[{"divert":"yes"}]')
            self.assertNotEqual(self.cli('--ticks','1','--actions',str(p)).returncode,0)

    def test_horizon_conflict_rejected(self):
        with self.assertRaisesRegex(ValueError,'horizon'):
            run_integrated(0,2,{'horizon':3})

    def test_legacy_independent_cli_still_available(self):
        result=subprocess.run([sys.executable,'-m','institutional_lab.cli','capabilities','--json'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)['execution'],'metadata_only')
