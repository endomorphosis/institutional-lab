"""Prior-transition calibration, independent decimal oracle and leakage checks."""
from copy import deepcopy
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.residential_mobility.ingest import AGES, GEO_ID, ROOT, serialize
from empirical.residential_mobility.geographic import (
    GEOGRAPHIES, METHODS as BASELINES, STATES, load_state_prior,
)
from empirical.residential_mobility.shrinkage import (
    CALIBRATION_ROOT, CATS, METHODS, TABLE, blend_baselines, calibrate,
    constrained_coefficient, evaluate, load_calibration,
)


class ShrinkageMobilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.older, cls.older_blobs = load_calibration()
        cls.prior, cls.prior_blobs = load_state_prior()
        cls.result = evaluate()
        cls.fit = cls.result['calibration']
        cls.alpha = F(cls.fit['state_weight'])
        cls.models = blend_baselines(cls.prior, cls.alpha)

    def test_independent_high_precision_coefficient(self):
        raw = {year: {r['GEO_ID']: r for r in csv.DictReader(io.StringIO(data.decode()), delimiter='|')}
               for year,data in ((2022,self.older_blobs[TABLE]),(2023,self.prior_blobs['state_table']))}
        with localcontext() as ctx:
            ctx.prec = 60
            a, b = D(0), D(0)
            total = D(raw[2023][GEO_ID]['B07001_E001'])
            for s in STATES:
                for age in range(1,16):
                    n = D(raw[2023][s][f'B07001_E{age+1:03}'])
                    for category in range(1,6):
                        col = f'B07001_E{category*16+age+1:03}'
                        local = D(raw[2022][s][col])/D(raw[2022][s][f'B07001_E{age+1:03}'])
                        national = D(raw[2022][GEO_ID][col])/D(raw[2022][GEO_ID][f'B07001_E{age+1:03}'])
                        observed = D(raw[2023][s][col])/n
                        a += n/total*(local-national)**2
                        b += n/total*(local-national)*(observed-national)
            self.assertAlmostEqual(float(b/a), float(self.alpha), delta=2e-16)
            self.assertAlmostEqual(float(a), self.fit['quadratic']['a'], delta=2e-19)
            self.assertAlmostEqual(float(b), self.fit['quadratic']['b'], delta=2e-19)
        self.assertAlmostEqual(float(self.alpha), 0.8910513350292882, places=15)
        scores = self.result['calibration_score_summaries']['target_state_and_age']
        self.assertLess(scores['calibrated_blend']['excess_brier'], scores['state_age']['excess_brier'])
        self.assertLess(scores['calibrated_blend']['excess_brier'], scores['national_age']['excess_brier'])

    def test_clipping_zero_curvature_and_invalid_coefficients(self):
        for a,b,expected in ((2,1,F(1,2)),(2,-1,F(0)),(2,3,F(1)),(0,0,F(0))):
            self.assertEqual(constrained_coefficient(a,b), expected)
        for a,b in ((-1,1),(0,1),(float('nan'),1),(1,float('inf')),(True,0)):
            with self.assertRaises(ValueError):
                constrained_coefficient(a,b)
        for weight in (-1,F(11,10),0.5,True):
            with self.assertRaises(ValueError):
                blend_baselines(self.prior, weight)

    def test_exact_blend_simplex_and_endpoint_recovery(self):
        zero, one = blend_baselines(self.prior,F(0)), blend_baselines(self.prior,F(1))
        for s in STATES:
            for age in AGES:
                self.assertEqual(zero[s]['calibrated_blend'][age],self.models[s]['national_age'][age])
                self.assertEqual(one[s]['calibrated_blend'][age],self.models[s]['state_age'][age])
                for m in METHODS:
                    self.assertEqual(sum(self.models[s][m][age].values()),1)
                    self.assertTrue(all(v>=0 for v in self.models[s][m][age].values()))
                for c in CATS:
                    self.assertEqual(self.models[s]['calibrated_blend'][age][c],
                        self.alpha*self.models[s]['state_age'][age][c]+(1-self.alpha)*self.models[s]['national_age'][age][c])
        # Keep, and disclose, the physical limitation of national pooling in DC.
        self.assertGreater(self.models['0400000US11']['calibrated_blend'][AGES[0]]['different_county_same_state'],0)

    def test_fitting_has_no_target_access_or_input_mutation(self):
        before = deepcopy((self.older,self.prior))
        with patch('empirical.residential_mobility.shrinkage.load_verified',side_effect=AssertionError('target access')):
            self.assertEqual(calibrate(self.older,self.prior),self.fit)
            self.assertEqual(blend_baselines(self.prior,self.alpha),self.models)
        self.assertEqual((self.older,self.prior),before)
        with self.assertRaises(ValueError):
            calibrate(self.older,{s:v for s,v in self.prior.items() if s!=STATES[0]})
        altered=deepcopy(self.prior)
        for i in (0,1,16,17): altered[STATES[0]][i]['estimate']+=1
        with self.assertRaisesRegex(ValueError,'reconcile'):
            calibrate(self.older,altered)

    def test_replaced_target_does_not_change_coefficient_or_predictions(self):
        fake={'acsdt1y2024-b07001.dat':self.prior_blobs['state_table'],'B07001.json':self.prior_blobs['metadata']}
        with patch('empirical.residential_mobility.shrinkage.load_verified',return_value=fake):
            alternate=evaluate()
        self.assertEqual(alternate['calibration'],self.fit)
        self.assertEqual(alternate['prediction_recipe'],self.result['prediction_recipe'])
        self.assertEqual(blend_baselines(self.prior,F(alternate['calibration']['state_weight'])),self.models)
        self.assertEqual(alternate['calibration_score_summaries'],self.result['calibration_score_summaries'])
        self.assertEqual(alternate['evaluation']['score_summaries']['target_state_and_age']['state_age']['excess_brier'],0)

    def test_old_baseline_scores_unchanged(self):
        prior_report=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic/retrospective.json').read_text())
        report=self.result['evaluation']
        for m in BASELINES:
            for weighting in report['score_summaries']:
                self.assertEqual(report['score_summaries'][weighting][m],prior_report['score_summaries'][weighting][m])
            for s in STATES:
                for key in ('by_age','target_age_weighted_scores'):
                    self.assertEqual(report['by_state'][s]['methods'][m][key],prior_report['by_state'][s]['methods'][m][key])
            self.assertEqual(report['target_composition_standardized_national'][m],prior_report['target_composition_standardized_national'][m])

    def test_complete_coverage_unfavorable_comparisons_and_scope(self):
        r=self.result
        self.assertEqual(set(r['evaluation']['by_state']),set(STATES))
        for s,row in r['evaluation']['by_state'].items():
            self.assertEqual(set(row['methods']),set(METHODS))
            for m in METHODS: self.assertEqual(set(row['methods'][m]['by_age']),set(AGES))
        comparisons=r['evaluation']['calibrated_blend_vs_state_age']
        self.assertEqual(comparisons['total_variation']['states'],dict(blend_lower=42,state_age_lower=9,equal=0))
        self.assertEqual(comparisons['excess_brier']['states'],dict(blend_lower=39,state_age_lower=12,equal=0))
        self.assertEqual(comparisons['total_variation']['cells'],dict(blend_lower=500,state_age_lower=265,equal=0))
        self.assertEqual(comparisons['excess_brier']['cells'],dict(blend_lower=498,state_age_lower=267,equal=0))
        pooled=r['evaluation']['target_composition_standardized_national']
        self.assertGreater(pooled['calibrated_blend']['scores']['total_variation'],pooled['national_age']['scores']['total_variation'])
        for flag in ('held_out_validation_established','prospective_issuance_established','causal_policy_effect_identified',
                     'institutional_ranking_established','integrated_society_calibrated'):
            self.assertIs(r[flag],False)

    def test_source_integrity_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'prior'; shutil.copytree(CALIBRATION_ROOT,root)
            base=json.loads((root/'manifest.json').read_text())
            for key,value in (('year',2023),('year',True),('geographies',list(STATES))):
                m=deepcopy(base); m[key]=value; (root/'manifest.json').write_bytes(serialize(m))
                with self.assertRaises(ValueError): load_calibration(root)
            m=deepcopy(base); m['sources'][TABLE]['bytes']=True
            (root/'manifest.json').write_bytes(serialize(m))
            with self.assertRaises(ValueError): load_calibration(root)
            (root/'manifest.json').write_bytes(serialize(base))
            (root/'raw'/TABLE).write_bytes(self.older_blobs[TABLE]+b'corrupt')
            with self.assertRaises(ValueError): load_calibration(root)
            with self.assertRaisesRegex(ValueError,'Original calibration'):
                load_calibration(original_table=CALIBRATION_ROOT/'raw'/TABLE)

    def test_retained_reproduction_and_cli_guards(self):
        retained=ROOT.parents[1]/'validation/residential_mobility_shrinkage/retrospective.json'
        self.assertEqual(retained.read_bytes(),serialize(self.result))
        command=[sys.executable,'-m','empirical.residential_mobility.shrinkage','--output']
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'report.json'
            run=subprocess.run(command+[str(p)],capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(p.read_bytes(),retained.read_bytes())
            link=Path(directory)/'link.json'; link.symlink_to(Path(directory)/'missing')
            for target,message in ((p,'overwrite'),(link,'symlink'),(ROOT/'forbidden.json','outside empirical'),
                                   (ROOT.parents[1]/'history/forbidden.json','outside empirical')):
                run=subprocess.run(command+[str(target)],capture_output=True,text=True)
                self.assertNotEqual(run.returncode,0)
                self.assertIn(message,run.stderr)


if __name__=='__main__': unittest.main()
