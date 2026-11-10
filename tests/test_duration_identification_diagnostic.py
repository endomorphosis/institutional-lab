import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.duration_identification_diagnostic import evaluate


REPOSITORY = ROOT.parent.parent
RETAINED = REPOSITORY / 'validation/duration_identification_diagnostic/development.json'


class DurationIdentificationDiagnosticTests(unittest.TestCase):
    def test_raw_csv_reconstruction_and_witness(self):
        with (ROOT / 'sources/monthly.csv').open(newline='') as f:
            rows = list(csv.DictReader(f))
        months = [f'{year}-{month:02}' for year in (2022, 2023) for month in range(1, 13)]
        selected = [r for r in rows if r['month'] in months]
        self.assertEqual([r['month'] for r in selected], months)
        cells = [[sum(F(r[a+b]) for r in selected) for b in 'EUN'] for a in 'EUN']
        expected = [[x / sum(row) for x in row] for row in cells]
        r = evaluate(ROOT / 'sources/monthly.csv')
        self.assertEqual(r['source_fit']['training_months'], months)
        self.assertEqual([[F(x) for x in row] for row in r['source_fit']['matrix']], expected)
        for i, state in enumerate('EUN'):
            e = 1 - expected[i][i]
            result = r['by_state'][state]
            bound = result['unrestricted']
            self.assertEqual(F(bound['mean_new_spell_periods']), 1/e)
            self.assertEqual(list(map(F, bound['lower'])), [max(F(0), 1-t*e) for t in range(13)])
            self.assertEqual(list(map(F, bound['upper_supremum'])), [F(1)] + [1-e]*12)
            for t, value in enumerate(result['constant_hazard_reference']):
                self.assertEqual(F(value), (1-e)**t)
                self.assertLessEqual(F(bound['lower'][t]), F(value))
                self.assertLessEqual(F(value), F(bound['upper_supremum'][t]))
            mean = 1/e
            minimum = (mean.numerator + mean.denominator - 1)//mean.denominator
            self.assertEqual([x['maximum_duration'] for x in result['capped_sensitivity']], [minimum, 2*minimum, 10*minimum])
        exposures = [sum(row) for row in cells]
        self.assertNotEqual(list(map(F, r['reference_stationary_state_shares'])), [x/sum(exposures) for x in exposures])
        for key in ('held_out_validation_established', 'duration_calibration_established',
                    'stationarity_empirically_established', 'sampling_uncertainty_quantified', 'whole_society_validated'):
            self.assertIs(r[key], False)

    def test_retained_report_reproduces_evaluation_and_hashes(self):
        retained = json.loads(RETAINED.read_text())
        actual = evaluate(ROOT / 'sources/monthly.csv')
        for k, v in actual.items():
            self.assertEqual(retained[k], v)
        self.assertEqual(retained['labor_csv_sha256'], hashlib.sha256((ROOT/'sources/monthly.csv').read_bytes()).hexdigest())
        self.assertFalse(retained['source_verification']['external_source_authentication'])
        canonical = json.dumps(actual['source_fit'], sort_keys=True, separators=(',', ':'), allow_nan=False)
        self.assertEqual(actual['source_fit_sha256'], hashlib.sha256(canonical.encode()).hexdigest())

    def test_outside_training_values_do_not_change_evaluation(self):
        with (ROOT / 'sources/monthly.csv').open(newline='') as f:
            reader = csv.DictReader(f)
            fields = reader.fieldnames
            rows = list(reader)
        for row in rows:
            if row['month'] == '2021-12' or row['month'].startswith('2024-'):
                for a in 'EUN':
                    for b in 'EUN':
                        row[a+b] = str(F(row[a+b]) * 2)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'altered.csv'
            with p.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader(); writer.writerows(rows)
            self.assertEqual(evaluate(p), evaluate(ROOT / 'sources/monthly.csv'))

    def test_cli_reproduction_overwrite_and_protected_trees(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / 'out.json'
            command = [sys.executable, '-m', 'empirical.v24.duration_identification_diagnostic', '--output']
            first = subprocess.run(command + [str(output)], cwd=REPOSITORY, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(output.read_bytes(), RETAINED.read_bytes())
            second = subprocess.run(command + [str(output)], cwd=REPOSITORY, capture_output=True, text=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn('refusing to overwrite', second.stderr)
            self.assertEqual(output.read_bytes(), RETAINED.read_bytes())
            for tree in ('empirical', 'history'):
                symlink = Path(d) / tree
                symlink.symlink_to(REPOSITORY / tree, target_is_directory=True)
                for path in (REPOSITORY / tree / 'forbidden-stationary.json', symlink / 'forbidden-stationary.json'):
                    blocked = subprocess.run(command + [str(path)], cwd=REPOSITORY, capture_output=True, text=True)
                    self.assertNotEqual(blocked.returncode, 0)
                    self.assertIn('outside empirical input and historical trees', blocked.stderr)
                    self.assertFalse(path.exists())


if __name__ == '__main__':
    unittest.main()
