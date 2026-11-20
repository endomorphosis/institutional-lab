from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest
from empirical.sipp_mobility.count_benchmark import benchmark,independent_distribution,PRIOR_HASH


def dec(x):return F(x['numerator'])/F(x['denominator'])


class CountBenchmarkTests(unittest.TestCase):
    def test_convolution_by_exhaustive_paths(self):
        ps=[F(1,4),F(2,3),0,1,F(1,2)]
        expected=[F()]*6
        for bits in product((0,1),repeat=5):
            mass=F(1)
            for bit,p in zip(bits,ps):mass*=p if bit else 1-p
            expected[sum(bits)]+=mass
        self.assertEqual(independent_distribution(ps),expected)
        self.assertEqual(sum(expected),1)

    def test_iid_exact_fit_and_scale(self):
        d=independent_distribution([F(1,7)]*11)
        out=benchmark(d,[F(1,7)]*11)
        for model in out['benchmarks'].values():
            self.assertTrue(all(dec(x)==0 for x in model['observed_minus_predicted'].values()))
        self.assertEqual(out,benchmark([x*13 for x in d],[F(13,7)]*11))
        self.assertIsNone(out['design_based_p_value'])

    def test_seasonality_and_clustered_counterexample(self):
        # Fixed two active months are independent degenerate Bernoulli signals.
        out=benchmark([0,0,1]+[0]*9,[1,1]+[0]*9)
        self.assertTrue(all(dec(x)==0 for x in out['benchmarks']['month_specific']['observed_minus_predicted'].values()))
        self.assertNotEqual(dec(out['benchmarks']['homogeneous']['observed_minus_predicted']['repeat']),0)
        # Shared all-or-none latent state has same marginals but different counts.
        out=benchmark([1]+[0]*10+[1],[1]*11)
        self.assertGreater(dec(out['benchmarks']['month_specific']['observed_minus_predicted']['factorial_second']),0)
        self.assertEqual(dec(out['moments']['mean']),F(11,2))

    def test_guards(self):
        for counts,months in [([0]*12,[0]*11),([1]*11,[1]*11),([1]*12,[-1]*11),([1.0]*12,[1]*11),([1]+[0]*11,[1]*11)]:
            with self.assertRaises(ValueError):benchmark(counts,months)
        for ps in ([],[F(2)],[.5],[True]):
            with self.assertRaises(ValueError):independent_distribution(ps)

    def test_retained_arithmetic(self):
        root=Path(__file__).resolve().parents[2]
        r=json.loads((root/'validation/sipp_count_benchmark/report.json').read_text())
        self.assertEqual(r['prior_receipt_sha256'],PRIOR_HASH)
        self.assertEqual(r['result'],benchmark([dec(x) for x in r['count_weight_mass']], [dec(x) for x in r['month_weight_mass']]))
        self.assertEqual(sum(r['count_people']),r['domain_people'])
