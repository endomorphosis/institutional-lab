import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.bilateral_policy_competition.run_checks import evaluate


class BilateralCompetitionExamplesTests(unittest.TestCase):
    def test_retained_report_and_scope(self):
        root = Path(__file__).resolve().parents[1]
        report = evaluate()
        self.assertEqual(report, json.loads((root/'validation/bilateral_policy_competition/examples.json').read_text()))
        for name in ('empirical_data_used','preferences_estimated',
                     'causal_institutional_ranking_established','mixed_equilibria_computed',
                     'whole_society_validated'):
            self.assertIs(report[name], False)
        self.assertEqual(report['scenarios']['reciprocal_coordination']['pure_nash_profiles'], ['RR','XX'])
        self.assertEqual(report['scenarios']['valuable_incoming_residents']['pure_nash_profiles'], ['RR'])

    def test_cli_reproduces_and_protects_inputs(self):
        root = Path(__file__).resolve().parents[1]
        prefix = [sys.executable,'-m','validation.bilateral_policy_competition.run_checks','--output']
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)/'report.json'
            first = subprocess.run(prefix+[str(output)],cwd=root,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            self.assertEqual(json.loads(output.read_text()),evaluate())
            retained = output.read_bytes()
            second = subprocess.run(prefix+[str(output)],cwd=root,capture_output=True,text=True)
            self.assertNotEqual(second.returncode,0)
            self.assertIn('refusing to overwrite',second.stderr)
            self.assertEqual(output.read_bytes(),retained)
            for protected in ('empirical','history'):
                target = root/protected/'bilateral-policy-report-forbidden.json'
                attempt = subprocess.run(prefix+[str(target)],cwd=root,capture_output=True,text=True)
                self.assertNotEqual(attempt.returncode,0)
                self.assertIn('outside empirical',attempt.stderr)
                self.assertFalse(target.exists())
            link = Path(temporary)/'alias'
            link.symlink_to(root/'empirical',target_is_directory=True)
            attempt = subprocess.run(prefix+[str(link/'bilateral-policy-report-forbidden.json')],cwd=root,capture_output=True,text=True)
            self.assertNotEqual(attempt.returncode,0)
            self.assertIn('outside empirical',attempt.stderr)


if __name__=='__main__': unittest.main()
