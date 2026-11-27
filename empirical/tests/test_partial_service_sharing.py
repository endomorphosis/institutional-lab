import unittest
from fractions import Fraction as F

from validation.matched_exit_oversight.assay import report as matched_report
from validation.partial_service_sharing.assay import evaluate, minimum_uniform_cap, report, service_ledger


class PartialServiceSharingTests(unittest.TestCase):
    def test_rebuild_every_split_at_costly_thresholds(self):
        matched = matched_report()
        cases = ((0, 80), (0, 81), (100, 87), (100, 88), (199, 99),
                 (199, 100), (200, 100), (250, 120))
        for price, cap in cases:
            observed = []
            for b in range(301):
                target = []
                split = (b, 300-b)
                for incoming in (50, 200):
                    # Search both signed transfer directions without using
                    # the implementation's min(spare, excess, cap).
                    best = None
                    orig = sum(max(0, incoming-h) for h in split)
                    for flow in range(-cap, cap+1):
                        shift = (b-flow, 300-b+flow)
                        if min(shift) < 0:
                            continue
                        if flow > 0 and (shift[0] < incoming or shift[1] > incoming):
                            continue
                        if flow < 0 and (shift[1] < incoming or shift[0] > incoming):
                            continue
                        proposed = (500*sum(max(0, incoming-h) for h in shift)
                                    + price*abs(flow), abs(flow))
                        if best is None or proposed < best:
                            best = proposed
                    self.assertLessEqual(best[0], 500*orig)
                    target.append(best[0])
                expected = 30000 + F(target[0]-target[1], 2)
                result = evaluate(matched, split, cap, price)["swap_loss_reduction"]
                self.assertEqual(result, expected)
                observed.append(result)
            self.assertEqual(min(observed), observed[0])
            first = minimum_uniform_cap(price)
            self.assertEqual(min(observed) > 0, first is not None and cap >= first)

    def test_resource_loss_and_limits(self):
        self.assertEqual(service_ledger((200, 200), (50, 250), 31), {
            "sent_by_destination": {"b": 0, "c": 31},
            "residual_overload": {"b": 119, "c": 0},
        })
        self.assertEqual(minimum_uniform_cap(F(199, 2)), 88)
        with self.assertRaises(ValueError):
            minimum_uniform_cap(200.0)
        with self.assertRaises(ValueError):
            service_ledger((200, 200), (50, 250), -1)
        vals = report()["witnesses"]
        for name, value in (("original_50_250_no_sharing", -7500),
                            ("50_250_free_tie", 0),
                            ("50_250_first_free_gain", 250),
                            ("extreme_split_costly_first_uniform_gain", 100),
                            ("extreme_split_full_sharing_tie", 0)):
            self.assertEqual(vals[name]["swap_loss_reduction"], value)
