import itertools
import json
import unittest
from pathlib import Path

from validation.integer_route_circulation import assay


def triples(n):
    return [(a, b, n - a - b) for a in range(n + 1) for b in range(n - a + 1)]


class IntegerRouteCirculationTest(unittest.TestCase):
    def test_against_full_tables(self):
        # Independent oracle: no cycle decomposition used to enumerate tables.
        for stocks in [(n, n, n) for n in range(7)] + [(2, 4, 5), (4, 5, 6)]:
            support = {g: set() for g in range(min(stocks) + 1)}
            for table in itertools.product(*(triples(n) for n in stocks)):
                if tuple(map(sum, zip(*table))) != stocks:
                    continue
                a, b, c = table
                plus, minus = a[1] + b[2] + c[0], a[2] + b[0] + c[1]
                if plus + minus in support:
                    support[plus + minus].add(plus - minus)
            for g, scores in support.items():
                result = assay.bounds(stocks, g)
                if not scores:
                    self.assertIsNone(result)
                    continue
                self.assertEqual(set(range(result["min"], result["max"] + 1, result["step"])), scores)
                for score in scores:
                    t = assay.witness(stocks, g, score)
                    self.assertEqual(tuple(map(sum, t)), stocks)
                    self.assertEqual(tuple(map(sum, zip(*t))), stocks)
                    self.assertTrue(all(v >= 0 for row in t for v in row))
                    plus, minus = t[0][1] + t[1][2] + t[2][0], t[0][2] + t[1][0] + t[2][1]
                    self.assertEqual((plus + minus, plus - minus), (g, score))

    def test_fractional_wrong_positive_and_off_lattice(self):
        r = assay.report()["cases"][2]
        self.assertEqual(r["integer_directional_score"]["max"], 0)
        self.assertEqual(r["fractional_directional_score"]["max"], 2)
        self.assertEqual(r["synthetic_gain_1_weak_restraint_possible"],
                         {"integer": False, "fractional": True})
        self.assertIsNone(assay.bounds([3, 5, 8], 1))
        self.assertEqual(assay.bounds([5, 7, 8], 5)["max"], 3)
        with self.assertRaises(ValueError):
            assay.witness([6, 7, 8], 6, 3)

    def test_input_guards_and_large_exactness(self):
        for stocks, g in [([2, 2, 2], 3), ([2, 2], 1), ([True, 2, 2], 1),
                          ([2, -2, 2], 1), ([2, 2, 2], -1), ([2, 2, 2], True)]:
            with self.subTest(stocks=stocks, g=g), self.assertRaises(ValueError):
                assay.bounds(stocks, g)
        n = 10**25
        self.assertEqual(assay.bounds((n, n, n), n)["max"], n - 4)

    def test_checked_report(self):
        p = Path(assay.__file__).with_name("report.json")
        self.assertEqual(p.read_text(), json.dumps(assay.report(), indent=1, sort_keys=True) + "\n")
