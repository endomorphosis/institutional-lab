import csv
from fractions import Fraction
from io import StringIO
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from empirical.parcoursup_aid_timing import benchmark as b


def stream(rows):
    out = StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow((*b.NUM, "session", b.KEY))
    w.writerows(rows)
    out.seek(0)
    return out


class AidTimingTest(unittest.TestCase):
    def test_published_envelopes(self):
        report = json.loads((Path(b.__file__).parent / "report.json").read_text())
        self.assertEqual(report["profile"], dict(rows=14252, columns=118,
                                                groups=[99070, 386180, 175502]))
        opening = report["cutoffs"]["opening"]
        end = report["cutoffs"]["pre_main_end"]
        self.assertEqual(opening["formation"]["lower"], [2851, 223222, 29264])
        self.assertEqual(opening["formation"]["upper"], [82285, 82166, 90886])
        self.assertEqual(end["formation"]["gap"],
                         ["-1915345103/3825885260", "668038293/3825885260"])
        self.assertEqual(end["formation_signs"], dict(positive=0, negative=0,
                                                      zero=2732, includes_zero=9548,
                                                      unsupported=1972))

    def test_feasible_and_sharp(self):
        for groups in product(range(4), repeat=3):
            b_count, n_count, _ = groups
            outcomes = list(product(*(range(g+1) for g in groups)))
            for e in range(sum(groups)+1):
                small, large = b.witnesses(groups,e)
                allowed = {z for z in outcomes if sum(z) == e}
                self.assertIn(tuple(small),allowed)
                self.assertIn(tuple(large),allowed)
                if b_count and n_count:
                    differences = [Fraction(x,b_count)-Fraction(y,n_count)
                                   for x,y,_ in allowed]
                    self.assertEqual((b.contrast(groups,small),b.contrast(groups,large)),
                                     (min(differences),max(differences)))
                    if 0 < e < sum(groups):
                        self.assertLess(min(differences),0)
                        self.assertGreater(max(differences),0)

    def test_nested_both_witnesses(self):
        for groups in product(range(4), repeat=3):
            for e in range(sum(groups)):
                for lower, higher in zip(b.witnesses(groups,e),b.witnesses(groups,e+1)):
                    self.assertTrue(all(x <= y for x,y in zip(lower,higher)))

    def test_formation_and_pooled_constraints(self):
        rows = [((2,2,0),(0,0,0)), ((2,2,0),(4,4,4))]
        first = b.summarize(8,rows)["cutoffs"]["opening"]
        self.assertEqual(first["formation"]["gap"], ["0","0"])
        self.assertEqual(first["pooled"]["gap"], ["-1","1"])
        self.assertEqual(first["formation_signs"]["zero"], 2)

    def test_zero_denominator_not_a_zero_gap(self):
        cell = b.summarize(8,[((0,3,1),(1,3,4))])["cutoffs"]["opening"]
        self.assertEqual(cell["formation"]["gap"], [None,None])
        self.assertEqual(cell["formation_signs"]["unsupported"], 1)

    def test_valid_read(self):
        self.assertEqual(b.read_rows(stream([(1,4,6,0,4,5,2025,"A")])),
                         (8,[((1,3,2),(0,4,5))]))

    def test_bad_rows_and_keys_fail_closed(self):
        for row in [(1,4,6,0,4,5,2024,"A"), (1,4,6,0,4,5,2025," "),
                    (1,4,6,1,0,5,2025,"A"), (1,4,6,1,3,7,2025,"A"),
                    (5,4,6,0,4,5,2025,"A"), (1,7,6,0,4,5,2025,"A"),
                    ("",4,6,0,4,5,2025,"A"), ("1.0",4,6,0,4,5,2025,"A"),
                    (-1,4,6,0,4,5,2025,"A")]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                b.read_rows(stream([row]))
        row = (1,4,6,0,4,5,2025,"A")
        with self.assertRaisesRegex(ValueError,"duplicate"):
            b.read_rows(stream([row,row]))

    def test_source_change_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"parcoursup2025.csv"
            p.write_text("changed")
            with self.assertRaisesRegex(ValueError,"raw source mismatch"):
                b.build_report(Path(td))
