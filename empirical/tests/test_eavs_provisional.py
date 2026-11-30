from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import tempfile
import unittest

from empirical.eavs_provisional.provisional import overlap, read_source, summarize


def row(state, n, r, y, partial=None):
    return ((state, '0', 'fixture'), dict(E1a=n, E1b=y, E1c=partial, E2a=r))


class ProvisionalBallotTests(unittest.TestCase):
    def test_sharp_bounds_by_exhaustive_subset_oracle(self):
        for n in range(7):
            domain = tuple(range(n))
            for r in range(n+1):
                name = set(domain[:r])
                for a in range(n+1):
                    support = {len(name.intersection(v)) for v in combinations(domain, a)}
                    lo, hi = overlap(n, r, a)
                    self.assertEqual(support, set(range(lo, hi+1)))

    def test_all_aggregation_levels_use_the_same_rows(self):
        rows = [row('TX', 5, 4, 4), row('TX', 5, 1, 1), row('OR', 10, 8, 3)]
        p = summarize(rows, reason='E2a', outcome='full')
        self.assertEqual(p['margins'], [20, 13, 8])
        self.assertEqual(p['bounds'], dict(pooled=[1, 8], state=[1, 8], local=[4, 8]))
        p = summarize([rows[0], row('OR', 5, 1, 4)], reason='E2a', outcome='full')
        self.assertEqual(p['bounds'], dict(pooled=[3, 5], state=[3, 5], local=[3, 5]))
        p = summarize([row('TX', 5, 4, 1), row('OR', 5, 1, 4)], reason='E2a', outcome='full')
        self.assertEqual(p['bounds'], dict(pooled=[0, 5], state=[0, 2], local=[0, 2]))

    def test_missing_not_zero_and_impossible_counts_excluded(self):
        rows = [row('OR', None, 1, 4), row('OR', 0, None, None),
                row('OR', 10, 9, None), row('OR', 5, 6, 2),
                row('OR', 12, 7, 6), row('PR', 100, 7, 6)]
        p = summarize(rows, reason='E2a', outcome='full')
        self.assertEqual(p['margins'], [12, 7, 6])
        self.assertEqual(p['known_cast_including_excluded_rows'], 27)
        self.assertEqual(p['known_positive_cast_excluded'], 15)
        self.assertEqual(list(p['row_partition'].values()), [1]*5)

    def test_partial_frame_cannot_change_reason_denominator(self):
        rows = [row('OR', 10, 9, 2), row('OR', 10, 4, 4, 1), row('WA', 10, 3, 9, 2)]
        a = summarize(rows, reason='E2a', outcome='full', require_partial=True)
        b = summarize(rows, reason='E2a', outcome='full_or_partial')
        self.assertEqual(a['row_partition'], b['row_partition'])
        self.assertEqual(a['margins'], [10, 4, 4])
        self.assertEqual(b['margins'], [10, 4, 5])

    def test_absent_reason_denominator_returns_no_rate(self):
        p = summarize([row('OR', 17, 0, 9)], reason='E2a', outcome='full')
        self.assertIsNone(p['pooled_common_rate_compatible_with_local_bounds'])
        self.assertEqual(p['rate_bounds']['local'], [None, None])

    def test_reject_bad_integer_support_and_unpinned_archive(self):
        for v in ((4, 7, 2), (4, 2, -1), (3, True, 2), (F(2), 1, 1)):
            with self.assertRaises(ValueError):
                overlap(*v)
        with tempfile.NamedTemporaryFile() as dummy, self.assertRaisesRegex(ValueError, 'digest'):
            read_source(dummy.name, 2024)

    def test_retained_result_reconciles_every_state_and_coverage_frame(self):
        report = json.loads(Path("empirical/eavs_provisional/report.json").read_text())
        self.assertFalse(report["whole_society_validated"])
        for year in report["years"].values():
            source = year["source"]
            for panels in year["panels"].values():
                a = panels["full_on_matched_partial_frame"]
                b = panels["full_or_partial_on_matched_frame"]
                self.assertEqual(a["row_partition"], b["row_partition"])
                self.assertEqual(a["margins"][:2], b["margins"][:2])
                self.assertEqual(a["states"].keys(), b["states"].keys())
                for p in panels.values():
                    n, m, c = p["margins"]
                    self.assertEqual(sum(p["row_partition"].values())+source["territory_rows_omitted"],
                                     source["source_rows"])
                    self.assertEqual(p["known_cast_including_excluded_rows"]-
                                     p["known_positive_cast_excluded"], n)
                    states = list(p["states"].values())
                    self.assertEqual(p["margins"], [sum(r["margins"][i] for r in states)
                                                   for i in range(3)])
                    self.assertEqual(p["row_partition"]["retained"], sum(r["rows"] for r in states))
                    self.assertEqual(p["bounds"]["pooled"], list(overlap(n, m, c)))
                    for path, field in (("state", "state_pool_bounds"), ("local", "local_sum_bounds")):
                        self.assertEqual(p["bounds"][path], [sum(r[field][i] for r in states)
                                                           for i in range(2)])
                    self.assertEqual(p["rate_bounds"]["local"], [str(F(z, m)) for z in p["bounds"]["local"]])

    def test_2024_sdr_common_rate_compatibility_is_endpoint_and_frame_specific(self):
        p = json.loads(Path("empirical/eavs_provisional/report.json").read_text())
        profiles = p["years"]["2024"]["panels"]["same_day_registration"]
        full, matched, any_counted = (profiles[k] for k in ("full_available",
            "full_on_matched_partial_frame", "full_or_partial_on_matched_frame"))
        self.assertEqual(full["margins"], [553247, 165192, 406432])
        self.assertEqual(full["bounds"]["local"], [131648, 163979])
        self.assertFalse(full["pooled_common_rate_compatible_with_local_bounds"])
        self.assertTrue(matched["pooled_common_rate_compatible_with_local_bounds"])
        self.assertFalse(any_counted["pooled_common_rate_compatible_with_local_bounds"])
