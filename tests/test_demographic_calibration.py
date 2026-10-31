import copy
import hashlib
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path
from dataclasses import replace

from empirical.v20.calibrate import train, fertility_year, run
from empirical.v20.source_data import load_population
from institutional_lab.demographic_calibration import (fit_fertility, evaluate_fertility,
    female_exposures, bin_predictions, fertility_rate, validate_parameters)


class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=fertility_year(2024)
        cls.population=load_population(2024)
        cls.fit=train()

    def test_fit_deterministic_converged_identifiable(self):
        self.assertEqual(self.fit,train())
        d=self.fit['diagnostics']
        self.assertTrue(d['converged'])
        self.assertEqual(d['normal_matrix_rank'],3)
        self.assertLess(d['final_objective'],d['initial_objective'])
        self.assertTrue(math.isfinite(d['normal_matrix_condition_inf']))

    def test_recovers_known_parameters_through_observation_operator(self):
        expected={'log_scale':4.4,'linear':.15,'quadratic':-1.1}
        values=bin_predictions(expected,female_exposures(self.population))
        synthetic=[dict(year=2024,age_start=a,age_end=a+4,births_per_1000_females=v) for a,v in zip(range(15,45,5),values)]
        fitted=fit_fertility(synthetic,self.population)
        self.assertTrue(fitted['diagnostics']['converged'])
        for key in expected:
            self.assertAlmostEqual(expected[key],fitted['parameters'][key],places=7)

    def test_holdout_tampering_cannot_change_fit(self):
        rows=fertility_year(2025)
        before=train()
        for r in rows: r['births_per_1000_females']=999
        changed=evaluate_fertility(before,rows)
        self.assertEqual(before,train())
        self.assertGreater(changed['metrics']['fitted_curve']['rmse'],800)
        with self.assertRaises(ValueError): fit_fertility(self.rows+rows,self.population)
        # Loader isolation: arbitrary nonnumeric 2025 values do not enter training.
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); (root/'sources').mkdir()
            source=Path(__file__).resolve().parents[1]/'empirical/v20'
            (root/'sources/census_v2024_age_sex.csv').write_bytes((source/'sources/census_v2024_age_sex.csv').read_bytes())
            lines=(source/'fertility_rates.csv').read_text().splitlines()
            (root/'fertility_rates.csv').write_text('\n'.join(','.join(line.split(',')[:-1])+',CORRUPTED' if line.startswith('2025,') else line for line in lines)+'\n')
            self.assertEqual(before,train(root))

    def test_real_exposure_bin_average(self):
        exp=female_exposures(self.population)
        pred=bin_predictions(self.fit['parameters'],exp)
        for i,start in enumerate(range(15,45,5)):
            manual=sum(exp[a]*fertility_rate(a+(m+.5)/12,self.fit['parameters'])*1000/12 for a in range(start,start+5) for m in range(12))/sum(exp[a] for a in range(start,start+5))
            self.assertAlmostEqual(pred[i],manual,places=11)
        self.assertGreater(abs(pred[0]-1000*fertility_rate(17.5,self.fit['parameters'])),.1)
        bad=copy.deepcopy(self.population)
        next(r for r in bad if r['sex']=='female' and r['age_start']==20)['age_end']=24
        with self.assertRaises(ValueError): female_exposures(bad)
        with self.assertRaises(ValueError): bin_predictions(self.fit['parameters'],{15:1})

    def test_invalid_parameters_and_domain(self):
        params=self.fit['parameters']
        for bad in ({},dict(params,extra=1),dict(params,linear=float('nan')),dict(params,quadratic=1),dict(params,log_scale=1000),dict(params,linear=True)):
            with self.assertRaises(ValueError): validate_parameters(bad)
        for age in (-1,float('inf'),float('nan'),True,'30'):
            with self.assertRaises(ValueError): fertility_rate(age,params)
        for age in (0,14.999,45,100000000): self.assertEqual(fertility_rate(age,params),0)
        for age in (15,30,44.999): self.assertTrue(0<fertility_rate(age,params)<math.inf)
        extreme={'log_scale':7.,'linear':5.,'quadratic':-10.}
        self.assertTrue(math.isfinite(fertility_rate(44.999,extreme)))
        bad=copy.deepcopy(self.rows);bad[1]['age_end']=20
        with self.assertRaises(ValueError): fit_fertility(bad,self.population)
        bad=copy.deepcopy(self.rows);bad[1]['births_per_1000_females']=True
        with self.assertRaises(ValueError): fit_fertility(bad,self.population)

    def test_assessment_fixed_comparisons_and_candidate_failure(self):
        report=evaluate_fertility(self.fit,fertility_year(2025))
        self.assertEqual(set(report['metrics']),set(self.fit['predeclared_comparisons']))
        self.assertTrue(report['candidate_failure'])
        self.assertIn('retrospective',report['assessment'])
        self.assertEqual(report['weights'],'fixed 2024 female population shares')
        before=copy.deepcopy(self.fit)
        report['predictions']['fitted_curve'][0]=999
        report['predictions']['2024_profile_persistence'][0]=999
        self.assertEqual(before,self.fit)

    def test_assessment_rejects_incomplete_or_inconsistent_fit_artifacts(self):
        changes=[('schema','wrong'),('train_year',2025),('age_starts',[15]),
                 ('predeclared_comparisons',['fitted_curve']),('flat_2024_mean',0.)]
        for name in ('predicted_2024','observed_2024','exposure_weights','exposures_2024'):
            changes += [(name,[]),(name,[1.]*5),(name,[True]*6),(name,[float('nan')]*6)]
        changes += [('exposure_weights',[1.]*6),('exposure_weights',[1/6]*6)]
        for field,value in changes:
            with self.subTest(field=field,value=value):
                artifact=copy.deepcopy(self.fit); artifact[field]=value
                with self.assertRaises(ValueError): evaluate_fertility(artifact,fertility_year(2025))

    def test_calibration_rejects_changed_normalized_data_before_writing(self):
        source=Path(__file__).resolve().parents[1]/'empirical/v20'
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'v20';shutil.copytree(source,root)
            names=('fertility_calibration.json','fitted_profile.json','fertility_assessment.json')
            before={name:(root/name).read_bytes() for name in names}
            rates=root/'fertility_rates.csv'
            rates.write_text(rates.read_text().replace('2024,15,19,12.6','2024,15,19,999'))
            # The source has 12.6 in this bin; make corruption explicit if it changes.
            self.assertNotEqual(rates.read_bytes(),(source/'fertility_rates.csv').read_bytes())
            with self.assertRaises(ValueError): run(root)
            self.assertEqual(before,{name:(root/name).read_bytes() for name in names})

    def test_calibration_regenerates_saved_artifacts_exactly(self):
        source=Path(__file__).resolve().parents[1]/'empirical/v20'
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'v20';shutil.copytree(source,root)
            run(root)
            for name in ('fertility_calibration.json','fitted_profile.json','fertility_assessment.json'):
                self.assertEqual((root/name).read_bytes(),(source/name).read_bytes(),name)

    def test_saved_profile_links_frozen_fit_provenance(self):
        root=Path(__file__).resolve().parents[1]/'empirical/v20'
        profile=json.loads((root/'fitted_profile.json').read_text())
        meta=profile['provenance']['fertility_calibration']
        raw=(root/meta['artifact']).read_bytes()
        self.assertEqual(meta['artifact_sha256'],hashlib.sha256(raw).hexdigest())
        fit=json.loads(raw)
        self.assertEqual(profile['fertility_parameters'],fit['parameters'])
        self.assertEqual(meta['train_year'],2024)
        self.assertEqual(meta['objective'],fit['objective'])
        self.assertEqual(meta['observation_operator'],fit['observation_operator'])
        self.assertIn('fitted interior',profile['provenance']['rate_status'])

    def test_runtime_parameters(self):
        from institutional_lab.empirical_demography import load_profile, project_months
        root=Path(__file__).resolve().parents[1]/'empirical/v20'
        profile=load_profile(root)
        fitted=replace(profile,fertility_parameters=self.fit['parameters'])
        self.assertNotEqual(project_months(profile,months=1),project_months(fitted,months=1))
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'profile.json';p.write_text(json.dumps(fitted.to_dict()))
            self.assertEqual(load_profile(p).fertility_parameters,self.fit['parameters'])
