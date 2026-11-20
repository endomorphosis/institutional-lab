from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest
from empirical.sipp_mobility.lag_pairs import summarize,PRIOR_HASH


def dec(x):return F(x['numerator'])/F(x['denominator'])


class LagPairTests(unittest.TestCase):
    def test_same_counts_marginals_different_chronology(self):
        a=summarize([([1,1,0,0]+[0]*7,1),([0,0,1,1]+[0]*7,1)])
        b=summarize([([1,0,1,0]+[0]*7,1),([0,1,0,1]+[0]*7,1)])
        self.assertEqual(a['count_weight_mass'],b['count_weight_mass'])
        self.assertEqual(a['month_weight_mass'],b['month_weight_mass'])
        self.assertEqual(a['joint_pair_sum'],b['joint_pair_sum'])
        self.assertEqual(dec(a['adjacent']['mean_joint_rate']),F(1,10))
        self.assertEqual(dec(b['adjacent']['mean_joint_rate']),0)
        self.assertEqual(dec(b['by_lag'][1]['mean_joint_rate']),F(1,9))
        for r in (a,b):self.assertEqual(r['joint_pair_sum'],r['half_factorial_second'])

    def test_feasible_stable_propensity_reconstruction(self):
        # Z=0 or 2 with probability 1/2; active first3 rates .2,.4,.6.
        rates=[F(1,5),F(2,5),F(3,5)]
        histories=[([0]*11,F(1,2))]
        for bits in product((0,1),repeat=3):
            w=F(1,2)
            for x,q in zip(bits,rates):w*=q if x else 1-q
            histories.append((list(bits)+[0]*8,w))
        r=summarize(histories)
        self.assertTrue(r['stable_propensity']['feasible'])
        self.assertEqual(dec(r['stable_propensity']['active_multiplier']),2)
        for c in r['pair_cells']:
            if c['joint_to_independent'] is not None:
                self.assertEqual(dec(c['joint_to_independent']),2)
                self.assertEqual(c['mean_joint_rate'],c['stable_propensity_mean_joint_rate'])

    def test_zero_and_infeasible_cases(self):
        r=summarize([([0]*11,1)])
        self.assertIsNone(r['global_multiplier']);self.assertFalse(r['stable_propensity']['feasible'])
        anti=summarize([([1,0]+[0]*9,1),([0,1]+[0]*9,1)])
        self.assertEqual(dec(anti['global_multiplier']),0)
        self.assertFalse(anti['stable_propensity']['feasible'])
        cap=summarize([([1,1,1]+[0]*8,1),([1]+[0]*10,8),([0]*11,1)])
        self.assertEqual(dec(cap['global_multiplier']),F(30,19))
        self.assertFalse(cap['stable_propensity']['feasible'])
        for rows in ([],[([0]*11,0)],[([0]*10,1)],[([2]*11,1)],[([0]*11,-1)],[([0]*11,1.0)]):
            with self.assertRaises(ValueError):summarize(rows)

    def test_pair_denominators_zero_weight_support_and_order(self):
        rows=[([1,1]+[0]*9,F(3,2)),([1]*11,0)]
        a=summarize(rows); b=summarize(reversed(rows)); self.assertEqual(a,b)
        c=a['adjacent'];self.assertEqual(c['person_pair_opportunities'],20)
        self.assertEqual(c['raw_joint_pair_occurrences'],11)
        self.assertEqual(dec(c['weighted_pair_denominator']),15)
        self.assertEqual(dec(c['weighted_joint_pair_mass']),F(3,2))

    def test_changed_receipt_fails_before_source_read(self):
        import tempfile
        from unittest.mock import patch
        from empirical.sipp_mobility.lag_pairs import evaluate
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'receipt.json';p.write_text('{}')
            with patch('empirical.sipp_mobility.lag_pairs.PRIOR',p):
                with self.assertRaisesRegex(ValueError,'prior receipt changed'):
                    evaluate('/no-source','/no-replicates')

    def test_retained_identity_and_provenance(self):
        root=Path(__file__).resolve().parents[2]
        r=json.loads((root/'validation/sipp_lag_pairs/report.json').read_text())
        p=json.loads((root/'validation/sipp_count_benchmark/report.json').read_text())
        import hashlib
        self.assertEqual(r['prior_receipt_sha256'],PRIOR_HASH)
        self.assertEqual(PRIOR_HASH,hashlib.sha256((root/'validation/sipp_count_benchmark/report.json').read_bytes()).hexdigest())
        s=r['result'];self.assertEqual(s['count_weight_mass'],p['count_weight_mass'])
        self.assertEqual(s['month_weight_mass'],p['month_weight_mass'])
        self.assertEqual(sum(dec(x['mean_joint_rate']) for x in s['pair_cells']),dec(s['joint_pair_sum']))
        self.assertEqual(s['joint_pair_sum'],s['half_factorial_second'])
        for lag in s['by_lag']:
            self.assertEqual(lag['calendar_pairs'],11-lag['lag'])
