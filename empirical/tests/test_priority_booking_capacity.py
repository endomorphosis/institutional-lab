from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import unittest

from validation.priority_booking_capacity import assay as a
from validation.strategic_receiving_capacity.assay import board


class PriorityBookingCapacityTests(unittest.TestCase):
    def test_no_claim_recovers_the_previous_board(self):
        old = board((5, 5), (2, 2))
        for build, v in old.items():
            current = a.resolve(build, (0, 0))
            self.assertEqual((current.policy, current.origin_arrivals, current.destination_net),
                             (v.policy, v.arrivals, v.net_destination))

    def test_one_priority_booking_fills_both_slots_through_policy_response(self):
        one = a.resolve((1, 1), (1, 0))
        self.assertEqual((one.policy, one.origin_arrivals, one.priority_arrivals, one.destination_net),
                         ("display", (2, 1), (1, 0), (3, 3)))
        two = a.resolve((1, 1), (1, 1))
        self.assertEqual((two.origin_arrivals, two.priority_arrivals, two.destination_net),
                         ((2, 0), (1, 1), (3, 3)))

    def test_equal_marginals_different_equilibria(self):
        p = Q(3, 10)
        coincident = a.summarize(p, p, p)
        independent = a.summarize(p, p, p**2)
        disjoint = a.summarize(p, p, 0)
        threshold = a.summarize(p, p, Q(1, 5))
        self.assertEqual(coincident["pure_equilibria"], [(0, 1), (1, 0)])
        self.assertEqual(independent["pure_equilibria"], [(1, 1)])
        self.assertEqual(disjoint["pure_equilibria"], [(1, 1)])
        self.assertEqual(threshold["pure_equilibria"], [(0, 1), (1, 0), (1, 1)])
        self.assertEqual(independent["profiles"][-1], [(1, 1), (Q(11, 20), Q(11, 20)), Q(49, 100)])
        self.assertEqual(disjoint["profiles"][-1][-1], Q(2, 5))

    def test_state_sum_agrees_with_independent_closed_form(self):
        for w, x, y, z in product(range(4), repeat=4):
            n = w + x + y + z
            if not n:
                continue
            args = Q(y + z, n), Q(x + z, n), Q(z, n)
            report = a.summarize(*args, arrival_value=(7, 8), cost=(2, 3))
            quiet = Q(w, n)
            self.assertEqual(report["joint_claim_probabilities"], tuple(Q(v, n) for v in (w, x, y, z)))
            for (b, c), values, service in report["profiles"]:
                rate = 1 - quiet if b and c else 1
                self.assertEqual(values, (b * (7 * rate - 2), c * (8 * rate - 3)))
                self.assertEqual(service, b * c * quiet)

    def test_report_exact_and_probability_validation(self):
        pinned = Path(a.__file__).with_name("report.json").read_text()
        self.assertEqual(pinned, a.render(a.report()))
        for args in [(Q(2, 3), Q(2, 3), 0), (Q(1, 3), Q(1, 3), Q(1, 2)), (-1, 0, 0)]:
            with self.assertRaises(ValueError):
                a.law(*args)
        with self.assertRaises(TypeError):
            a.law(.3, Q(3, 10), 0)
