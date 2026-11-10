import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.duration_curve_identification.run_checks import evaluate


ROOT=Path(__file__).resolve().parents[1]
RETAINED=ROOT/'validation/duration_curve_identification/examples.json'


class DurationCurveExamplesTests(unittest.TestCase):
    def test_retained_synthetic_report_and_scope(self):
        report=evaluate()
        self.assertEqual(report,json.loads(RETAINED.read_text()))
        self.assertEqual(report['unrestricted']['next_step']['lower'],'0')
        self.assertEqual(report['unrestricted']['next_step']['upper_supremum'],'1/8')
        self.assertFalse(report['unrestricted']['next_step']['upper_attained'])
        self.assertEqual(report['capped']['next_step']['upper_supremum'],'3/32')
        self.assertEqual(len(report['individually_feasible_but_jointly_incompatible']),3)
        self.assertTrue(all(x['individually_within_sharp_bounds'] and not x['compatible']
                            for x in report['individually_feasible_but_jointly_incompatible']))
        for key in ('empirical_data_used','held_out_validation_established','duration_calibration_established',
                    'stationarity_empirically_established','sampling_uncertainty_quantified','whole_society_validated'):
            self.assertFalse(report[key])

    def test_cli_reproduces_and_rejects_overwrite_and_protected_paths(self):
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/'report.json'
            cmd=[sys.executable,'-m','validation.duration_curve_identification.run_checks','--output']
            run=subprocess.run(cmd+[str(output)],cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(output.read_bytes(),RETAINED.read_bytes())
            run=subprocess.run(cmd+[str(output)],cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(run.returncode,0)
            self.assertIn('refusing to overwrite',run.stderr)
            self.assertEqual(output.read_bytes(),RETAINED.read_bytes())
            for tree in ('empirical','history'):
                symlink=Path(d)/tree
                symlink.symlink_to(ROOT/tree,target_is_directory=True)
                for dest in (ROOT/tree/'forbidden-duration-curve.json',symlink/'forbidden-duration-curve.json'):
                    run=subprocess.run(cmd+[str(dest)],cwd=ROOT,capture_output=True,text=True)
                    self.assertNotEqual(run.returncode,0)
                    self.assertIn('outside empirical input and historical trees',run.stderr)
                    self.assertFalse(dest.exists())


if __name__=='__main__': unittest.main()
