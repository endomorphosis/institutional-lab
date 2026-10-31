import json
import subprocess
import sys
import unittest

class CoevolutionCLITests(unittest.TestCase):
    def call(self,*args):
        return subprocess.run([sys.executable,'-m','institutional_lab.cli','coevolution',*args],capture_output=True,text=True)

    def test_smoke(self):
        r=self.call('--horizon','3','--trace','--seed','7')
        self.assertEqual(r.returncode,0,r.stderr)
        v=json.loads(r.stdout)
        self.assertEqual(v['ledger']['balance'],0)
        self.assertTrue(v['config']['coevolution_enabled'])
        self.assertEqual(len(v['trace']),3)

    def test_disabled(self):
        r=self.call('--horizon','2','--disable-coevolution')
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertFalse(json.loads(r.stdout)['config']['coevolution_enabled'])

    def test_expression_and_linkage(self):
        r=self.call('--horizon','2','--no-genetic-expression','--signal-linkage','recombining')
        self.assertEqual(r.returncode,0,r.stderr)
        v=json.loads(r.stdout)
        self.assertEqual(v['config']['trait_genetic_weight'],0)
        self.assertEqual(v['config']['signal_linkage'],'recombining')

    def test_invalid(self):
        for args in [('--horizon','0'),('--seed','-1'),('--signal-linkage','false')]:
            with self.subTest(args=args):self.assertNotEqual(self.call(*args).returncode,0)
