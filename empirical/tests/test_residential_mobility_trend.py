from copy import deepcopy
from fractions import Fraction as F
from itertools import combinations
import json
import random
from unittest import TestCase
from unittest.mock import patch
from empirical.residential_mobility import trend as t
from empirical.residential_mobility.ingest import ROOT,AGES
from empirical.residential_mobility.geographic import STATES,load_state_prior
from empirical.residential_mobility.shrinkage import load_calibration
from empirical.residential_mobility.temporal import CATS


class TrendTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.older=load_calibration()[0]
        cls.prior,cls.prior_blobs=load_state_prior()
        cls.report=json.loads((ROOT.parents[1]/'validation/residential_mobility_trend/report.json').read_text())

    def test_projection_kkt_and_active_set_enumeration(self):
        rng=random.Random(1800)
        for _ in range(120):
            v=tuple(F(rng.randrange(-20,21),7) for _ in CATS)
            result=t.project_simplex(v)
            self.assertEqual(sum(result),1)
            self.assertTrue(all(x>=0 for x in result))
            candidates=[]
            for size in range(1,6):
                for active in combinations(range(5),size):
                    threshold=(sum(v[i] for i in active)-1)/size
                    point=tuple(v[i]-threshold if i in active else F(0) for i in range(5))
                    if all(point[i]>0 for i in active) and all(v[i]<=threshold for i in range(5) if i not in active):
                        candidates.append(point)
            self.assertEqual(candidates,[result])
            self.assertEqual(t.project_simplex(reversed(v)),tuple(reversed(result)))

    def test_projection_is_not_clip_and_renormalize(self):
        self.assertEqual(t.project_simplex((F(-1,5),F(4,5),F(2,5))), (F(0),F(7,10),F(3,10)))
        self.assertEqual(t.project_simplex((0,0)),(F(1,2),F(1,2)))
        for values in ([],[True],[0.2],[float('nan')]):
            with self.assertRaises(ValueError):t.project_simplex(values)

    def test_forecasts_fixed_strength_and_simplex(self):
        forecasts,adjustments=t.fit(self.older,self.prior)
        same,_=t.fit(self.prior,self.prior)
        for m in t.STRENGTHS:
            for s in STATES:
                for a in AGES:
                    self.assertEqual(sum(forecasts[m][s][a].values()),1)
                    self.assertTrue(all(x>=0 for x in forecasts[m][s][a].values()))
                    self.assertEqual(same[m][s][a],forecasts['state_age'][s][a])
        self.assertEqual({m:len(v) for m,v in adjustments.items()},{'state_age':0,'half_trend':59,'full_trend':113})

    def test_invalid_profiles_and_panels(self):
        p=dict.fromkeys(CATS,F(1,5))
        for strength in (True,0.5,-1,2):
            with self.assertRaises(ValueError):t.extrapolate(p,p,strength)
        for bad in ({},dict.fromkeys(CATS,F(1,4)),dict.fromkeys(CATS,0.2)):
            with self.assertRaises(ValueError):t.extrapolate(bad,p,F(1))
        bad=deepcopy(self.prior);del bad[STATES[0]]
        with self.assertRaises(ValueError):t.fit(self.older,bad)
        bad=deepcopy(self.prior);bad[STATES[0]][0]['estimate']+=1
        with self.assertRaises(ValueError):t.fit(self.older,bad)

    def test_reproduction_coverage_and_unchanged_persistence(self):
        report=t.evaluate()
        self.assertEqual(report,self.report)
        self.assertEqual(report['age_cell_count'],765)
        original=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic/retrospective.json').read_text())
        for s in STATES:
            for k in t.METRICS:
                self.assertEqual(report['by_state'][s]['state_age'][k],original['by_state'][s]['methods']['state_age']['target_age_weighted_scores'][k])
        for m,metrics in report['comparisons_to_persistence'].items():
            for k,row in metrics.items():
                self.assertEqual(row['improved_cells']+row['tied_cells']+row['worsened_cells'],765)
                self.assertEqual(row['worsened_states'],51)
                self.assertEqual(len(row['largest_cell_losses']),10)
                self.assertTrue(all(F(x['difference_exact'])>0 for x in row['largest_cell_losses']))

    def test_target_cannot_change_forecasts(self):
        fake={'acsdt1y2024-b07001.dat':self.prior_blobs['state_table'],'B07001.json':self.prior_blobs['metadata']}
        with patch.object(t,'load_verified',return_value=fake):r=t.evaluate()
        self.assertEqual(r['forecast_sha256'],self.report['forecast_sha256'])
        self.assertEqual(r['projection_adjustments'],self.report['projection_adjustments'])
        for summary in r['summaries'].values():self.assertEqual(summary['state_age']['excess_brier'],0)

    def test_inputs_preserved(self):
        older,prior=deepcopy(self.older),deepcopy(self.prior)
        t.fit(older,prior)
        self.assertEqual(older,self.older);self.assertEqual(prior,self.prior)
