import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.ca2003_recall_overlap import benchmark as b


class CA2003RecallOverlapTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((b.HERE/"source_rows.json").read_bytes())

    def test_locked_report_and_source_pins(self):
        self.assertEqual((b.HERE/"report.json").read_text(), b.encode(b.describe(self.rows)))
        self.assertEqual(json.loads((b.HERE/"sources.json").read_bytes()), b.source_pins())

    def test_counties_and_the_unclassified_difference(self):
        r = b.describe(self.rows)
        self.assertEqual(r["counties"],58)
        self.assertEqual(r["participation_minus_reported_question_total_nonzero"],
                         {"Santa Barbara":6,b.STATE:6})
        self.assertEqual(self.rows["Santa Barbara"][:4],[127402,71558,53204,2634])
        self.assertEqual(self.rows[b.STATE],[9413494,4976274,4007783,429431,4206284])

    def test_pooled_and_tighter_county_bounds(self):
        r = b.describe(self.rows)
        self.assertEqual(r["pooled_bounds"]["yes_and_winner"],[0,4206284])
        self.assertEqual(r["county_stratified_bounds"],{
            "yes_and_winner":[927411,4206284],
            "winner_without_yes":[0,3278873],
            "no_and_winner":[0,3108186],
        })

    def test_witness_guards_and_attains_endpoints(self):
        r = b.describe(self.rows)
        n,a,_,_,w = self.rows[b.STATE]
        for joint,t in zip((927411,4206284),r["county_stratified_statewide_witnesses"]):
            self.assertEqual(t,b.witness(n,a,w,joint))
            self.assertEqual(list(map(sum,t)),[a,n-a])
            self.assertEqual(list(map(sum,zip(*t))),[w,n-w])
            self.assertTrue(all(x>=0 for row in t for x in row))
        with self.assertRaises(ValueError):
            b.witness(4,3,3,1)

    def test_bounds_sharp_for_small_integer_margins(self):
        for n in range(8):
            for a in range(n+1):
                for w in range(n+1):
                    feasible = [j for j in range(n+1)
                                if min(j,a-j,w-j,n-a-w+j)>=0]
                    self.assertEqual(b.overlap(n,a,w),[min(feasible),max(feasible)])

    def test_fail_closed_on_drift(self):
        for county, i in (("Santa Barbara",0),("Alameda",2),("Alpine",4)):
            with self.subTest(county=county), self.assertRaises(ValueError):
                altered={k:v.copy() for k,v in self.rows.items()}
                altered[county][i]+=1
                b.describe(altered)
        with TemporaryDirectory() as d:
            root=Path(d)
            (root/"ca2003-registration.pdf").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError,"digest mismatch"):
                b.load_pdfs(root)
