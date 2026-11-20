from dataclasses import replace
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.policy_exit.wealth_tax_design import Cell, PathBin, count, evaluate, fit, toy
from empirical.policy_exit.wealth_tax_target import TARGET, exact


OPTS = dict(outcome=TARGET.outcome,policy_variable=TARGET.policy_variable)


class WealthTaxDesignTests(unittest.TestCase):
    def test_risk_set_and_endpoint(self):
        bins=(PathBin(4,False,True,True),PathBin(2,False,True,False),
              PathBin(9,False,False,False),PathBin(5,True,True,False),
              PathBin(40,True,False,True))
        self.assertEqual(count(Cell(True,2007,F(-1,10),bins)),
                         dict(at_risk=15,gross_out=4,overseas_starts=45,
                              interior_abroad_among_starts=6,observed_same_year_returns=2))
        with self.assertRaisesRegex(ValueError,'empty start'):
            count(Cell(True,2007,0,bins[-2:]))
        for invalid in (PathBin(-1,False,True,False),PathBin(1,0,True,False)):
            with self.assertRaisesRegex(ValueError,'invalid disjoint'):
                count(Cell(True,2007,0,bins+(invalid,)))

    def test_known_coefficient_and_residual_orthogonality(self):
        r=fit(toy(),**OPTS)
        self.assertEqual(r['coefficient'],exact(F(-21,125)))
        self.assertEqual(r['first_stage'],exact(F(1,200)))
        self.assertEqual(r['reduced_form'],exact(F(-21,25000)))
        for field in ('instrument','policy','outflow'):
            for group in ('treated','post'):
                for level in (False,True):
                    cells=[c['residuals'][field] for c in r['cells'] if c[group]==level]
                    self.assertEqual(sum(F(x['numerator'],x['denominator']) for x in cells),0)

    def test_rank_and_orientation(self):
        cells=toy()
        def shifted(amount):
            return [replace(c,log_net_of_tax=c.log_net_of_tax-amount)
                    if c.treated and c.year>=2007 else c for c in cells]
        with self.assertRaisesRegex(ValueError,'zero residualized first stage'):
            fit(shifted(F(5,1000)),**OPTS)
        reverse=fit(shifted(F(10,1000)),**OPTS)
        self.assertEqual(reverse['first_stage'],exact(F(-1,200)))
        self.assertEqual(reverse['coefficient'],exact(F(21,125)))
        for rows in (cells[:-1],cells+cells[-1:],[c for c in cells if c.year<2007],[]):
            with self.assertRaisesRegex(ValueError,'one cell per group'):
                fit(rows,**OPTS)

    def test_intermediate_returns_and_cell_size_do_not_change_fit(self):
        a,b=(fit(toy(k),**OPTS) for k in ((0,200),(500,1000)))
        self.assertNotEqual([x['observed_same_year_returns'] for x in a['cells']],
                            [x['observed_same_year_returns'] for x in b['cells']])
        self.assertEqual(a['cross_products'],b['cross_products'])
        cells=toy()
        cells[0]=replace(cells[0],bins=tuple(replace(b,people=b.people*3) for b in cells[0].bins))
        scaled=fit(cells,**OPTS)
        self.assertEqual(scaled['cells'][0]['at_risk'],75000)
        self.assertEqual(a['cross_products'],scaled['cross_products'])

    def test_outcome_and_policy_substitution_refused(self):
        for outcome in ('year-end resident stock','exit rate among all endpoints','prompt midyear outflow'):
            with self.assertRaisesRegex(ValueError,'requires gross annual'):
                fit(toy(),**{**OPTS,'outcome':outcome})
        with self.assertRaisesRegex(ValueError,'oriented log net-of-tax'):
            fit(toy(),**{**OPTS,'policy_variable':'statutory tax rate'})

    def test_receipt_guard_and_reproduction(self):
        root=Path(__file__).resolve().parents[2]
        saved=json.loads((root/'validation/wealth_tax_exit_design/report.json').read_text())
        self.assertEqual(evaluate(),saved)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'validation/wealth_tax_exit_target/report.json'
            p.parent.mkdir(parents=True)
            p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'receipt changed'):
                evaluate(Path(d))
