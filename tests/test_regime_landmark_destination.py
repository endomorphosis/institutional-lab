from fractions import Fraction as F
from itertools import product
import json
import unittest

from validation.regime_landmark_destination import assay


class LandmarkDestinationTests(unittest.TestCase):
    def test_pair_preference_and_admission_do_not_hard_exclude(self):
        def pair(a, b, admitted=(True, True)):
            return [dict(destination=j, margin=m, accepted=q)
                    for j, m, q in zip((1, 2), (a, b), admitted)]
        self.assertEqual(assay.preferred(pair("2", "1", (False, True)), False), 1)
        self.assertEqual(assay.preferred(pair("2", "1", (False, True)), True), 2)
        self.assertIsNone(assay.preferred(pair("2", "1", (False, False)), True))
        for margins in ((None, "2"), ("0", "-3"), ("1", "1")):
            self.assertIsNone(assay.preferred(pair(*margins), False))
        self.assertEqual(assay.preferred(pair("1", "1", (True, False)), True), 1)

    def test_score_and_break_even_against_individual_one_hot(self):
        for hits, misses, uniform in product(range(7), repeat=3):
            total = hits + misses + uniform
            result = assay.score(dict(hit=hits, miss=misses, uniform=uniform))
            if not total:
                self.assertIsNone(result)
                continue
            scores = sum((p - 1)**2 + (1 - p)**2
                         for p in [F(3, 4)]*hits + [F(1, 4)]*misses + [F(1, 2)]*uniform)
            self.assertEqual(result, scores / total)
            self.assertEqual(result < F(1, 2), 5*(hits+misses) < 8*hits)

    def test_unchanged_cohort_and_unobserved_mover_remains_uniform(self):
        case = dict(founders=[[1, 0], [2, 0], [3, 1], [4, 1]],
                    trace=[dict(living=[[1, 2], [2, 2], [3, 1], [9, 1]])])
        rows = assay.count_endpoints(case, {1: (0, 1, 2)})
        self.assertEqual(rows["score_only"][0], dict(hit=0, miss=1, uniform=1))
        self.assertEqual(rows["score_with_opening_admission"][0], dict(hit=1, miss=0, uniform=1))
        for method in assay.METHODS:
            self.assertEqual(sum(sum(r.values()) for r in rows[method].values()), 2)
        with self.assertRaisesRegex(ArithmeticError, "origin disagree"):
            assay.count_endpoints(case, {1: (1, 0, 2)})

    def test_full_native_replay_and_coverage(self):
        raw = (assay.HERE / "report.json").read_bytes()
        self.assertEqual(assay.baseline.encode(assay.report()), raw)
        report = json.loads(raw)
        self.assertEqual(report["worlds"], 48)
        self.assertEqual(report["seeds"], [892, 893, 894, 895])
        self.assertEqual(len({(c["environment"], c["seed"], tuple(c["placement"]))
                              for c in report["cells"]}), 48)
        a, b = (report["combined"][name]["endpoint_movers"] for name in assay.METHODS)
        self.assertEqual(a, b)
        self.assertGreater(a, 0)
        for name in assay.METHODS:
            self.assertEqual(sum(v[name]["endpoint_movers"]
                                 for v in report["by_first_tick_crossing"].values()), a)
