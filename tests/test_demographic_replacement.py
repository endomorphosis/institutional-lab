from dataclasses import replace
import math
import unittest
from institutional_lab.demographic_replacement import renewal,from_profile
from institutional_lab.empirical_demography import load_profile
from empirical.v20.replacement import ROOT


class ReplacementTests(unittest.TestCase):
    def test_exact_zero_growth_uniform_fertility(self):
        for k in (1,12,48):
            r=renewal([0.]*50,[.02]*(50*k),steps_per_year=k,female_fraction=1)
            self.assertAlmostEqual(r['net_reproduction'],1.,places=13)
            self.assertAlmostEqual(r['intrinsic_rate_per_year'],0.,places=13)

    def test_constant_hazard_analytic_integral(self):
        h=.03;q=-math.expm1(-h);rate=.08;female=.5
        r=renewal([q]*50,[rate]*600,female_fraction=female)
        self.assertAlmostEqual(r['net_reproduction'],female*rate*(-math.expm1(-50*h))/h,places=13)
        combined=h+r['intrinsic_rate_per_year']
        integral=female*rate*(-math.expm1(-50*combined))/combined
        self.assertAlmostEqual(integral,1.,places=13)

    def test_monotonic_and_sex_fraction(self):
        rates=[0.]*120+[.08]*480
        base=renewal([.01]*50,rates)
        lower=renewal([.02]*50,rates)
        higher=renewal([.01]*50,[2*x for x in rates])
        half=renewal([.01]*50,rates,female_fraction=500/2045)
        self.assertLess(lower['intrinsic_rate_per_year'],base['intrinsic_rate_per_year'])
        self.assertGreater(higher['intrinsic_rate_per_year'],base['intrinsic_rate_per_year'])
        self.assertAlmostEqual(half['net_reproduction'],base['net_reproduction']/2)
        self.assertLess(half['intrinsic_rate_per_year'],base['intrinsic_rate_per_year'])

    def test_zero_and_underflow(self):
        zero=renewal([0.]*50,[0.]*600)
        self.assertEqual(zero['net_reproduction'],0)
        self.assertIsNone(zero['intrinsic_rate_per_year'])
        severe=renewal([1-1e-15]*50,[0.]*588+[.01]*12)
        self.assertTrue(math.isfinite(severe['log_net_reproduction']))
        self.assertTrue(math.isfinite(severe['intrinsic_rate_per_year']))
        self.assertAlmostEqual(severe['renewal_residual'],0.,places=10)
        self.assertIsNone(severe['replacement_fertility_multiplier'])

    def test_bad_inputs(self):
        for q,r,kw in [([0]*49,[0]*600,{}),([0]*50,[0]*599,{}),
                       ([True]*50,[0]*600,{}),([1.]*50,[0]*600,{}),
                       ([0]*50,[float('nan')]*600,{}),([0]*50,[True]*600,{}),
                       ([0]*50,[0]*600,{'female_fraction':0}),([0]*50,[0]*600,{'steps_per_year':True})]:
            with self.assertRaises(ValueError):renewal(q,r,**kw)

    def test_population_independence_and_seal(self):
        p=load_profile(ROOT);a=from_profile(p)
        changed=replace(p,population={s:[n*2 for n in counts] for s,counts in p.population.items()})
        self.assertEqual(a,from_profile(changed))
        p.annual_qx['female']=(.9,)+p.annual_qx['female'][1:]
        with self.assertRaises(ValueError):from_profile(p)
