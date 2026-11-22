from fractions import Fraction as Q
import hashlib
from pathlib import Path
import tempfile
import unittest

from empirical.irs_county_mobility.origin_bounds import classify, county, exterior_bounds, source_rows


class OriginBoundsTests(unittest.TestCase):
    def test_no_routes_resolves_to_no_loss_upper(self):
        b = exterior_bounds(400, (), Q(9, 10))
        self.assertEqual(b, dict(covered=0, remainder=400, lower=360, upper=400))

    def test_known_same_county_mass_tightens_upper(self):
        a = exterior_bounds(30, [(25, 0)], Q(2, 3))
        b = exterior_bounds(30, [(25, 175)], Q(2, 3))
        self.assertEqual(a["lower"], b["lower"])
        self.assertEqual(a["upper"], 30)
        self.assertEqual(b["upper"], Q(515, 23))

    def test_bounds_enclose_all_small_feasible_partitions(self):
        k = Q(2, 3)
        b = exterior_bounds(5, [(2, 3), (1, 2)], k)
        for d0 in range(3, 10):
            for d1 in range(2, 9):
                for d2 in range(0, 8):
                    values = [k*a*(a+d)/(k*a+d) for a, d in [(2,d0), (1,d1), (2,d2)]]
                    self.assertLessEqual(b["lower"], sum(values))
                    self.assertLessEqual(sum(values), b["upper"])

    def test_reject_bad_parameters(self):
        for total, pairs, k in ((1, [(2,1)], Q(1,2)), (2, [(1,-1)], Q(1,2)),
                                (2, [(False,1)], Q(1,2)), (2, [], .5), (2, [], Q(1))):
            with self.assertRaises(ValueError):
                exterior_bounds(total, pairs, k)

    def test_ties_are_not_strict_choices(self):
        for lo, hi in ((0,0), (0,1), (-1,0), (-1,1)):
            self.assertEqual(classify(lo, hi), "sign_not_certified")
        self.assertEqual(classify(-2, -1), "reform")
        self.assertEqual(classify(1, 2), "extract")

    def test_county_excludes_aggregates_and_territories(self):
        self.assertTrue(all(map(county, ["41051", "11001", "02020", "09110"])))
        self.assertFalse(any(map(county, ["97101", "72001", "41000", "xx001", ""])))

    def test_source_direction_and_noncounty_rows(self):
        head = "y1_statefips,y1_countyfips,y2_statefips,y2_countyfips,n1\n"
        rows = "41,005,41,005,100\n41,005,41,051,26\n41,005,97,001,1\n41,051,41,051,500\n"
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)/"s.csv"
            p.write_text(head+rows)
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(source_rows(p,"outflow",digest,{"41051"}),
                             ({"41005":100}, {("41005","41051"):26}))
            with self.assertRaisesRegex(ValueError, "layout"):
                source_rows(p,"inflow",digest,{"41051"})
            with self.assertRaisesRegex(ValueError, "checksum"):
                source_rows(p,"outflow","bad",{"41051"})
