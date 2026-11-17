"""Executable bridge to cleared-count inequalities, not formal Python refinement."""
from fractions import Fraction as F
import random
import unittest
from empirical.residential_mobility.roster_bounds import expand_interval


class RosterEnvelopeBridgeTests(unittest.TestCase):
    def test_exhaustive_count_completions_match_cleared_inequalities(self):
        for n in range(6):
            for u in range(6):
                for low in range(n+1):
                    for high in range(low,n+1):
                        result=expand_interval({'lower_count':low,'upper_count':high},n,u)
                        for x in range(low,high+1):
                            for m in range(u+1):
                                for y in range(m+1):
                                    # The same denominator-cleared inequalities as Lean.
                                    self.assertLessEqual(low*(n+m),(x+y)*(n+u))
                                    self.assertLessEqual((x+y)*(n+u),(high+u)*(n+m))
                                    if n+m:
                                        self.assertGreater(n+u,0)
                                        share=F(x+y,n+m)
                                        self.assertLessEqual(F(result['lower_share_exact']),share)
                                        self.assertGreaterEqual(F(result['upper_share_exact']),share)
                                    elif not n+u:
                                        self.assertIsNone(result['lower_share_exact'])
                                        self.assertIsNone(result['upper_share_exact'])

    def test_large_integer_counts_and_attaining_relaxed_completions(self):
        rng=random.Random(1722)
        for _ in range(200):
            n=rng.randrange(10**30);u=rng.randrange(10**30)
            low=rng.randrange(n+1);high=rng.randrange(low,n+1)
            result=expand_interval({'lower_count':low,'upper_count':high},n,u)
            self.assertEqual(F(result['lower_share_exact']),F(low,n+u))
            self.assertEqual(F(result['upper_share_exact']),F(high+u,n+u))
            m=rng.randrange(u+1);y=rng.randrange(m+1);x=rng.randrange(low,high+1)
            self.assertLessEqual(low*(n+m),(x+y)*(n+u))
            self.assertLessEqual((x+y)*(n+u),(high+u)*(n+m))

    def test_invalid_population_premise_is_rejected_not_proved(self):
        # h=2 > n=1 violates the upper endpoint inequality for m=0,u=1.
        self.assertGreater((2+0)*(1+1),(2+1)*(1+0))
        with self.assertRaises(ValueError):
            expand_interval({'lower_count':0,'upper_count':2},1,1)

    def test_zero_known_optional_only_needs_nonempty_condition(self):
        result=expand_interval({'lower_count':0,'upper_count':0},0,1)
        self.assertEqual(result,{'lower_share_exact':'0','upper_share_exact':'1'})
        # For m=0 both cross-products vanish, but no completed share exists.
        self.assertEqual(0*(0+0),0)
        self.assertEqual((0+0)*(0+1),0)
        self.assertEqual(F(result['lower_share_exact']),F(0,1))
        self.assertEqual(F(result['upper_share_exact']),F(1,1))
