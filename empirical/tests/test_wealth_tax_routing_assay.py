import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import tempfile
import unittest

from empirical.policy_exit.wealth_tax_routing_assay import evaluate, run


class RoutingAssayTest(unittest.TestCase):
    def test_receipt(self):
        root = Path(__file__).resolve().parents[2]
        report = root / 'validation/wealth_tax_routing_assay/report.json'
        self.assertEqual(report.read_text(), json.dumps(evaluate(), indent=2, sort_keys=True) + '\n')
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            prior = base / 'validation/wealth_tax_admission_assay/report.json'
            prior.parent.mkdir(parents=True)
            prior.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'receipt changed'):
                evaluate(base)

    def test_exhaustive_priority_allocation_and_independent_wald(self):
        report = evaluate()
        for capacity, case in report['cases'].items():
            c = int(capacity)
            rates, policy = {}, {}
            for row in case['cells']:
                key = row['treated'], row['year'] >= 2007
                x = F(row['x']['numerator'], row['x']['denominator'])
                ordered = (('C','B',None) if key == (True,False) else ('B',None), ('B',None))
                possible = [pair for pair in itertools.product(*ordered)
                            if pair.count('B') <= c and pair.count('C') <= 1]
                best = min(possible, key=lambda ds: tuple(o.index(d) for o,d in zip(ordered,ds)))
                predicted = {f'sensitive{i}': d for i,d in enumerate(best,1) if d is not None}
                self.assertEqual(row['outflow'], predicted)
                self.assertEqual(row['flow'], {d: best.count(d) for d in ('B','C')})
                self.assertEqual(set(row['ledger']['denied']),
                                 {'sensitive1','sensitive2'} - set(predicted))
                rates[key], policy[key] = F(len(best)-best.count(None),4), x

            def did(vals):
                return vals[True,True] - vals[True,False] - vals[False,True] + vals[False,False]

            self.assertEqual(did(policy), F(1,200))
            expected = F(-50 if c == 1 else 0)
            self.assertEqual(did(rates) / did(policy), expected)
            self.assertEqual(case['design']['coefficient'], dict(numerator=expected.numerator,denominator=1))
            self.assertEqual(case['treated_post_minus_pre'], {'B': c-1, 'C': -1})

    def test_scope(self):
        valid = (1, True, 2007, F(-7,1000))
        for i, invalid in enumerate((0, 1, 2004, -0.007)):
            args = list(valid)
            args[i] = invalid
            with self.assertRaises(ValueError):
                run(*args)
        cell, row = run(*valid)
        self.assertEqual(row['outflow'], {'sensitive1':'B'})
        self.assertEqual(sum(p.people for p in cell.bins), 5)


if __name__ == '__main__':
    unittest.main()
