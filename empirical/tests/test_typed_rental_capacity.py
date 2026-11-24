from functools import cache
from itertools import product
import unittest

from validation.typed_rental_capacity.assay import assay, capacity_audit, first_fit


@cache
def enumerate_assignments(queue, stock):
    """Independent finite oracle; branch on skipping and every feasible match."""
    if not queue:
        return 0
    required, *tail = queue
    tail = tuple(tail)
    best = enumerate_assignments(tail, stock)
    for tier, units in enumerate(stock):
        if tier >= required and units:
            left = stock[:tier] + (units - 1,) + stock[tier + 1:]
            best = max(best, 1 + enumerate_assignments(tail, left))
    return best


def count(assignment):
    return sum(tier is not None for tier in assignment)


class TypedRentalCapacityTest(unittest.TestCase):
    def test_asymmetric_compatibility(self):
        self.assertEqual(capacity_audit((0, 3), (3, 0))["maximum_households"], 0)
        self.assertEqual(capacity_audit((3, 0), (0, 3))["maximum_households"], 3)

    def test_oracle_and_feasibility_all_small_queues(self):
        checked = 0
        for stock in product(range(3), repeat=3):
            for n in range(5):
                for queue in product(range(3), repeat=n):
                    expected = enumerate_assignments(queue, stock)
                    demand = tuple(queue.count(t) for t in range(3))
                    result = capacity_audit(demand, stock)
                    self.assertEqual(result["maximum_households"], expected)
                    self.assertGreaterEqual(result["pooled_ceiling"], expected)
                    self.assertEqual(count(first_fit(queue, stock)), expected)
                    self.assertLessEqual(count(first_fit(queue, stock, largest=True)), expected)
                    witness = result["matching"]
                    self.assertTrue(all(0 <= r <= s < 3 and v > 0 for r, s, v in witness))
                    for tier in range(3):
                        sent = sum(v for r, _, v in witness if r == tier)
                        used = sum(v for _, s, v in witness if s == tier)
                        self.assertLessEqual(sent, demand[tier])
                        self.assertEqual(used + result["unused_by_tier"][tier], stock[tier])
                        self.assertGreaterEqual(result["unused_by_tier"][tier], 0)
                    checked += 1
        self.assertEqual(checked, 3267)

    def test_rollup_with_four_tiers(self):
        r = capacity_audit((1, 2, 1, 0), (5, 0, 1, 1))
        self.assertEqual(r["maximum_households"], 3)
        self.assertEqual([c["shortfall"] for c in r["cuts"]], [0, 1, 0, 0])

    def test_synthetic_rank_reversal_and_fifo_loss(self):
        keys = list(assay()["destinations"].values())
        self.assertEqual([r["pooled_ceiling"] for r in keys], [24, 20, 24])
        self.assertEqual([r["maximum_households"] for r in keys], [16, 20, 24])
        self.assertEqual([count(r["fifo_largest_fit"]) for r in keys], [12, 12, 12])
        self.assertEqual([count(r["fifo_smallest_fit"]) for r in keys], [16, 20, 24])

    def test_bad_inputs(self):
        for demand, stock in [([], []), ([1], [0, 0]), ([-1], [1]), ([False], [1]), ([1], [1.0])]:
            with self.assertRaises(ValueError):
                capacity_audit(demand, stock)
        for tier in (-1, 2, False):
            with self.assertRaises(ValueError):
                first_fit([tier], [1, 1])
