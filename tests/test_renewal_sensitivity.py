from dataclasses import replace
import math
import unittest
from institutional_lab.demographic_replacement import from_profile,renewal
from institutional_lab.renewal_sensitivity import analyze,_mean_fraction
from institutional_lab.empirical_demography import load_profile
from institutional_lab.demographic_calibration import fertility_rate
from empirical.v20.replacement import ROOT


class SensitivityTests(unittest.TestCase):
    def test_mean_fraction(self):
        self.assertEqual(_mean_fraction(0),.5)
        for z in (.001,.099,.1,1,10,100):
            self.assertAlmostEqual(_mean_fraction(z)+_mean_fraction(-z),1,places=12)
            self.assertTrue(0<_mean_fraction(z)<1)

    def test_identities(self):
        s=analyze(load_profile(ROOT))
        self.assertAlmostEqual(sum(x['discounted_reproduction_share'] for x in s['fertility_bins']),1,places=13)
        self.assertAlmostEqual(sum(x['dr_d_log_fertility_multiplier'] for x in s['fertility_bins']),s['uniform_log_fertility_derivative'],places=13)
        # All reproductive births follow age10, so each first ten hazards
        # multiplies the entire kernel by the same survival factor.
        for row in s['female_mortality_years'][:10]:
            self.assertAlmostEqual(row['dr_d_annual_hazard'],-s['uniform_log_fertility_derivative'],places=13)
        exposure=[r['discounted_expected_hazard_exposure_years'] for r in s['female_mortality_years']]
        self.assertTrue(all(a>=b for a,b in zip(exposure,exposure[1:])))
        self.assertAlmostEqual(sum(exposure),s['discounted_mean_maternal_age_years'],places=12)
        self.assertAlmostEqual(sum(r['dr_d_annual_hazard'] for r in s['female_mortality_years']),-1,places=12)

    def test_all_table_fertility_and_mortality_finite_differences(self):
        p=load_profile(ROOT);s=analyze(p,steps_per_year=12);epsilon=1e-5
        for index,row in enumerate(s['fertility_bins']):
            results=[]
            for sign in (-1,1):
                rates=list(p.fertility_per_female_year);rates[index]*=math.exp(sign*epsilon)
                results.append(from_profile(replace(p,fertility_per_female_year=tuple(rates)))['intrinsic_rate_per_year'])
            self.assertAlmostEqual((results[1]-results[0])/(2*epsilon),row['dr_d_log_fertility_multiplier'],places=9)
        for age,row in enumerate(s['female_mortality_years']):
            results=[]
            for sign in (-1,1):
                q={k:list(v) for k,v in p.annual_qx.items()}
                h=-math.log1p(-q['female'][age]);q['female'][age]=-math.expm1(-(h+sign*epsilon))
                results.append(from_profile(replace(p,annual_qx=q))['intrinsic_rate_per_year'])
            self.assertAlmostEqual((results[1]-results[0])/(2*epsilon),row['dr_d_annual_hazard'],places=9)

    def test_fitted_bin_direction_is_not_parameter_direction(self):
        p=load_profile(ROOT);p=replace(p,fertility_parameters={'log_scale':4.5,'linear':0.,'quadratic':-1.})
        s=analyze(p,steps_per_year=12);rates=[]
        for i in range(600):
            age=(i+.5)/12
            rates.append(fertility_rate(age,p.fertility_parameters) if 15<=age<45 else p.fertility_per_female_year[int((age-10)//5)] if age>=10 else 0.)
        epsilon=1e-5
        for index,row in enumerate(s['fertility_bins']):
            results=[];start=10+5*index
            for sign in (-1,1):
                scaled=[v*math.exp(sign*epsilon) if start<=(i+.5)/12<start+5 else v for i,v in enumerate(rates)]
                results.append(renewal(p.annual_qx['female'][:50],scaled)['intrinsic_rate_per_year'])
            self.assertAlmostEqual((results[1]-results[0])/(2*epsilon),row['dr_d_log_fertility_multiplier'],places=9)

    def test_zero_and_guard(self):
        p=load_profile(ROOT)
        with self.assertRaises(ValueError):analyze(replace(p,fertility_per_female_year=(0.,)*8))
        with self.assertRaises(ValueError):analyze(p,steps_per_year=True)
