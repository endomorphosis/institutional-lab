from fractions import Fraction as F
from pathlib import Path
import json
import unittest

from institutional_lab.boundary_levy import settle
from validation.boundary_fiscal_mix.assay import evaluate


class BoundaryLevyTests(unittest.TestCase):
    def setUp(self):
        self.locations = {"a":"site","b":"outside","c":"other"}
        self.bases = {"a":11,"b":100,"c":5}
        self.paid = {"a":2,"b":100,"c":3}
        self.accounts = {"site":6,"other":0}
        self.rates = {"site":F(1,4),"other":F(1,5)}

    def test_liquidity_cap_and_outside_exclusion(self):
        after,balance,ledger = settle(self.locations,self.bases,self.paid,self.accounts,self.rates)
        self.assertEqual(after,{"a":0,"b":100,"c":2})
        self.assertEqual(balance,{"site":8,"other":1})
        self.assertEqual(ledger,[dict(person="a",recipient="site",due=F(11,4),paid=2,unpaid=F(3,4)),
                                 dict(person="c",recipient="other",due=1,paid=1,unpaid=0)])

    def test_exact_fraction_and_repeat_without_arrears(self):
        after,balance,_ = settle(self.locations,self.bases,dict(self.paid,a=3),self.accounts,self.rates)
        self.assertEqual(after["a"],F(1,4))
        self.assertEqual(balance["site"],F(35,4))
        _,new,journal = settle(self.locations,self.bases,after,balance,self.rates)
        self.assertEqual(new["site"],9)
        self.assertEqual(journal[0]["due"],F(11,4))
        self.assertEqual(journal[0]["unpaid"],F(5,2))

    def test_input_accounts_are_not_mutated(self):
        before = (self.paid.copy(),self.accounts.copy())
        settle(self.locations,self.bases,self.paid,self.accounts,self.rates)
        self.assertEqual((self.paid,self.accounts),before)

    def test_reject_inexact_or_incomplete_inputs(self):
        for b,c,r in (({},self.paid,self.rates),(self.bases,dict(self.paid,a=-1),self.rates),
                      (self.bases,self.paid,dict(self.rates,site=.25)),
                      (self.bases,self.paid,dict(self.rates,site=F(5,4)))):
            with self.assertRaises(ValueError):
                settle(self.locations,b,c,self.accounts,r)

    def test_retained_experiment(self):
        v = json.loads(json.dumps(evaluate(),default=str))
        expected = Path(__file__).resolve().parents[2]/"validation/boundary_fiscal_mix/report.json"
        self.assertEqual(v,json.loads(expected.read_text()))
        self.assertEqual(v["contrasts"]["equal_entrant_base"]["extraction_cash_advantage"],"14")
        self.assertEqual(v["contrasts"]["lower_entrant_base"]["extraction_cash_advantage"],"-11")
