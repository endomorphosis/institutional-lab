from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.removal_retained_claim import AffineGap, RemovalTerms, classify, report


BASE = RemovalTerms(3, 4, 12, 8, 12, 16, 1, 1)


class RemovalRetainedClaimTest(unittest.TestCase):
    def test_diversion_gain_kept_once_in_both_branches(self):
        self.assertEqual(BASE.branch_payoffs(False), (16, 12))
        self.assertEqual(BASE.branch_payoffs(True), (15, 19))
        for p in (0, "1/3", 1):
            with self.subTest(p=p):
                self.assertEqual(BASE.expected(True, p) - replace(BASE, gain=0).expected(True, p), 3)
                self.assertEqual(BASE.expected(False, p), replace(BASE, gain=0).expected(False, p))

    def test_fixture_slope_sign_reversal_and_forfeiture(self):
        grid = (0, "1/4", "3/4", 1)
        cases = [
            (replace(BASE, stay_share=0, out_share=0), -4, (3, 2, 0, -1), Fraction(3, 4)),
            (BASE, 4, (-1, 0, 2, 3), Fraction(1, 4)),
            (replace(BASE, out_share=0), -12, (-1, -4, -10, -13), None),
            (replace(BASE, diversion_successor_dividend=12), 0, (-1, -1, -1, -1), None),
        ]
        for terms, slope, gaps, tie in cases:
            with self.subTest(terms=terms):
                frontier = terms.diversion_frontier(0)
                self.assertEqual(frontier.slope, slope)
                self.assertEqual(tuple(terms.gap(0, p) for p in grid), gaps)
                self.assertEqual(frontier.reachable_tie, tie)
                self.assertEqual(frontier.range, (min(gaps), max(gaps)))
        self.assertEqual(classify(BASE.gap(0, 0)), "strict_restraint")
        self.assertEqual(classify(BASE.gap(0, "1/4")), "tie")
        self.assertEqual(classify(BASE.gap(0, 1)), "strict_diversion")

    def test_false_removal_changes_intercept_not_diversion_slope(self):
        self.assertEqual(BASE.p_restraint_slope, 4)
        self.assertEqual(BASE.diversion_frontier("1/8"), AffineGap("-1/2", 4))
        self.assertEqual(BASE.diversion_frontier("1/8").reachable_tie, Fraction(1, 8))
        self.assertEqual(BASE.gap("1/8", "1/8"), 0)
        no_stake = replace(BASE, stay_share=0, out_share=0)
        self.assertEqual(no_stake.diversion_frontier("1/8"), AffineGap("7/2", -4))
        self.assertEqual(no_stake.diversion_frontier("1/8").reachable_tie, Fraction(7, 8))
        forfeited = replace(BASE, out_share=0)
        self.assertEqual(forfeited.diversion_frontier("1/8"), AffineGap(1, -12))
        self.assertEqual(forfeited.diversion_frontier("1/8").reachable_tie, Fraction(1, 12))
        reverse = replace(BASE, restraint_successor_dividend=20)
        self.assertEqual(reverse.p_restraint_slope, -4)
        self.assertEqual(reverse.gap("1/8", "1/8"), -1)

    def test_tie_regions_no_clipping_and_endpoints(self):
        all_choices = ("strict_restraint", "tie", "strict_diversion")
        for intercept, slope, root, feasible, choices in [
            (0, 0, None, None, ("tie",)),
            (3, 0, None, None, ("strict_diversion",)),
            (-3, 0, None, None, ("strict_restraint",)),
            (-1, -12, Fraction(-1, 12), None, ("strict_restraint",)),
            (-2, 1, Fraction(2), None, ("strict_restraint",)),
            (0, -1, Fraction(0), Fraction(0), ("strict_restraint", "tie")),
            (-1, 1, Fraction(1), Fraction(1), ("strict_restraint", "tie")),
            (0, 1, Fraction(0), Fraction(0), ("tie", "strict_diversion")),
            (1, -1, Fraction(1), Fraction(1), ("tie", "strict_diversion")),
            (-1, 2, Fraction(1, 2), Fraction(1, 2), all_choices),
            (1, -2, Fraction(1, 2), Fraction(1, 2), all_choices),
        ]:
            with self.subTest(intercept=intercept, slope=slope):
                frontier = AffineGap(intercept, slope)
                self.assertEqual(frontier.algebraic_tie, root)
                self.assertEqual(frontier.reachable_tie, feasible)
                self.assertEqual(frontier.reachable_choices, choices)
                self.assertEqual(frontier.all_ties, intercept == slope == 0)
        constant_tied_terms = replace(BASE, gain=4, diversion_successor_dividend=12)
        self.assertTrue(constant_tied_terms.diversion_frontier(0).all_ties)
        self.assertEqual(constant_tied_terms.gap(0, "7/13"), 0)

    def test_rising_diversion_gap_need_not_reverse_restraint(self):
        terms = replace(BASE, diversion_stay_dividend=7, diversion_successor_dividend=12)
        frontier = terms.diversion_frontier(0)
        self.assertEqual((frontier.slope, frontier.range), (1, (-2, -1)))
        self.assertEqual(frontier.reachable_choices, ("strict_restraint",))

    def test_exact_rationals_and_invalids(self):
        terms = replace(BASE, stay_share="2/4", out_share=Fraction(3, 4), gain="0.50")
        self.assertEqual(terms.gain, Fraction(1, 2))
        self.assertEqual(terms.stay_share, Fraction(1, 2))
        self.assertEqual(terms.gap("1/7", "2/5"), Fraction(17, 70))
        for bad in (True, 0.5, "nan", "1/0", None, "-1/4", "5/4"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    replace(BASE, stay_share=bad)
                with self.assertRaises(ValueError):
                    replace(BASE, out_share=bad)
                with self.assertRaises(ValueError):
                    BASE.gap(bad, 0)
                with self.assertRaises(ValueError):
                    BASE.gap(0, bad)
        for name in ("gain", "office_return", "diversion_successor_dividend"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                replace(BASE, **{name: "-1/2"})
        with self.assertRaises(ValueError):
            BASE.branch_payoffs(1)
        with self.assertRaises(ValueError):
            AffineGap(0, 0.5)

    def test_retained_report_replay(self):
        path = Path(__file__).resolve().parents[1] / "validation/removal_retained_claim/report.json"
        self.assertEqual(path.read_text(), json.dumps(report(), sort_keys=True, indent=2) + "\n")
