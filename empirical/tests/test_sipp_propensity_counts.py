import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.propensity_counts import evaluate, fit, summarize


class StablePropensityCountsTests(unittest.TestCase):
    def test_matches_exhaustive_conditional_paths(self):
        rates = [F(1, 5), F(1, 4), F(1, 3)] + [0]*8
        joint = 2 * sum((rates[i]*rates[j] for i in range(3) for j in range(i+1,3)), F())
        expected = [F(1,2)] + [F()]*11
        for bits in product((0, 1), repeat=3):
            mass = F(1,2)
            for bit, q in zip(bits, rates):
                mass *= 2*q if bit else 1-2*q
            expected[sum(bits)] += mass
        self.assertEqual(fit(rates, joint)[:2], (2, expected))

    def test_targets_cannot_refit_matching_first_and_second(self):
        rates = [F(1,4)]*3 + [0]*8
        pairs = F(3,16)
        _, pmf, bound = fit(rates, pairs)
        # Exchangeable within the first three months, so these preserve each q.
        delta = [F(-1,64), F(3,64), F(-3,64), F(1,64)] + [0]*8
        higher = summarize(rates, pairs, [p+d for p,d in zip(pmf,delta)])
        lower = summarize(rates, pairs, [p-d for p,d in zip(pmf,delta)])
        self.assertEqual(higher['fit'], lower['fit'])
        self.assertEqual(higher['comparisons']['stable_two_point']['distribution'],
                         lower['comparisons']['stable_two_point']['distribution'])
        self.assertGreater(bound, 0)
        self.assertFalse(higher['observed_below_stable_class_plugin_bound'])
        self.assertTrue(lower['observed_below_stable_class_plugin_bound'])

    def test_edge_cases(self):
        for rates,pair in [([0]*11,0),([1]+[0]*10,0),([F(1,2)]*11,0),
                           ([F(1,2)]*11,50),([.5]*11,1),([F(1,2)]*11,-1)]:
            with self.assertRaises(ValueError):
                fit(rates,pair)
        m, pmf, bound = fit([1,1]+[0]*9,1)
        self.assertEqual((m,pmf[2],bound),(1,1,0))
        with self.assertRaisesRegex(ValueError,'moment disagrees'):
            summarize([1,1]+[0]*9,1,[1]+[0]*11)

    def test_frozen_receipts_and_reproduction(self):
        root = Path(__file__).resolve().parents[2]
        self.assertEqual(evaluate(),json.loads((root/'validation/sipp_propensity_counts/report.json').read_text()))
        with tempfile.TemporaryDirectory() as d:
            fake=Path(d)
            folder=fake/'validation'/'sipp_count_benchmark'
            folder.mkdir(parents=True)
            (folder/'report.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'frozen receipt changed'):
                evaluate(fake)
