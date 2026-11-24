import json
import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path

from validation.dual_audit_signals.assay import (
    AND,
    FIRST,
    OR,
    RULES,
    charge_probability,
    distribution,
    gaps,
    optimum,
    overlap_bounds,
    report,
)


def count_masses(total):
    for cuts in combinations_with_replacement(range(total + 1), 3):
        yield tuple(b - a for a, b in zip((0, *cuts), (*cuts, total)))


class DualAuditSignalsTests(unittest.TestCase):
    def test_report_reproducible(self):
        path = Path(__file__).resolve().parents[2] / "validation/dual_audit_signals/report.json"
        self.assertEqual(json.loads(path.read_text()), report())

    def test_feasibility_against_count_tables(self):
        for n in range(1, 10):
            accepted = {}
            for a, b, c, d in count_masses(n):
                accepted.setdefault((c + d, b + d), set()).add(F(d, n))
            for p1, p2 in product(range(n + 1), repeat=2):
                marginals = F(p1, n), F(p2, n)
                lo, hi = overlap_bounds(*marginals)
                grid = {F(q, n) for q in range(n + 1) if lo <= F(q, n) <= hi}
                self.assertEqual(accepted[(p1, p2)], grid)
                for q in grid:
                    a, b, c, d = distribution(*marginals, q)
                    self.assertEqual((c + d, b + d, d), (*marginals, q))
                    self.assertTrue(min(a, b, c, d) >= 0)
                    self.assertEqual(a + b + c + d, 1)

    def test_optimum_against_independent_subset_search(self):
        # Enumerate all pairs of four-cell probability laws over denominator five.
        direct_choices = tuple(tuple(j for j in range(4) if mask & (1 << j)) for mask in range(16))
        laws = tuple(tuple(F(x, 5) for x in row) for row in count_masses(5))
        for m, c in product(laws, repeat=2):
            best = max(sum(m[j] for j in sub) - sum(c[j] for j in sub) for sub in direct_choices)
            rule = optimum(m, c)
            self.assertEqual(charge_probability(m, rule) - charge_probability(c, rule), best)
            self.assertEqual(sum(abs(d) for d in gaps(m, c)) / 2, best)

    def test_fixed_marginals_robust_policy_and_sharp_ranges(self):
        pairs = [(distribution(F(7, 10), F(3, 5), F(q, 100)),
                  distribution(F(1, 10), F(1, 5), F(r, 100)))
                 for q, r in product(range(30, 61), range(11))]
        observed = [(m, c, gaps(m, c)) for m, c in pairs]
        floor_by_rule = {r: min(charge_probability(d, r) for _, _, d in observed) for r in RULES}
        self.assertEqual(max(floor_by_rule.values()), F(3, 5))
        self.assertEqual([r for r in RULES if floor_by_rule[r] == F(3, 5)], [FIRST])
        for rule, want in ((OR, (F(2, 5), F(4, 5))), (AND, (F(1, 5), F(3, 5)))):
            values = [charge_probability(d, rule) for _, _, d in observed]
            self.assertEqual((min(values), max(values)), want)
        for m, c, d in observed:
            self.assertEqual(charge_probability(d, optimum(m, c)), max(F(3, 5), 1 - d[3]))

    def test_marginally_informative_garbling(self):
        case = report()["cases"]["second_is_garbling_of_first"]
        for key in ("pattern_mass_misconduct", "pattern_mass_compliance"):
            a, b, c, d = map(F, case[key])
            self.assertEqual(d / (c + d), F(4, 5))
            self.assertEqual(b / (a + b), F(2, 15))
        self.assertEqual(case["rules"]["second"]["charge_gap"], "2/5")
        self.assertEqual(case["rules"]["optimal_known_law"]["charge_gap"], "3/5")

    def test_fixed_or_incentives_reverse_and_false_charges_increase(self):
        case = report()["cases"]
        low = case["nested_misconduct_disjoint_false_alarms"]["rules"]
        high = case["least_overlap_misconduct_nested_false_alarms"]["rules"]
        self.assertEqual((low["either"]["choice"], high["either"]["choice"]), ("misconduct", "compliance"))
        self.assertEqual(low["either"]["charge_if_misconduct"], low["first"]["charge_if_misconduct"])
        self.assertEqual((low["first"]["charge_if_compliance"], low["either"]["charge_if_compliance"]),
                         ("1/10", "3/10"))
        self.assertEqual(low["first"]["choice"], "compliance")

    def test_invalid_laws(self):
        for p in (F(-1, 10), F(11, 10)):
            with self.assertRaises(ValueError):
                overlap_bounds(p, F(1, 2))
        for q in (F(2, 10), F(7, 10)):
            with self.assertRaises(ValueError):
                distribution(F(7, 10), F(6, 10), q)
        with self.assertRaises(ValueError):
            charge_probability((F(1),), FIRST)
