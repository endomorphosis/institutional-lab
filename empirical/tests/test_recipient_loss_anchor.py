import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.parcel_selective_reimbursement import compare
from empirical.regional_tax_base.recipient_loss_anchor import identify, payment_loss_interval, report


class RecipientLossAnchorTests(unittest.TestCase):
    def test_point_recovery_from_matched_parcel_changes(self):
        # Independent replay: levy split and two different compression factors.
        for a, b, c, r, h, j in itertools.product(
            (2, 3), (3, 4), (1, 2), (0, 1, 5), range(6), range(6)
        ):
            rows = [compare(room, ((a-c)*v, c*v, r*v), (b-a)*v, (0, 0))
                    for room, v in ((h, 1), (j, 2))]
            old = sum(sum(x["old_assessments"][:2]) for x in rows)
            new = sum(sum(x["new_assessments"][:2]) for x in rows)
            loss = sum(x["rival_losses"][0] for x in rows)
            anchored = identify(a, b, c, 3*b, new, (loss, loss), rival_floor=r)
            self.assertEqual(anchored["old_joint_assessment"], (old, old))
            self.assertEqual(anchored["incremental_joint_assessment"], (new-old, new-old))

    def test_partial_payment_fixture(self):
        # Same new extended and new imposed, but matched first parcel cap
        # differs and the unchanged levy loses one dollar or two.
        full_mix = [(compare(8, (3, 3), 3, (0,)), 1),
                    (compare(4, (3, 3), 3, (0,)), 1)]
        half_mix = [(compare(6, (3, 3), 3, (0,)), F(1, 2)),
                    (compare(6, (3, 3), 3, (0,)), F(1, 2))]
        for mix, target in ((full_mix, 2), (half_mix, 0)):
            self.assertEqual(sum(sum(row["new_assessments"]) for row, _ in mix), 12)
            loss = sum(row["rival_losses"][0] for row, _ in mix)
            self.assertEqual(sum(row["rival_losses"][0] * s for row, s in mix), 1)
            self.assertEqual(identify(2, 3, 1, 18, 12, (loss, loss))["incremental_joint_assessment"],
                             (target, target))
        interval = payment_loss_interval(1, "1/2", 1)
        self.assertEqual(identify(2, 3, 1, 18, 12, interval)["incremental_joint_assessment"], (0, 2))

    def test_zero_payment_and_inconsistent_observations(self):
        unanchored = identify(2, 3, 1, 18, 12)
        self.assertEqual(identify(2, 3, 1, 18, 12, payment_loss_interval(0, 0, 1)), unanchored)
        self.assertEqual(identify(2, 3, 1, 18, 12, payment_loss_interval(0, 0, 0)), unanchored)
        self.assertEqual(identify(2, 3, 1, 18, 12, payment_loss_interval(0, "1/4", 1))
                         ["incremental_joint_assessment"], (4, 4))
        self.assertEqual(identify(2, 3, 1, 18, 12, payment_loss_interval(1, 0, 1))
                         ["incremental_joint_assessment"], (0, 2))
        for interval in ((-1, 1), (2, 1), (3, None), (3, 4)):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                identify(2, 3, 1, 18, 12, interval)
        for args in ((1, 0, 0), (1, 1, F(1, 2)), (-1, 0, 1), (1, 0, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                payment_loss_interval(*args)
        with self.assertRaises(ValueError):
            identify(2, 3, 3, 18, 12)

    def test_citywide_forecast_is_not_coded_as_loss_measurement(self):
        row = report()["citywide_budget_calibration_not_an_empirical_effect"]
        weak = row["no_matched_loss_observed"]["incremental_joint_assessment"]
        point = row["hypothetical_transfer_is_exact_full_matched_loss"]["incremental_joint_assessment"]
        self.assertEqual(point[0], point[1])
        self.assertEqual(round(point[0]), 34_175_403)
        self.assertLess(weak[0], point[0])
        self.assertLess(point[0], weak[1])
