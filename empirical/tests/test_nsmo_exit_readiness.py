from fractions import Fraction as F
from itertools import product
import unittest

from empirical.nsmo_exit_readiness import assay as a


class NSMOExitReadinessTests(unittest.TestCase):
    def test_pinned_exact_report(self):
        self.assertEqual(a.render(),(a.HERE/'report.json').read_text())

    def test_joint_rounding_matches_grid_oracle_even_if_display_does_not_sum_to_100(self):
        for displayed in ((30,3,43,23),(28,7,41,24),(29,6,41,25),(50,0,25,25)):
            with self.subTest(displayed=displayed):
                possibilities = [v for v in product(*(range(max(0,2*x-1),min(200,2*x+1)+1)
                                                       for x in displayed)) if sum(v)==200]
                calculated = a.scenarios(displayed)
                explicit = [F(b,m+b) for m,b,_,_ in possibilities]
                unsure = [F(b+block,m+b+able+block)
                          for m,b,_,u in possibilities
                          for able in range(u+1) for block in range(u+1-able)]
                for field,want in [('blocked_among_explicit_willing_rounding',explicit),
                                   ('blocked_if_unsure_may_be_reclassified',unsure)]:
                    bds = calculated[field]
                    self.assertEqual([x['share'] for x in bds],[min(want),max(want)])
                    self.assertTrue(all(x['witness_half_pp'] in possibilities for x in bds))

    def test_2024_conditioning_and_overlap(self):
        row = a.report()['comparisons'][-1]
        self.assertEqual(row['purchase']['blocked_among_explicit_willing_from_display'],F(1,11))
        self.assertEqual(row['refinance']['blocked_among_explicit_willing_from_display'],F(1,5))
        for y,x in enumerate(a.report()['comparisons'],2021):
            gap = x['refinance_minus_purchase_bounds']
            self.assertEqual(gap['blocked_among_explicit_willing_rounding'][0]>0,y>=2022)
            lo,hi=gap['blocked_if_unsure_may_be_reclassified']
            self.assertLess(lo,0)
            self.assertGreater(hi,0)

    def test_reject_withheld_incomplete_inconsistent_or_ambiguous_inputs(self):
        raw=(a.HERE/'appendix_d_table48.csv').read_bytes()
        for b in (raw.replace(b',30,3,43,23',b',30,NA,43,23'),
                  raw.replace(b',30,3,43,23',b',30,9,43,23'),
                  raw+raw.splitlines()[-1]+b'\n', b'\n'.join(raw.splitlines()[:-1])):
            with self.assertRaises(ValueError):
                a.load(b)
        with self.assertRaises(ValueError):
            a.scenarios((0,0,75,25))
