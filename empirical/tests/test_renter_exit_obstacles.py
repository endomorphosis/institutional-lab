from fractions import Fraction as F
from itertools import product
from pathlib import Path
import unittest

from empirical.renter_exit_obstacles import assay as a


class RenterObstacleTests(unittest.TestCase):
    def test_byte_replay(self):
        self.assertEqual(a.render(),Path(a.HERE/'report.json').read_text())

    def test_overlap_bounds_match_exhaustive_small_intervals(self):
        for r,s in ((100,900),(700,390),(404,191),(0,1000),(1000,1000)):
            b,c = a.rounded(r),a.rounded(s)
            oracle = [(x,m+n-x) for m,n in product(*(range(lo,hi+1) for lo,hi in (b,c)))
                      for x in range(max(0,m+n-a.SCALE),min(m,n)+1)]
            v = a.overlap_witnesses(b,c)
            for j,f in enumerate((lambda z:z[0],lambda z:a.SCALE-z[3])):
                expected = [F(fn(w[j] for w in oracle),a.SCALE) for fn in (min,max)]
                self.assertEqual([e['share'] for e in a.bounds_witnesses(v,f)],expected)

    def test_real_data_requires_either_gap_but_not_both_gap(self):
        r = a.report()
        self.assertEqual(r['almost_minus_moved']['either'][0],F(207,2000))
        lo,hi = r['almost_minus_moved']['both']
        self.assertLess(lo,0)
        self.assertGreater(hi,0)
        lo,hi = r['almost_share_within_moved_or_almost']
        self.assertLess(lo,F(227,610))
        self.assertGreater(hi,F(227,610))

    def test_validation(self):
        for n in (-1,1001,True,99.9):
            with self.assertRaises(ValueError):
                a.rounded(n)
        with self.assertRaises(ValueError):
            a.overlap_witnesses((1,0),(0,1))
        with self.assertRaises(ValueError):
            a.table(700,390,0,total=1000)
        with self.assertRaises(ValueError):
            a.status_projection({'moved':100,'almost':100,'other':100})
