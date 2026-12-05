import unittest
from fractions import Fraction
from unittest.mock import patch

from empirical.la_voucher_incumbency.payment_witness import payment_panels


class LAVoucherPaymentWitnessTest(unittest.TestCase):
    def test_every_decline_count_and_both_exact_margins(self):
        panels = payment_panels()["synthetic_payment_panels"]
        self.assertEqual([row["number_declining"] for row in panels], list(range(16)))
        for row in panels:
            before = row["linked_before_cents"]
            after = row["linked_after_cents"]
            earlier_only = row["earlier_only_cents"]
            opening = before + earlier_only
            self.assertEqual((len(before), len(after), len(earlier_only)), (15, 15, 5))
            self.assertTrue(all(type(x) is int and x > 0 for x in opening + after))
            self.assertEqual((Fraction(sum(opening), len(opening)),
                              Fraction(sum(after), len(after))), (90720, 89881))
            changes = [b - a for a, b in zip(before, after, strict=True)]
            self.assertEqual(sum(x < 0 for x in changes), row["number_declining"])
            self.assertEqual(sum(x > 0 for x in changes), row["number_increasing"])
            self.assertEqual(changes.count(0), 0)

    def test_opposite_linked_mean_changes_with_identical_reported_change(self):
        panels = payment_panels()["synthetic_payment_panels"]
        for row, expected in ((panels[0], 881), (panels[-1], -119)):
            before = row["linked_before_cents"]
            after = row["linked_after_cents"]
            self.assertEqual(Fraction(sum(after) - sum(before), len(after)), expected)

    def test_reject_revised_measurement(self):
        observations = payment_panels()["reported_observations"]
        observations[1]["mean_hap_cents"] += 1
        with patch("empirical.la_voucher_incumbency.payment_witness.evaluate",
                   return_value={"observations": observations}):
            with self.assertRaisesRegex(ValueError, "pinned counts and means"):
                payment_panels()
