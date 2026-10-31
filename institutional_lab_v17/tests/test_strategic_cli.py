import json
import subprocess
import sys
import unittest

class StrategicCLITests(unittest.TestCase):
    def call(self,*args):
        return subprocess.run([sys.executable,'-m','institutional_lab.cli','strategic',*args],capture_output=True,text=True)

    def test_smoke(self):
        r=self.call('--horizon','3','--trace','--seed','7')
        self.assertEqual(r.returncode,0,r.stderr)
        result=json.loads(r.stdout)
        self.assertEqual(result['ledger']['balance'],0)
        self.assertTrue(result['config']['strategic_enabled'])
        self.assertEqual(len(result['trace']),3)

    def test_disabled(self):
        r=self.call('--horizon','2','--disable-strategic')
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertFalse(json.loads(r.stdout)['config']['strategic_enabled'])

    def test_ablation_flags(self):
        r=self.call('--horizon','2','--no-treaties','--no-credit')
        self.assertEqual(r.returncode,0,r.stderr)
        result=json.loads(r.stdout)
        self.assertEqual(result['config']['treaty_mode'],'none')
        self.assertFalse(result['config']['credit_enabled'])

    def test_invalid(self):
        for args in [('--horizon','0'),('--seed','-1')]:
            with self.subTest(args=args):self.assertNotEqual(self.call(*args).returncode,0)
