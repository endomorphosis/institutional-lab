import json
import math
from pathlib import Path
import tempfile
import unittest
from dataclasses import replace
from institutional_lab.empirical_demography import (
    DemographyConfig, DemographyProfile, annual_q_to_hazard,
    load_profile, project_months, survival_and_exposure,
)

ROOT = Path(__file__).resolve().parents[1]


def profile(age=25, sex='female', n=1000., rate=.1, q=0.):
    counts={s:[0.]*101 for s in ('male','female')}
    counts[sex][age]=n
    return DemographyProfile(counts,{s:[q]*100+[1.] for s in counts},
                             {s:2. for s in counts},(.0,.0,.0,rate,.0,.0,.0,.0))


class EmpiricalDemographyTests(unittest.TestCase):
    def test_hazard_annual_survival(self):
        h=annual_q_to_hazard(.2)
        n,e=survival_and_exposure(100,h,1)
        self.assertAlmostEqual(n,80)
        self.assertAlmostEqual(e,20/h)
        self.assertAlmostEqual(survival_and_exposure(n,h,1)[0],64)
        self.assertAlmostEqual(survival_and_exposure(100,h,1/12)[0]**12/100**11,80)

    def test_terminal_not_annual_probability(self):
        with self.assertRaises(ValueError): annual_q_to_hazard(1)
        p=profile(age=100,rate=0)
        r=project_months(p)
        self.assertAlmostEqual(r['final_population'],1000*math.exp(-.5),places=8)
        self.assertGreater(r['final_population'],0)

    def test_birth_denominator_and_ledger(self):
        r=project_months(profile())
        self.assertAlmostEqual(r['births'],100.)
        self.assertAlmostEqual(r['final_population'],1100.)
        self.assertAlmostEqual(r['deaths'],0.)
        self.assertAlmostEqual(r['stock_balance_residual'],0.,places=8)
        self.assertAlmostEqual(r['births_by_reporting_age_bin']['25-29'],100.)
        female_exposure=sum(r['person_years_age_sex']['female'][25:30])
        self.assertAlmostEqual(r['births'],female_exposure*.1)
        self.assertAlmostEqual(project_months(profile(sex='male'))['births'],0.)

    def test_birth_sex_split(self):
        r=project_months(profile(),config=DemographyConfig(newborn_female_fraction=.3,newborn_sex_basis='declared test assumption'))
        self.assertAlmostEqual(r['population_age_sex']['female'][0],30.)
        self.assertAlmostEqual(r['population_age_sex']['male'][0],70.)

    def test_aging_and_initial_counts_not_radix(self):
        r=project_months(profile(age=40,rate=0))
        self.assertAlmostEqual(r['population_age_sex']['female'][41],1000.)
        self.assertAlmostEqual(r['initial_population'],1000.)
        self.assertEqual(r['population_age_sex']['female'][40],0.)
        r=project_months(profile(age=99,rate=0))
        self.assertGreater(r['population_age_sex']['female'][100],0.)
        self.assertEqual(r['population_age_sex']['female'][99],0.)

    def test_deaths_exposure_and_balance(self):
        r=project_months(profile(q=.2))
        self.assertAlmostEqual(sum(r['deaths_age_sex']['female'][25:30]),200.)
        self.assertAlmostEqual(r['births'],.1*sum(r['person_years_age_sex']['female'][25:30]))
        self.assertAlmostEqual(r['stock_balance_residual'],0.,places=8)
        self.assertAlmostEqual(sum(sum(x) for x in r['deaths_age_sex'].values()),r['deaths'])
        self.assertTrue(all(abs(x['stock_balance_residual'])<1e-8 for x in r['monthly_history']))

    def test_zero_months_and_resolution(self):
        p=profile()
        self.assertEqual(project_months(p,0)['births'],0.)
        self.assertAlmostEqual(project_months(p,0)['final_population'],1000.)
        for k in (12,24,48):
            r=project_months(p,config=DemographyConfig(steps_per_year=k))
            self.assertAlmostEqual(r['births'],100.)
            self.assertEqual(len(r['monthly_history']),12)

    def test_validation(self):
        for q in (-.1,1,float('nan'),True):
            with self.assertRaises(ValueError): annual_q_to_hazard(q)
        with self.assertRaises(ValueError): DemographyConfig(tail_policy='annual_qx')
        with self.assertRaises(ValueError): DemographyConfig(steps_per_year=1)
        with self.assertRaises(ValueError): DemographyConfig(newborn_sex_basis='')
        with self.assertRaises(ValueError): DemographyConfig(newborn_female_fraction=.5)
        with self.assertRaises(ValueError): project_months(profile(),months=-1)
        with self.assertRaises(ValueError): project_months(profile(),config=DemographyConfig(start_date='2024-01-01'))
        with self.assertRaises(ValueError): replace(profile(),population={'female':[1.]*101})

    def test_birthday_splits_exposure_and_fertility(self):
        p=profile(age=29)
        r=project_months(p,1)
        # One of twelve uniform midpoint cohorts turns thirty halfway through
        # the month; only its pre-birthday exposure uses the 25-29 rate.
        self.assertAlmostEqual(r['person_years_age_sex']['female'][30],1000/12/24)
        self.assertAlmostEqual(r['births'],.1*(1000/12-1000/12/24))

    def test_birthday_splits_age_specific_mortality(self):
        p=profile(age=29)
        q={s:list(v) for s,v in p.annual_qx.items()}
        q['female'][29]=.2; q['female'][30]=.4
        p=replace(p,annual_qx=q)
        r=project_months(p,1)
        h29,h30=annual_q_to_hazard(.2),annual_q_to_hazard(.4)
        old_survivors,old_exposure=survival_and_exposure(1000*11/12,h29,1/12)
        birthday_survivors,birthday_exposure=survival_and_exposure(1000/12,h29,1/24)
        new_survivors,new_exposure=survival_and_exposure(birthday_survivors,h30,1/24)
        self.assertAlmostEqual(r['population_age_sex']['female'][29],old_survivors)
        self.assertAlmostEqual(r['population_age_sex']['female'][30],new_survivors)
        self.assertAlmostEqual(r['person_years_age_sex']['female'][29],old_exposure+birthday_exposure)
        self.assertAlmostEqual(r['person_years_age_sex']['female'][30],new_exposure)
        self.assertAlmostEqual(r['births'],.1*(old_exposure+birthday_exposure))

    def test_midpoint_newborn_survival_and_exposure(self):
        p=profile()
        q={s:list(v) for s,v in p.annual_qx.items()}
        for sex in q: q[sex][0]=.2
        r=project_months(replace(p,annual_qx=q),12)
        h=annual_q_to_hazard(.2)
        expected_survivors=sum(100/12*math.exp(-h*(i+.5)/12) for i in range(12))
        expected_exposure=(100-expected_survivors)/h
        self.assertAlmostEqual(sum(r['population_age_sex'][s][0] for s in q),expected_survivors)
        self.assertAlmostEqual(sum(r['person_years_age_sex'][s][0] for s in q),expected_exposure)
        self.assertAlmostEqual(r['deaths'],100-expected_survivors)
        self.assertAlmostEqual(r['births'],100.)

    def test_tail_reporting_proxy_and_excluded_denominator(self):
        p=replace(profile(age=49),fertility_per_female_year=(0.,)*7+(.1,))
        r=project_months(p,12)
        self.assertAlmostEqual(r['births'],50.)
        self.assertAlmostEqual(r['births_by_reporting_age_bin']['45-49'],50.)
        self.assertEqual(project_months(replace(p,population=profile(age=50).population))['births'],0.)

    def test_timestep_convergence(self):
        p=load_profile(ROOT/'empirical/v20')
        rs=[project_months(p,12,DemographyConfig(steps_per_year=k)) for k in (12,24,48)]
        for key in ('births','deaths'):
            coarse=abs(rs[0][key]-rs[1][key]); fine=abs(rs[1][key]-rs[2][key])
            self.assertLess(fine,coarse*.3)
            self.assertLess(abs(rs[0][key]-rs[2][key]),1.)

    def test_fitted_surface_drives_births_and_keeps_edges(self):
        params=dict(log_scale=math.log(200),linear=0.,quadratic=0.)
        p=replace(profile(),fertility_parameters=params)
        self.assertAlmostEqual(project_months(p)['births'],200.)
        self.assertEqual(project_months(p)['applied_fertility_parameters'],params)
        edge=replace(profile(age=49),fertility_parameters=params,
                     fertility_per_female_year=(0.,)*7+(.1,))
        self.assertAlmostEqual(project_months(edge)['births'],50.)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'fitted.json'; path.write_text(json.dumps(p.to_dict()))
            loaded=project_months(load_profile(path)); original=project_months(p)
            loaded.pop("verification"); original.pop("verification")
            self.assertEqual(loaded,original)
        with self.assertRaises(ValueError): replace(p,fertility_parameters={'log_scale':0.})

    def test_terminal_boolean_rejected(self):
        p=profile(); q={s:list(v) for s,v in p.annual_qx.items()}; q['female'][-1]=True
        with self.assertRaises(ValueError): replace(p,annual_qx=q)

    def test_profile_roundtrip(self):
        p=profile()
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'profile.json'; path.write_text(json.dumps(p.to_dict()))
            r=project_months(load_profile(path))
        original=project_months(p); r.pop("verification"); original.pop("verification")
        self.assertEqual(r,original)

    def test_exports_are_detached(self):
        p=replace(profile(),provenance={'nested':{'values':[1]}},
                  fertility_parameters=dict(log_scale=1.,linear=0.,quadratic=0.))
        exported=p.to_dict()
        exported['population']['female'][25]=3
        exported['provenance']['nested']['values'][0]=9
        exported['fertility_parameters']['linear']=2.
        self.assertEqual(p.population['female'][25],1000.)
        self.assertEqual(p.provenance['nested']['values'],[1])
        self.assertEqual(p.fertility_parameters['linear'],0.)
        report=project_months(p,0)
        report['provenance']['nested']['values'][0]=8
        report['applied_fertility_parameters']['linear']=3.
        report['verification']['source_status']='fake'
        self.assertEqual(p.provenance['nested']['values'],[1])
        self.assertEqual(p.fertility_parameters['linear'],0.)
        self.assertEqual(p._verification['source_status'],'supplied_unverified')

    def test_constructor_detaches_caller_inputs(self):
        original=profile()
        counts={s:list(v) for s,v in original.population.items()}
        metadata={'nested':[1]}
        coefficients=dict(log_scale=1.,linear=0.,quadratic=0.)
        p=replace(original,population=counts,provenance=metadata,fertility_parameters=coefficients)
        counts['female'][25]=0.
        metadata['nested'][0]=2
        coefficients['linear']=1.
        self.assertEqual(project_months(p,0)['initial_population'],1000.)
        self.assertEqual(p.provenance,{'nested':[1]})
        self.assertEqual(p.fertility_parameters['linear'],0.)

    def test_nested_mutation_cannot_retain_verified_status(self):
        for field, mutate in (
                ('population', lambda p:p.population.update(female=[0.]*101)),
                ('annual_qx', lambda p:p.annual_qx.update(female=[0.]*100+[1.])),
                ('provenance', lambda p:p.provenance.update(rate_status='changed'))):
            with self.subTest(field=field):
                p=load_profile(ROOT/'empirical/v20')
                mutate(p)
                with self.assertRaisesRegex(ValueError,'modified after validation'): project_months(p,0)
                with self.assertRaisesRegex(ValueError,'modified after validation'): p.to_dict()
        p=replace(profile(),fertility_parameters=dict(log_scale=1.,linear=0.,quadratic=0.))
        p.fertility_parameters['linear']=2.
        with self.assertRaisesRegex(ValueError,'modified after validation'): project_months(p,0)

    def test_supplied_coefficients_are_not_automatically_estimates(self):
        p=replace(profile(),fertility_parameters=dict(log_scale=1.,linear=0.,quadratic=0.))
        report=project_months(p,0)
        self.assertEqual(report['evidence']['estimated'],[])
        self.assertTrue(any('without an estimation provenance' in s for s in report['evidence']['supplied']))
        self.assertEqual(project_months(replace(p,provenance={'fertility_calibration':{}}),0)['evidence']['estimated'],[])
        fitted=load_profile(ROOT/'empirical/v20/fitted_profile.json')
        self.assertIn('provenance-asserted',project_months(fitted,0)['evidence']['estimated'][0])

    def test_population_total_must_be_finite(self):
        p=replace(profile(),population={s:[1e308]*101 for s in ('male','female')})
        with self.assertRaisesRegex(ValueError,'total population'): project_months(p,0)

    def test_json_seal_and_provenance_status(self):
        self.assertEqual(project_months(profile(),0)['evidence']['observed'],[])
        p=load_profile(ROOT/'empirical/v20')
        self.assertEqual(project_months(p,0)['verification']['source_status'],'original_bytes_verified_against_manifest')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'p.json'; data=p.to_dict(); path.write_text(json.dumps(data))
            report=project_months(load_profile(path),0)
            self.assertEqual(report['verification']['source_status'],'source_asserted_not_reverified')
            self.assertEqual(report['verification']['payload_integrity'],'checksum_verified')
            self.assertEqual(report['evidence']['observed'],[])
            data['population']['female']=list(data['population']['female'])
            data['population']['female'][25]+=1
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError): load_profile(path)
            del data['payload_sha256']; path.write_text(json.dumps(data))
            self.assertEqual(load_profile(path)._verification['payload_integrity'],'unsealed')

    def test_manifest_path_containment(self):
        source=ROOT/'empirical/v20'
        with tempfile.TemporaryDirectory() as d:
            path=Path(d); manifest=json.loads((source/'source_manifest.json').read_text())
            for name in ('../escape','/tmp/escape'):
                manifest['sources'][0]['filename']=name
                (path/'source_manifest.json').write_text(json.dumps(manifest))
                with self.assertRaises(ValueError): load_profile(path)
            outside=path/'outside'; outside.mkdir(); inner=path/'inner'; inner.mkdir()
            (inner/'escape').symlink_to(outside,target_is_directory=True)
            manifest['sources'][0]['filename']='escape/file.csv'
            (inner/'source_manifest.json').write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): load_profile(inner)

    def test_actual_source_driven_smoke(self):
        p=load_profile(ROOT/'empirical/v20')
        self.assertGreater(sum(sum(v) for v in p.population.values()),300_000_000)
        self.assertNotEqual(p.annual_qx['female'],p.annual_qx['male'])
        r=project_months(p,12)
        self.assertTrue(2_000_000<r['births']<5_000_000)
        self.assertTrue(1_000_000<r['deaths']<5_000_000)
        self.assertLess(abs(r['stock_balance_residual']),.001)
        altered=replace(p,fertility_per_female_year=tuple(x*.5 for x in p.fertility_per_female_year))
        self.assertAlmostEqual(project_months(altered,12)['births'],r['births']*.5,places=6)
        self.assertEqual(r,project_months(p,12))
        self.assertIn('source_manifest',r['provenance'])


if __name__=='__main__': unittest.main()
