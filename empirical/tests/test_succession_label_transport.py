from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from empirical.succession import label_transport as model
from empirical.succession.ruler_records import load_extract


class LabelTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = model.pinned()
        cls.rows = load_extract()
        cls.example = cls.rows[0]

    def test_exact_published_report(self):
        expected = model.DESIGN.with_name("report.json").read_text()
        self.assertEqual(expected, json.dumps(self.result, indent=2, sort_keys=True, default=str) + "\n")

    def test_horizon_boundary_and_censoring(self):
        base = self.example
        last = base.accession + 4
        cases = ((last, 1, 1, 1), (last+1, 1, 1, 0), (last, 0, 0, 0),
                 (last-1, 0, 0, None), (last-1, 1, 0, 0), (last, 0, 1, 0))
        for end, terminal, code, result in cases:
            row = replace(base, last=end, terminal_observed=terminal, authors_deposition=code)
            self.assertEqual(result, model.observed(row, "authors_deposition"))

    def test_paired_bounds_use_same_outcome(self):
        a,b = F(1,5),F(2,5)
        self.assertEqual((F(-3,25),F(7,25)), model.score_pair(a,b,None))
        self.assertEqual((F(0),F(0)), model.score_pair(a,a,None))
        for y in (0,1):
            d=(a-y)**2-(b-y)**2
            self.assertEqual((d,d),model.score_pair(a,b,y))

    def test_unsupported_label_falls_back_to_matched_baseline(self):
        probs = {():F(1,3),("century",self.example.accession//100):F(1,4)}
        self.assertEqual((F(1,4),F(1,4),False,True),model.forecast(probs,self.example,True))
        self.assertEqual((F(1,3),F(1,3),False,True),model.forecast(probs,self.example,False))
        self.assertEqual((F(1,3),F(1,3),True,True),model.forecast({():F(1,3)},self.example,True))

    def test_all_polities_held_out_once(self):
        for coding in model.CODINGS:
            for contrast in model.CONTRASTS:
                data = self.result["codings"][coding]["lopo"][contrast]
                fs = list(data["folds"].values())
                self.assertEqual(27,len(fs))
                self.assertEqual(716,sum(x["n"] for x in fs))
                self.assertEqual(9,sum(x["unresolved"] for x in fs))
                self.assertTrue(all(x["train_resolved"]+x["resolved"] == 707 for x in fs))

    def test_forward_embargo_and_code_reversal(self):
        a,b = [self.result["codings"][coding]["forward"]["1600"] for coding in model.CODINGS]
        self.assertEqual((575,72,0),(a["train_resolved"],a["n"],a["unresolved"]))
        self.assertGreater(a["paired_mean_gain_bounds"][0],0)
        self.assertLess(b["paired_mean_gain_bounds"][1],0)
        self.assertFalse(1596 + 4 < 1600)
        self.assertTrue(1595 + 4 < 1600)

    def test_equal_polity_not_reign_weight(self):
        a,b = [model.summarize(part) for part in (
            [(0,0,0,F(1),F(1))]*2, [(0,0,0,F(-1),F(-1))],
        )]
        r = model.polity_equal([a,b])
        self.assertEqual([F(0),F(0)],r["paired_mean_gain_bounds"])
        self.assertNotEqual(F(0),(a["resolved_mean_gain"]*2+b["resolved_mean_gain"])/3)
