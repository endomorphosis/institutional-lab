from dataclasses import replace
import math
import unittest
from institutional_lab.reproductive_value import analyze,_exprel2
from institutional_lab.empirical_demography import load_profile
from empirical.v20.replacement import ROOT


class ValueTests(unittest.TestCase):
    def test_direct_tail_integral_at_birthdays(self):
        p=load_profile(ROOT);s=analyze(p,steps_per_year=12);r=s['intrinsic_rate_per_year'];f=1000/2045
        # Independently integrate whole annual table intervals forward from
        # each starting birthday, without the backward recurrence/helper.
        for age in range(50):
            survival=1.;expected=0.
            for t in range(age,50):
                h=-math.log1p(-p.annual_qx['female'][t]);g=h+r
                rate=p.fertility_per_female_year[(t-10)//5] if t>=10 else 0.
                integral=-math.expm1(-g)/g if g else 1.
                expected+=survival*math.exp(-r*(t-age))*f*rate*integral
                survival*=1-p.annual_qx['female'][t]
            self.assertAlmostEqual(s['ages'][age]['value_at_birthday'],expected,places=12)

    def test_age_average_quadrature_and_resolution(self):
        p=load_profile(ROOT);s=analyze(p,steps_per_year=12);fine=analyze(p,steps_per_year=48)
        for age in range(50):
            a=s['ages'][age];b=fine['ages'][age]
            self.assertAlmostEqual(a['uniform_within_age_mean_value'],b['uniform_within_age_mean_value'],places=12)
            # Simpson integrates the independent within-year conditional formula.
            g=-math.log1p(-p.annual_qx['female'][age])+s['intrinsic_rate_per_year']
            rate=p.fertility_per_female_year[(age-10)//5] if age>=10 else 0.
            end=s['ages'][age+1]['value_at_birthday']
            def value(u):
                remaining=1-u
                return math.exp(-g*remaining)*end+(1000/2045)*rate*(-math.expm1(-g*remaining)/g if g else remaining)
            n=100
            integral=(value(0)+value(1)+sum((4 if i%2 else 2)*value(i/n) for i in range(1,n)))/(3*n)
            self.assertAlmostEqual(a['uniform_within_age_mean_value'],integral,places=12)

    def test_population_scale_and_zero(self):
        p=load_profile(ROOT);a=analyze(p)
        scaled=replace(p,population={sex:[2*x for x in rows] for sex,rows in p.population.items()})
        b=analyze(scaled)
        self.assertEqual(b['total_reproductive_value'],2*a['total_reproductive_value'])
        self.assertEqual(b['mean_value_per_current_female'],a['mean_value_per_current_female'])
        empty=replace(p,population={sex:[0.]*101 for sex in p.population})
        c=analyze(empty);self.assertEqual(c['total_reproductive_value'],0)
        self.assertIsNone(c['mean_value_per_current_female'])
        for row in a['ages'][50:]:self.assertEqual(row['population_weighted_value'],0)
        self.assertAlmostEqual(a['newborn_value'],1,places=12)

    def test_cancellation_safe_second_integral(self):
        self.assertEqual(_exprel2(0),.5)
        for z in (-.09,-1e-9,1e-9,.09):
            # Direct Taylor expansion with factorial coefficients.
            expected=sum(z**i/math.factorial(i+2) for i in range(20))
            self.assertAlmostEqual(_exprel2(z),expected,places=15)

    def test_guards(self):
        p=load_profile(ROOT)
        with self.assertRaises(ValueError):analyze(p,steps_per_year=True)
        with self.assertRaises(ValueError):analyze(replace(p,fertility_per_female_year=(0.,)*8))
        p.population['female']=(0.,)*101
        with self.assertRaises(ValueError):analyze(p)
