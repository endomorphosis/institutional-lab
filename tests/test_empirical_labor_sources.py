"""Source provenance and fixed-split assessment regression checks."""
import copy
import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.v22.evaluate import FIELDS, MONTHS, ROOT, TEST, TRAIN, evaluate, load_rows
from empirical.v22.fetch_sources import SERIES, extract, verify_sources
from institutional_lab.empirical_labor import source_accounting


class LaborEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_rows(ROOT / 'sources/monthly.csv')

    def test_offline_verification(self):
        manifest = verify_sources()
        self.assertEqual(manifest['observation_count'], 666)
        self.assertEqual(len(SERIES), 18)
        self.assertEqual(len(self.rows), 37)

    def test_separate_training_artifact_reproduced(self):
        calibration = json.loads((ROOT / 'calibration.json').read_text())
        report = json.loads(json.dumps(evaluate(self.rows)))
        self.assertEqual(calibration['fit'], report['fit'])
        self.assertEqual(calibration['training_months'], list(TRAIN))

    def test_all_source_accounting_residuals_visible(self):
        for previous, current in zip(self.rows, self.rows[1:]):
            for residual in source_accounting(previous, current).values():
                self.assertLessEqual(max(map(abs, residual)), 1.)

    def test_no_training_test_overlap(self):
        self.assertFalse(set(TRAIN) & set(TEST))
        self.assertLess(max(TRAIN), min(TEST))
        self.assertEqual(tuple(r['month'] for r in self.rows), MONTHS)

    def test_heldout_observations_do_not_change_fit(self):
        baseline = evaluate(self.rows)
        changed = copy.deepcopy(self.rows)
        for row in changed[25:]:
            for key in FIELDS[1:]:
                row[key] *= 1.2
        self.assertEqual(baseline['fit'], evaluate(changed)['fit'])

    def test_all_baseline_losses_retained(self):
        report = evaluate(self.rows)
        self.assertEqual(len(report['months']), 12)
        self.assertFalse(report['whole_society_validated'])
        self.assertEqual(len(report['comparisons']), 5)
        self.assertTrue(all(not v['model_better'] for v in report['comparisons'].values()))
        self.assertAlmostEqual(report['comparisons']['closed_one_step_stocks']['baseline_mae'], 190.)
        self.assertAlmostEqual(report['comparisons']['conditional_core_flows']['model_mae'], 216.91915110051005)
        json.dumps(report, allow_nan=False)

    def test_report_reproducible_and_nonmutating(self):
        original = copy.deepcopy(self.rows)
        a = evaluate(self.rows)
        self.assertEqual(self.rows, original)
        self.assertEqual(a, evaluate(self.rows))

    def test_source_hash_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'sources', root / 'sources')
            shutil.copy(ROOT / 'manifest.json', root / 'manifest.json')
            with (root / 'sources/monthly.csv').open('a') as stream:
                stream.write('\n')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                verify_sources(root)

    def test_duplicate_months_missing_and_reordered_rejected(self):
        for rows in (self.rows[:-1], list(reversed(self.rows)), self.rows + self.rows[-1:]):
            with self.assertRaises(ValueError):
                evaluate(rows)

    def test_csv_bad_schema_missing_cell_nonfinite_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'test.csv'
            p.write_text('month,E\n2021-12,1\n')
            with self.assertRaises(ValueError):
                load_rows(p)
            for value in ('', 'nan', 'inf', '-1'):
                rows = copy.deepcopy(self.rows)
                rows[0]['EE'] = value
                with p.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, FIELDS)
                    writer.writeheader()
                    writer.writerows(rows)
                with self.assertRaises(ValueError):
                    load_rows(p)

    def test_api_failed_missing_duplicate_or_nonintegral_rejected(self):
        original = json.loads((ROOT / 'sources/bls_response.json').read_text())
        variants = []
        bad = copy.deepcopy(original); bad['status'] = 'REQUEST_FAILED'; variants.append(bad)
        bad = copy.deepcopy(original); bad['Results']['series'].pop(); variants.append(bad)
        bad = copy.deepcopy(original); bad['Results']['series'].append(bad['Results']['series'][0]); variants.append(bad)
        bad = copy.deepcopy(original); bad['Results']['series'][0]['data'][0]['value'] = 'nan'; variants.append(bad)
        for bad in variants:
            with self.assertRaises(ValueError):
                extract(json.dumps(bad))


if __name__ == '__main__':
    unittest.main()
