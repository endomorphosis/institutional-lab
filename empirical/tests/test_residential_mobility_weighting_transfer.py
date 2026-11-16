import json
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch
from empirical.residential_mobility.ingest import ROOT
from empirical.residential_mobility.geographic import load_state_prior
from empirical.residential_mobility.weighting_transfer import evaluate
from empirical.residential_mobility.weighting_audit import SCHEMES

class TransferTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = evaluate()

    def test_reproduction(self):
        saved = ROOT.parents[1]/'validation/residential_mobility_weighting_transfer/report.json'
        self.assertEqual(self.report, json.loads(saved.read_text()))

    def test_coverage_and_no_winner_selection(self):
        self.assertEqual(set(self.report['results']), set(SCHEMES))
        for r in self.report['results'].values():
            self.assertTrue(0 <= F(r['state_weight']) <= 1)
            for metric in ('total_variation','excess_brier'):
                for level,n in (('states',51),('cells',765)):
                    self.assertEqual(sum(r['versus_state_age'][metric][level].values()), n)
            self.assertEqual(set(r['score_summaries']), {'target_state_and_age','equal_state_target_age'})

    def test_replaced_target_keeps_all_fits(self):
        _, blobs = load_state_prior()
        fake = {'acsdt1y2024-b07001.dat':blobs['state_table'], 'B07001.json':blobs['metadata']}
        with patch('empirical.residential_mobility.weighting_transfer.load_verified',return_value=fake):
            other = evaluate()
        self.assertEqual({s:r['state_weight'] for s,r in self.report['results'].items()},
                         {s:r['state_weight'] for s,r in other['results'].items()})
        self.assertNotEqual(self.report['results']['population']['score_summaries'],
                            other['results']['population']['score_summaries'])
