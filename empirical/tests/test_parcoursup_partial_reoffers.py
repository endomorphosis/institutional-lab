from collections import Counter
import itertools
import json
from pathlib import Path
import unittest

from empirical.parcoursup_reoffer_clock import partial
from empirical.parcoursup_reoffer_clock.benchmark import compatible_bounds


def links(assignment):
    return {(i, j) for i, j in enumerate(assignment) if j is not None}


class ParcoursupPartialReoffers(unittest.TestCase):
    def call(self, releases=(0, 1), offers=(2, 3), limit=2, cutoff=3, **kwargs):
        kwargs.setdefault("verified_census", True)
        return partial.partial_bounds(releases, offers, limit, observed_through=cutoff, **kwargs)

    def test_published_receipt_and_contrast(self):
        r = partial.synthetic_witness()
        self.assertEqual(r, json.loads(Path(partial.__file__).with_name("partial_report.json").read_text()))
        self.assertEqual(r["open_contrast"]["earlier_minus_later"], ["-1", "1"])
        self.assertEqual(r["closed_contrast"]["earlier_minus_later"], ["0", "1/2"])
        self.assertEqual(r["one_link_minimum"]["timely_count_bounds"], [0, 2])
        self.assertEqual(r["pinned_early"]["timely_share_bounds"], ["1/2", "1"])
        self.assertEqual(r["pinned_early_and_other_outside"]["timely_share_bounds"], ["1/2", "1/2"])
        self.assertEqual(r["later_open"]["admissible_matchings"], 7)

    def test_guards_do_not_publish_a_rate(self):
        self.assertEqual(self.call(verified_census=False), {"status": "unverified_census"})
        self.assertEqual(self.call((), ()), {"status": "empty_release_cohort"})
        self.assertEqual(self.call(offers=(2,), cutoff=2), {"status": "incomplete_deadline_followup"})
        self.assertEqual(partial.independent_cohort_contrast(self.call(verified_census=False), self.call()),
                         {"status": "unavailable"})
        self.assertEqual(self.call((2,), (1,), cutoff=4, pinned=((0, 0),)), {"status": "inconsistent_link_evidence"})
        self.assertEqual(self.call(link_count=(2, 2), outside_offers=(1,)),
                         {"status": "inconsistent_link_evidence"})

    def test_invalid_claims_and_indices(self):
        for kwargs in ({"verified_census": 1}, {"link_count": (2, 1)}, {"link_count": (0, 3)},
                       {"link_count": (False, 1)}, {"pinned": ((0, 1), (1, 1))},
                       {"outside_offers": (2,)}, {"outside_offers": (0, 0)},
                       {"outside_offers": (False,)}, {"pinned": ((0, 0),), "outside_offers": (0,)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.call(**kwargs)
        for args in (((0,), (4,), 0, 3), ((0,) * 9, (), 0, 0), ((False,), (), 0, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.call(*args)

    def test_denominator_and_tick_boundaries(self):
        self.assertEqual(self.call((0, 0, 1), (1,), 1, 2, pinned=((1, 0),))["timely_share_bounds"],
                         ["1/3", "1/3"])
        self.assertEqual(self.call((1, 1), (1, 2), 0, 2, link_count=(2, 2))["timely_count_bounds"], [1, 1])
        self.assertEqual(self.call((0, 1), (), 2, 3)["timely_share_bounds"], ["0", "0"])
        self.assertEqual(self.call((2,), (1,), 1, 3)["admissible_matchings"], 1)

    def test_closed_reduction_across_margins_and_pins(self):
        for r in itertools.product(range(3), repeat=2):
            for o in itertools.product(range(3), repeat=2):
                for w in range(3):
                    for pin in ((), ((0, 0),), ((1, 0),)):
                        closed = compatible_bounds(r, o, w, closed=True, pinned=pin)
                        out = self.call(r, o, w, 4, pinned=pin, link_count=(2, 2))
                        if closed["status"] == "conditional_bounds":
                            self.assertEqual(out["timely_share_bounds"], closed["timely_share_bounds"])
                            self.assertEqual(out["admissible_matchings"], closed["admissible_assignments"])
                        else:
                            self.assertEqual(out, {"status": "inconsistent_link_evidence"})

    def test_literal_edge_subset_counts_and_endpoint_replay(self):
        for r in itertools.product(range(3), repeat=2):
            for o in itertools.product(range(3), repeat=2):
                for w in range(3):
                    edges = [(i, j) for i, x in enumerate(r) for j, y in enumerate(o) if x <= y]
                    for lo, hi, pin, outside in ((0, 2, (), ()), (1, 2, (), (0,)), (0, 1, ((1, 1),), ())):
                        histogram = Counter()
                        for k in range(lo, hi + 1):
                            for world in itertools.combinations(edges, k):
                                if (not set(pin).issubset(world) or any(j in outside for i, j in world) or
                                        len({i for i, _ in world}) < k or len({j for _, j in world}) < k):
                                    continue
                                histogram[k, sum(o[j] - r[i] <= w for i, j in world)] += 1
                        result = self.call(r, o, w, 4, link_count=(lo, hi), pinned=pin, outside_offers=outside)
                        if not histogram:
                            self.assertEqual(result, {"status": "inconsistent_link_evidence"})
                            continue
                        self.assertEqual({(x["linked"], x["timely"]): x["matchings"]
                                          for x in result["joint_count_support"]}, histogram)
                        for (name, end) in zip(("lower", "upper"), result["timely_count_bounds"], strict=True):
                            world = links(result["endpoint_assignments"][name])
                            self.assertTrue(set(pin).issubset(world) and world.issubset(edges))
                            self.assertTrue(all(j not in outside for i, j in world))
                            self.assertEqual(len(world), len({j for _, j in world}))
                            self.assertEqual(sum(o[j] - r[i] <= w for i, j in world), end)
                            self.assertTrue(lo <= len(world) <= hi)

    def test_maximum_complete_batch_counts_by_combinatorics(self):
        from math import comb, factorial
        r = self.call((0,) * 8, (1,) * 8, 1, 1)
        self.assertEqual(r["joint_count_support"], [
            {"linked": k, "timely": k, "matchings": comb(8, k) ** 2 * factorial(k)} for k in range(9)
        ])


if __name__ == "__main__":
    unittest.main()
