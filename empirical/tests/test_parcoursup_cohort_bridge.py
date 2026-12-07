import csv
from io import StringIO
from itertools import permutations, product
import json
from pathlib import Path
import tempfile
import unittest

from empirical.parcoursup_cohort_bridge import benchmark as b


def stream(rows):
    out = StringIO()
    w = csv.writer(out,delimiter=";")
    w.writerow((*b.FIELDS,"session","cod_aff_form"))
    w.writerows(rows)
    out.seek(0)
    return out


class CohortBridgeTest(unittest.TestCase):
    def setUp(self):
        self.row = ("10","5","1","4","4.0","2.0","1.0","3.0","2.0","0.0","1.0",
                    "3","1","0","1","2025","1")

    def test_published_invariants(self):
        r = json.loads((Path(b.__file__).parent/"report.json").read_text())
        self.assertEqual(r["profile"],dict(rows=14252,columns=118))
        self.assertEqual(r["groups"]["aid"]["offers"],[570691,2701298,868270])
        self.assertEqual(r["groups"]["qualification"]["accepted"],
                         [331739,94552,58959,175502])
        for g in r["groups"].values():
            self.assertEqual(g["deficit_rows"],0)
            self.assertEqual(sum(g["formation_deficit"]),0)
            self.assertIsNone(g["example"])
            self.assertEqual([x[i] for i,x in enumerate(g["witness"])],g["accepted"])

    def test_independent_labeled_injections(self):
        for o in product(range(3),repeat=3):
            donors = [i for i in range(3) for _ in range(o[i])]
            for a in product(range(3),repeat=3):
                if sum(o) < sum(a):
                    continue
                need = [i for i in range(3) for _ in range(a[i])]
                w,unused = b.reconcile(o,a)
                minimum = min(sum(donors[i]!=j for i,j in zip(seq,need))
                              for seq in permutations(range(len(donors)),len(need)))
                self.assertEqual(sum(w[i][j] for i in range(3) for j in range(3) if i!=j),
                                 minimum)
                self.assertEqual([sum(w[i])+unused[i] for i in range(3)],list(o))
                self.assertEqual([sum(col) for col in zip(*w)],list(a))

    def test_formation_pooling_masks_deficit(self):
        s = b.summarize([("a",[0,3],[2,1]),("b",[3,0],[1,0])],["x","y"])
        self.assertEqual(s["formation_deficit"],[2,0])
        self.assertEqual(s["pooled_deficit"],[0,0])
        self.assertEqual(s["zero_offer_cells"],[1,0])
        self.assertEqual(s["example"]["witness"],[[0,0],[2,1]])

    def test_positive_denominator_and_key_ties(self):
        s = b.summarize([("2",[1,5],[2,1]),("10",[1,5],[2,1])],["x","y"])
        self.assertEqual(s["positive_offer_cells"],[2,0])
        self.assertEqual(s["zero_offer_cells"],[0,0])
        self.assertEqual(s["example"]["id"],"10")

    def test_compatible_margins_allow_distinct_assignments(self):
        o,a = [2,2],[1,1]
        x,unused = b.reconcile(o,a)
        y = [[0,1],[1,0]]
        self.assertNotEqual(x,y)
        self.assertEqual([sum(col) for col in zip(*y)],a)
        self.assertEqual([sum(r)+u for r,u in zip(y,unused)],o)

    def test_accept_integral_decimal_offers_only(self):
        p,g = b.read_rows(stream([self.row]))
        self.assertEqual(p,dict(rows=1,columns=17))
        self.assertEqual(g["aid"],[("1",[3,4,3],[1,3,1])])
        self.assertEqual(g["qualification"],[("1",[4,2,1,3],[3,1,0,1])])

    def test_invalid_cohort_fields_and_schema(self):
        for i,v in [(0,"9"),(1,"4"),(2,"6"),(3,"5"),(4,"4.5"),(4,"NaN"),
                    (8,"5.0"),(8,""),(11,"3.0"),(14,"-1"),(15,"2024"),(16," ")]:
            row = list(self.row)
            row[i] = v
            with self.subTest(field=i,value=v),self.assertRaises(ValueError):
                b.read_rows(stream([row]))
        with self.assertRaisesRegex(ValueError,"duplicate"):
            b.read_rows(stream([self.row,self.row]))

    def test_declines_changed_source_and_impossible_capacity(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"parcoursup2025.csv"
            p.write_text("changed")
            with self.assertRaisesRegex(ValueError,"raw source mismatch"):
                b.build_report(Path(td))
        with self.assertRaisesRegex(ValueError,"capacity"):
            b.reconcile([0,1],[2,0])
