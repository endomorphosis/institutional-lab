import itertools
import json
import unittest

from empirical.irs_route_margins import one_route, replay


def score(t):
    return t[0][1] + t[1][2] + t[2][0] - t[1][0] - t[2][1] - t[0][2]


class IrsOneRouteTest(unittest.TestCase):
    def test_observed_and_error_transition(self):
        r = one_route.report()
        for case, want in (("exact_margins_and_same_state_counts", [-89265, 64983]),
                           ("plus_one_exact_directed_count", [2769, 2769])):
            self.assertEqual(r[case]["score_interval"], want)
        self.assertEqual(r["plus_simulated_count_error"]["461"]["score_interval"], [3, 5535])
        self.assertEqual(r["plus_simulated_count_error"]["462"]["score_interval"], [-3, 5541])
        i = replay.report()
        t = i["matched_returns"]
        stays = tuple(t[j][j] for j in range(3))
        for a, b in itertools.permutations(range(3), 2):
            for e in (0, 461, 462):
                n = t[a][b]
                x = one_route.identify(i["origin_totals"], i["destination_totals"], stays,
                                       [(a, b, n-e, n+e)])
                self.assertEqual(x["score_interval"], [2769-6*e, 2769+6*e])

    def test_exhaustive_small_offdiagonals(self):
        by_margins = {}
        for a, b, c, d, e, f in itertools.product(range(4), repeat=6):
            t = ((0, a, b), (c, 0, d), (e, f, 0))
            rows, cols = tuple(map(sum, t)), tuple(map(sum, zip(*t)))
            if max(rows) <= 3:
                by_margins.setdefault((rows, cols), []).append(t)
        for (rows, cols), witnesses in by_margins.items():
            for bands in ((), [(2, 0, 1, 2)], [(0, 2, 0, 1), (1, 2, 1, 2)]):
                x = one_route.identify(rows, cols, (0, 0, 0), bands)
                supported = {score(t) for t in witnesses
                             if all(a <= t[i][j] <= b for i, j, a, b in bands)}
                if not supported:
                    self.assertIsNone(x)
                    continue
                lo, hi = x["score_interval"]
                self.assertEqual(set(range(lo, hi+1, x["score_step"])), supported)
                for t, v in zip(x["endpoint_witnesses"], (lo, hi)):
                    self.assertIn(tuple(map(tuple, t)), witnesses)
                    self.assertEqual(score(t), v)
                    self.assertTrue(all(a <= t[i][j] <= b for i, j, a, b in bands))

    def test_reports_and_bad_input(self):
        self.assertEqual((replay.HERE / "one_route_report.json").read_text(),
                         json.dumps(one_route.report(), indent=1, sort_keys=True) + "\n")
        self.assertIsNone(one_route.identify((1, 0, 0), (1, 0, 0), (0, 0, 0)))
        self.assertIsNone(one_route.identify((2, 2, 2), (2, 2, 2), (0, 0, 0),
                                             [(0, 1, 0, 0), (0, 1, 2, 2)]))
        for band in [(0, 0, 0, 0), (True, 0, 0, 0), (2, 0, -1, 2), (2, 0, 2, 1)]:
            with self.assertRaises(ValueError):
                one_route.identify((2, 2, 2), (2, 2, 2), (0, 0, 0), [band])
