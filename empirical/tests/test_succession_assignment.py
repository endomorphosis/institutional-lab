from fractions import Fraction as F
from itertools import product
import unittest

from empirical.succession.assignment import Confirmation as C, Turnover as T, describe, exact_fixture, provisional_status


class SuccessionAssignment(unittest.TestCase):
    def test_fully_observed_boolean_definition(self):
        for enacted, aligned, event in product((False, True), repeat=3):
            status = provisional_status(T(enacted, aligned, event))
            self.assertEqual(status is C.CONFIRMED, enacted and aligned and not event)
            self.assertEqual(status is C.NOT_ENACTED, not enacted)

    def test_unknown_does_not_become_no_deposition(self):
        self.assertIs(provisional_status(T(True, True, None)), C.UNKNOWN)
        self.assertIs(provisional_status(T(True, None, False)), C.UNKNOWN)
        self.assertIs(provisional_status(T(True, None, True)), C.FAILED)
        self.assertIs(provisional_status(T(True, False, None)), C.FAILED)
        result = describe([T(True, True, None), T(True, True, True)])
        self.assertEqual(result["enacted"]["completion_bounds"], (F(1, 2), 1))
        self.assertIsNone(result[C.CONFIRMED.value]["completion_bounds"])

    def test_identical_ex_ante_outcomes_make_retroactive_gap(self):
        fixture = exact_fixture()
        data = fixture["follow_up"]
        self.assertEqual(data["enacted"]["completion_bounds"], (F(1, 4),)*2)
        self.assertEqual(data["not_enacted"]["completion_bounds"], (F(1, 4),)*2)
        self.assertEqual(data[C.CONFIRMED.value]["completion_bounds"], (0, 0))
        self.assertEqual(data[C.FAILED.value]["completion_bounds"], (F(1, 2),)*2)
        self.assertIsNone(fixture["published_estimate_bias"])

    def test_rejects_untyped_events(self):
        with self.assertRaises(TypeError):
            T(True, False, 0)
        with self.assertRaises(TypeError):
            T(None, True, False)
        with self.assertRaises(TypeError):
            describe([{"enacted": True}])
