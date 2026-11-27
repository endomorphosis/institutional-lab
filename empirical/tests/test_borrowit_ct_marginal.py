import json
import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

from empirical.borrowit_ct.audit import load
from empirical.borrowit_ct.marginal import one_loan, report, weights

DATA = Path(__file__).resolve().parents[1] / "borrowit_ct"


def payouts(lent, borrowed):
    """Re-price every row directly, independently of endpoint differences."""
    bonus = [max(0, l-b) for l, b in zip(lent, borrowed)]
    g, p = sum(lent), sum(bonus)
    return (tuple(F(35_181_900*x, g) for x in lent),
            tuple(F(35_181_900*x, p) for x in bonus))


class BorrowITMarginalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.report = report()

    def test_direct_full_pool_repricing(self):
        rows = self.rows
        # Diverse actual rows, including both signs, zero gross and Waterbury.
        waterbury = next(i for i, r in enumerate(rows)
                         if r["town_library"] == "Waterbury - Silas Bronson Library")
        zero_net = next(i for i, r in enumerate(rows) if r["net_loans"] == 0)
        sample = tuple(dict.fromkeys((0, 3, 5, 10, 35, 94, waterbury, zero_net)))
        for mode in (False, True):
            counts = weights(rows, mode)
            old_l = [r["lent"] for r in rows]
            if mode:
                old_l[waterbury] = 5333
            old_b = [r["borrowed"] for r in rows]
            before_gross, before_bonus = payouts(old_l, old_b)
            p = sum(max(0, l-b) for l, b in zip(old_l, old_b))
            for i, j in permutations(sample, 2):
                l, b = old_l[:], old_b[:]
                l[i] += 1
                b[j] += 1
                base, bonus = payouts(l, b)
                gb = [x-y for x, y in zip(base, before_gross)]
                nb = [x-y for x, y in zip(bonus, before_bonus)]
                self.assertEqual(sum(gb), 0)
                self.assertEqual(sum(nb), 0)
                out = one_loan(counts[rows[i]["town_library"]], counts[rows[j]["town_library"]],
                               sum(old_l), p)
                self.assertEqual(out["lender_base_cents_delta"], gb[i])
                self.assertEqual(out["home_base_cents_delta"], gb[j])
                self.assertEqual(out["lender_bonus_cents_delta"], nb[i])
                self.assertEqual(out["home_bonus_cents_delta"], nb[j])
                self.assertEqual(out["other_rows_total_cents_delta"],
                                 sum(gb[k]+nb[k] for k in range(len(rows)) if k not in (i, j)))

    def test_signed_margin_categories_and_retained_report(self):
        self.assertEqual(len(self.rows), 190)
        source_net = Counter((r["net_loans"] > 0) - (r["net_loans"] < 0) for r in self.rows)
        self.assertEqual(source_net, {-1: 118, 0: 1, 1: 71})
        for key in ("raw_gross_and_recomputed_net", "one_row_reconciliation_sensitivity"):
            a = self.report[key]
            self.assertEqual(a["ordered_distinct_row_pairs"], 190*189)
            self.assertEqual(a["pairs_by_positive_net_weight_change"], {-1: 8378, 0: 18965, 1: 8567})
            self.assertEqual(a["positive_net_weight"], 1074965)
            self.assertEqual([r["positive_net_pool_weight_delta"] for r in a["examples"]],
                             [0, 1, -1, 0])
            # Lender gains in all examples; partners' other-row incidence changes sign.
            self.assertGreater(a["examples"][2]["other_rows_total_cents_delta"], 0)
            self.assertLess(a["examples"][3]["other_rows_total_cents_delta"], 0)
        self.assertEqual((DATA / "marginal_report.json").read_text(),
                         json.dumps(self.report, indent=2, sort_keys=True, default=str) + "\n")

    def test_entry_and_exit_at_zero(self):
        # The lender enters the bonus while the home row exits it.
        move = one_loan((10, 0), (20, 1), 100, 90)
        self.assertEqual(move["positive_net_pool_weight_delta"], 0)
        self.assertEqual(move["lender_bonus_cents_delta"], F(35_181_900, 90))
        self.assertEqual(move["home_bonus_cents_delta"], -F(35_181_900, 90))
        with self.assertRaises(ValueError):
            one_loan((10, 0), (10, 0), 100, 0)
