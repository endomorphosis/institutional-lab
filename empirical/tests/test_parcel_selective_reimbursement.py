import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.parcel_selective_reimbursement import compare


class ParcelSelectiveReimbursementTests(unittest.TestCase):
    def test_protected_rival_does_not_protect_the_other(self):
        row = compare(160, (80, 40, 40), 60, (1, 0))
        self.assertEqual(row["new_assessments"], (F(1120, 11), F(320, 11), F(320, 11)))
        self.assertEqual(row["initiator_gross_increase"], F(240, 11))
        self.assertEqual(row["rival_remaining_losses"], (0, F(120, 11)))
        self.assertEqual(row["combined_tax_increase"], 0)
        self.assertEqual(row["initiator_net_increase"], F(120, 11))

    def test_full_reimbursement_passes_through_only_new_tax(self):
        for headroom, increase in ((100, 0), (160, 0), (180, 20), (250, 60)):
            with self.subTest(headroom=headroom):
                row = compare(headroom, (80, 40, 40), 60, (1, 1))
                self.assertEqual(row["rival_remaining_losses"], (0, 0))
                self.assertEqual(row["initiator_net_increase"], increase)

    def test_empty_claims_and_no_rivals(self):
        self.assertEqual(compare(0, (0, 0), 2, (1,))["initiator_net_increase"], 0)
        self.assertEqual(compare(2, (0,), 3, ())["initiator_net_increase"], 2)
        self.assertEqual(compare(2, (0, 0), 0, (0,))["old_assessments"], (0, 0))

    def test_invalid_inputs(self):
        for args in ((1, (), 1, ()), (1, (1, 2), 1, ()), (-1, (1,), 1, ()),
                     (1, (1, -2), 1, (1,)), (1, (1,), -1, ()),
                     (1, (1, 2), 1, (F(3, 2),)), (1, (1, 2), 1, (-1,))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                compare(*args)
        for x in (0.5, True, "1/2"):
            with self.subTest(x=x), self.assertRaises(TypeError):
                compare(4, (1, 2), 1, (x,))

    def test_grid_against_independent_headroom_and_loss_oracle(self):
        # Use the closed-form compression-factor difference for each rival,
        # then compute category increment directly from total claim and headroom.
        for a, b, c, h, d, w, v in itertools.product(
            range(3), range(3), range(3), range(7), range(3), (0, F(1, 2), 1), (0, 1)
        ):
            old = a + b + c
            new = old + d
            tax = min(new, h) - min(old, h)
            if old == 0 or new <= h:
                ratio_drop = 0
            elif old <= h:
                ratio_drop = F(new - h, new)
            else:
                ratio_drop = F(h * d, old * new)
            remaining = (b * ratio_drop * (1 - w), c * ratio_drop * (1 - v))
            row = compare(h, (a, b, c), d, (w, v))
            self.assertEqual(row["combined_tax_increase"], tax)
            self.assertEqual(row["rival_remaining_losses"], remaining)
            self.assertEqual(row["initiator_net_increase"], tax + sum(remaining))
            if tax == 0:
                self.assertEqual(row["initiator_net_increase"] > 0, any(remaining))


if __name__ == "__main__":
    unittest.main()
