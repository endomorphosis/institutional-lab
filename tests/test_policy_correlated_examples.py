"""Retained synthetic example and output-boundary contracts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.policy_correlated_equilibria.run_checks import evaluate
from validation.bilateral_policy_competition.run_checks import evaluate as pure_examples

ROOT = Path(__file__).resolve().parents[1]


class CorrelatedExampleTests(unittest.TestCase):
    def test_retained_report(self):
        result = evaluate()
        path = ROOT/'validation/policy_correlated_equilibria/examples.json'
        self.assertEqual(path.read_text(), json.dumps(result, indent=2, allow_nan=False)+'\n')
        self.assertFalse(result['mediator_implemented'])
        self.assertFalse(result['empirical_data_used'])
        for name, prior in pure_examples()['scenarios'].items():
            self.assertEqual(result['bilateral_scenarios'][name]['continuation'], prior)
        for name in ('valuable_incoming_residents','closed_admission','private_extraction_bias'):
            self.assertEqual(len(result['bilateral_scenarios'][name]['correlated_set']['vertices']),1)
        self.assertEqual(len(result['bilateral_scenarios']['zero_exposure_and_no_private_bias']['correlated_set']['vertices']),4)

    def test_runner_reproduces_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'report.json'
            cmd = [sys.executable,'-B','-m','validation.policy_correlated_equilibria.run_checks','--output',str(path)]
            first = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            original = path.read_bytes()
            second = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(second.returncode,0)
            self.assertIn('refusing to overwrite',second.stderr)
            self.assertEqual(path.read_bytes(),original)

    def test_protected_outputs(self):
        for folder in ('history','empirical'):
            path = ROOT/folder/'correlated-never-write.json'
            result = subprocess.run([sys.executable,'-B','-m','validation.policy_correlated_equilibria.run_checks','--output',str(path)],cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('outside empirical',result.stderr)
            self.assertFalse(path.exists())


if __name__ == '__main__':
    unittest.main()
