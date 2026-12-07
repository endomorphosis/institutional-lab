"""Historical strata and exact hidden-response portfolio checks."""
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'empirical'/'nhs_resolution_allocation'
SPEC=importlib.util.spec_from_file_location('nhs_resolution_report',HERE/'report.py')
STUDY=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)
EXPECTED=json.loads((HERE/'report.json').read_text())


class NhsResolutionAllocationTests(unittest.TestCase):
    def test_overlap_exhaustive_labeled_small_pools(self):
        for n in range(1,8):
            for w in range(n+1):
                for k in range(n+1):
                    values={sum(x<w for x in selected) for selected in combinations(range(n),k)}
                    lo,hi=STUDY.overlap(n,w,k)
                    self.assertEqual(values,set(range(lo,hi+1)))

    def test_original_pdf_if_present(self):
        d=ROOT.parent/'source'
        if not (d/'notts-pidmas-2024.pdf').exists():
            self.skipTest('Original public agenda PDF unavailable')
        self.assertEqual(STUDY.strata(d),EXPECTED['strata'])

    def test_bad_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            (folder/'notts-pidmas-2024.pdf').write_bytes(b'changed source')
            with self.assertRaisesRegex(ValueError,'source pin mismatch'):
                STUDY.strata(folder)

    def test_frozen_exhaustive_report(self):
        self.assertEqual(STUDY.build(),EXPECTED)
        for row in EXPECTED['grids']:
            self.assertEqual(sum(row['realized_sign_counts'].values()),5068)
            self.assertEqual(sum(row['uniform_expected_sign_counts'].values()),5068)

    def test_conflicting_criteria_and_ties(self):
        r=STUDY.compare(27,180,15,24,174)
        self.assertEqual((r['resolution'],r['new_match']),([12,15],[9,15]))
        self.assertEqual(r['uniform_expected_difference'],'-7/6')
        self.assertEqual(r['best_guaranteed'],12)
        tie=STUDY.compare(27,180,15,9,60)
        self.assertEqual(tie['uniform_expected_difference'],'0')
        self.assertEqual(tie['resolution_minus_new_match'],[-15,9])

    def test_splitting_expands_only_possible_in_example(self):
        r=STUDY.compare(27,180,15,8,10)
        self.assertEqual((r['best_possible'],r['pure_best_possible']),(15,10))
        self.assertEqual((r['best_guaranteed'],r['pure_best_guaranteed']),(0,0))
        self.assertEqual(r['uniform_expected_difference'],'65/18')

    def test_invalid_inputs(self):
        for args in [(27,180,28,5,10),(0,180,0,0,0),(27,180,-1,2,3),
                     (27,180,15,28,10),(27,180,15,0,False)]:
            with self.assertRaises(ValueError):
                STUDY.compare(*args)
        with self.assertRaises(ValueError):
            STUDY.sign_range(1,0)

    def test_no_guaranteed_gain_with_unrestricted_takeup(self):
        r=STUDY.compare(27,180,27,0,0)
        self.assertEqual((r['best_possible'],r['best_guaranteed']),(0,0))
        self.assertEqual(STUDY.sign_range(*r['resolution_minus_new_match']),'0')


if __name__=='__main__':
    unittest.main()
