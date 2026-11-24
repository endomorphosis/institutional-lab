from itertools import product
import unittest

from empirical.workplace_receipts.overlap import Design, bounds, evaluate, witness


class ReceiptOverlapTest(unittest.TestCase):
    def test_small_individual_rosters_against_exact_bounds(self):
        for n in range(5):
            for r, s in product(range(3), repeat=2):
                for c in range(min(r, s)+1):
                    by_margins = {}
                    for roster in product(((0, 0), (0, 1), (1, 0), (1, 1)), repeat=n):
                        h = sum(a for a, _ in roster)
                        w = sum(b for _, b in roster)
                        k = sum(a and b for a, b in roster)
                        d = Design(n, h, w, r, s, c, 2)
                        after = sum((r if not a else 0) + (s if not b else 0)
                                    - (c if not a and not b else 0) for a, b in roster)
                        margin = 2 + after - n*(r+s-c)
                        observed = evaluate(d, k)
                        self.assertEqual(observed["retained_receipts"], after)
                        self.assertEqual(observed["extraction_minus_restraint"], margin)
                        self.assertEqual(sum(observed["cells"].values()), n)
                        observed_set = by_margins.setdefault(d, set())
                        observed_set.add((k, margin))
                    for d, outcomes in by_margins.items():
                        b = bounds(d)
                        self.assertEqual(b["overlap_interval"],
                                         [min(k for k, _ in outcomes), max(k for k, _ in outcomes)])
                        self.assertEqual(b["extraction_margin_interval"],
                                         [min(m for _, m in outcomes), max(m for _, m in outcomes)])
                        for k in ("lowest_margin_witness", "highest_margin_witness"):
                            row = b[k]
                            self.assertIn((row["cells"]["both_exits"], row["extraction_minus_restraint"]),
                                          outcomes)

    def test_same_margins_credit_can_reverse_sign(self):
        rows = witness()
        self.assertEqual(rows["additive"]["extraction_margin_interval"], [-6, -6])
        self.assertTrue(rows["additive"]["restraint_must_be_strict"])
        self.assertEqual(rows["partial_credit"]["extraction_margin_interval"], [-4, -2])
        self.assertEqual(rows["full_credit"]["extraction_margin_interval"], [-2, 2])
        self.assertTrue(rows["full_credit"]["restraint_can_be_strict"])
        self.assertTrue(rows["full_credit"]["extraction_can_be_strict"])
        self.assertFalse(rows["full_credit"]["extraction_must_be_strict"])
        self.assertFalse(rows["full_credit"]["restraint_must_be_strict"])
        # The interval can contain a value (here zero) not attained at integer overlap.
        d = Design(2, 1, 1, 4, 4, 4, 2)
        self.assertEqual({evaluate(d, k)["extraction_minus_restraint"] for k in (0, 1)}, {-2, 2})
        tied = bounds(Design(1, 1, 1, 4, 4, 4, 4))
        self.assertEqual(tied["extraction_margin_interval"], [0, 0])
        self.assertFalse(tied["extraction_can_be_strict"] or tied["restraint_can_be_strict"])

    def test_feasibility_validation(self):
        for args in ((True, 0, 0, 1, 1, 1, 1), (0, 1, 0, 1, 1, 0, 1),
                     (2, 0, 0, 1, 3, 2, 1), (2, 0, 0, 1, 1, -1, 1),
                     (2, 0, 0, 1, 1, 1, 10**12+1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Design(*args)
        for k in (True, 2, 5):
            with self.subTest(k=k), self.assertRaises(ValueError):
                evaluate(Design(5, 4, 4, 2, 3, 1, 0), k)
        self.assertEqual(bounds(Design(0, 0, 0, 0, 0, 0, 0))["extraction_margin_interval"], [0, 0])


if __name__ == "__main__":
    unittest.main()
