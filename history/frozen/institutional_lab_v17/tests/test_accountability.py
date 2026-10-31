import json
import unittest
from fractions import Fraction as F

from institutional_lab.accountability import (
    Accountability, accountability_experiment, diversion_ledger,
    exact_json, named_controls, sensitivity_grid,
)


class AccountabilityTests(unittest.TestCase):
    def test_exact_positive_deviation(self):
        a = Accountability(3, "1/4", 2, "9/10", 5)
        self.assertEqual(a.expected_loss, F(13, 8))
        self.assertEqual(a.deviation_advantage, F(11, 8))
        self.assertEqual(a.decision, "divert")

    def test_accountable_executive_complies(self):
        a = Accountability(3, "1/2", 2, "9/10", 5)
        self.assertEqual(a.deviation_advantage, -F(1, 4))
        self.assertEqual(a.decision, "comply")

    def test_threshold_tie_is_not_strict_compliance(self):
        a = Accountability(3, "6/13", 2, "9/10", 5)
        self.assertEqual(a.decision, "indifferent")
        self.assertEqual(a.report()["weak_deterrence_threshold_q"], F(6, 13))

    def test_no_detection_no_deterrence_of_gain(self):
        self.assertEqual(Accountability(1, 0, 100, 1, 100).decision, "divert")

    def test_no_gain_no_loss_tie(self):
        a = Accountability(0, 0, 0, 0, 0)
        self.assertEqual(a.decision, "indifferent")
        self.assertEqual(a.report()["weak_deterrence_threshold_q"], 0)

    def test_zero_consequences_unattainable(self):
        r = Accountability(1, 1, 0, 0, 10).report()
        self.assertIsNone(r["weak_deterrence_threshold_q"])
        self.assertFalse(r["weak_deterrence_feasible"])

    def test_threshold_over_one_not_clipped(self):
        r = Accountability(3, 1, 1, 0, 0).report()
        self.assertEqual(r["weak_deterrence_threshold_q"], 3)
        self.assertFalse(r["weak_deterrence_feasible"])

    def test_detection_monotonicity(self):
        advantages = [Accountability(3, F(i, 10), 2, "9/10", 5).deviation_advantage
                      for i in range(11)]
        self.assertEqual(advantages, sorted(advantages, reverse=True))

    def test_parameters_nonnegative(self):
        for key in ("r", "q", "L", "delta", "V"):
            p = dict(r=1, q=1, L=1, delta=1, V=1)
            p[key] = -1
            with self.subTest(key=key), self.assertRaises(ValueError):
                Accountability(**p)

    def test_probabilities_bounded(self):
        for key in ("q", "delta"):
            p = dict(r=1, q=1, L=1, delta=1, V=1)
            p[key] = "11/10"
            with self.subTest(key=key), self.assertRaises(ValueError):
                Accountability(**p)

    def test_reject_float_bool_and_nonfinite(self):
        for value in (0.5, True, None, "nan", "1/0", "inf"):
            with self.subTest(value=value), self.assertRaises((ValueError, TypeError)):
                Accountability(1, value, 1, 1, 1)

    def test_fraction_conversion_and_frozen(self):
        a = Accountability("1/3", 1, 1, 1, 1)
        self.assertIsInstance(a.r, F)
        with self.assertRaises(AttributeError):
            a.r = 3

    def test_political_labels_do_not_change_payoffs(self):
        controls = named_controls()
        for left, right in zip(controls[:3], controls[3:]):
            self.assertNotEqual(left["label"], right["label"])
            self.assertEqual({k: v for k, v in left.items() if k != "label"},
                             {k: v for k, v in right.items() if k != "label"})

    def test_transfer_not_aggregate_loss(self):
        a = diversion_ledger(10)
        self.assertEqual(a["aggregate_change"], 0)
        self.assertEqual(a["ruler_change"] + a["residents_change"], 0)

    def test_real_losses_counted_once(self):
        a = diversion_ledger(10, 2, 3)
        self.assertEqual(a["ruler_change"], 8)
        self.assertEqual(a["residents_change"], -13)
        self.assertEqual(a["aggregate_change"], -5)
        self.assertEqual(a["ruler_change"] + a["residents_change"], a["aggregate_change"])

    def test_ledger_rejects_negative(self):
        for args in ((-1, 0, 0), (1, -1, 0), (1, 0, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                diversion_ledger(*args)

    def test_grid_replays_exactly(self):
        rows = sensitivity_grid()
        self.assertEqual(len(rows), 75)
        for row in rows:
            self.assertEqual(row, Accountability(**row["parameters"]).report())

    def test_json_exact_and_reproducible(self):
        r = accountability_experiment()
        self.assertEqual(r, accountability_experiment())
        self.assertEqual(json.loads(json.dumps(r)), r)
        self.assertEqual(sum(r["counts"].values()), 75)
        self.assertEqual(exact_json(F(1, 3)), "1/3")


if __name__ == "__main__":
    unittest.main()
