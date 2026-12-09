from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from institutional_lab.standby_exit_notice import matched_case, owner_margin, report


L = (6, 4, 6, 6)


class StandbyExitNoticeTests(unittest.TestCase):
    def test_strict_witness_adds_b_use_but_loses_total_exits(self):
        rows, exclusive, standby = matched_case(F(1, 2), 1, F(1, 2), True, 2)
        self.assertEqual((exclusive, standby), (("direct_c",), ("standby_b",)))
        base, option = rows["direct_c"], rows["standby_b"]
        self.assertEqual((base["y_utility"], option["y_utility"]), (4, 5))
        self.assertEqual((base["b_use"], option["b_use"]), (F(1, 2), 1))
        self.assertEqual((base["exits"], option["exits"]), (F(3, 2), 1))
        self.assertEqual((owner_margin(base, L), owner_margin(option, L)), (-2, 1))

    def test_inclusive_cutoff_keeps_fallback_and_owner_margin(self):
        by_notice = [matched_case(F(1, 2), 1, F(1, 2), True, n) for n in (0, 1, 2)]
        self.assertEqual(by_notice[0], by_notice[1])
        timely = by_notice[1][0]["standby_b"]
        self.assertEqual((timely["y_to_c"], timely["exits"], owner_margin(timely, L)),
                         (F(1, 2), F(3, 2), -2))
        self.assertEqual(by_notice[2][0]["standby_b"]["y_to_c"], 0)

    def test_matched_marginals_do_not_determine_choice(self):
        low, _, br_low = matched_case(F(1, 2), F(1, 2), 0, True, 2)
        high, _, br_high = matched_case(F(1, 2), F(1, 2), F(1, 2), True, 2)
        self.assertEqual((br_low, br_high), (("standby_b",), ("direct_c",)))
        self.assertEqual((low["standby_b"]["y_utility"], high["standby_b"]["y_utility"]), (5, 0))

    def test_preserves_positive_tie_and_zero_tie(self):
        _, _, tie = matched_case(F(1, 2), F(1, 2), F(3, 10), True, 2)
        self.assertEqual(tie, ("direct_c", "standby_b"))
        _, e, s = matched_case(1, 1, 1, False, 2)
        self.assertEqual((e, s), (("stay",), ("stay", "standby_b")))
        _, e, s = matched_case(1, 0, 0, True, 2)
        self.assertEqual((e, s), (("stay", "direct_c"), ("stay", "direct_c", "standby_b")))

    def test_closed_c_only_adds_exits_and_signed_ledger_is_separate(self):
        rows, exclusive, standby = matched_case(F(1, 2), 1, F(1, 2), False, 2)
        self.assertEqual((exclusive, standby), (("stay",), ("standby_b",)))
        self.assertNotIn("direct_c", rows)
        base, option = rows["stay"], rows["standby_b"]
        self.assertEqual(option["exits"] - base["exits"], F(1, 2))
        self.assertEqual([owner_margin(option, l) for l in (L, (6, 4, -6, 6), (6, 4, 0, 0))],
                         [1, 7, 4])

    def test_invalid_cohort_availability_and_clock_fail_closed(self):
        for args in ((1, 1, 0, True, 1), (-1, 0, 0, True, 1),
                     (0, 0, 0, 1, 1), (0, 0, 0, True, True),
                     (0, 0, 0, True, 0, -1), (0, 0, 0, True, F(1, 2))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                matched_case(*args)

    def test_frozen_grid_report(self):
        out = report()
        keys = {(r["px"], r["py"], r["overlap"], r["c_available"], r["notice"])
                for r in out["rows"]}
        self.assertEqual((len(keys), out["policy_rows"]), (204, 204))
        self.assertEqual(out["counts"], dict(paired_choices=254, paired_ledgers=1016,
                                             rising_b_falling_exits=12,
                                             restrict_to_extract=22, extract_to_restrict=0))
        for row in out["rows"]:
            for pair in row["pairs"]:
                self.assertGreaterEqual(pair["delta_b_use"], 0)
                if row["c_available"] and row["notice"] <= out["c_deadline"]:
                    self.assertEqual(pair["delta_exits"], 0)
                if not row["c_available"]:
                    self.assertGreaterEqual(pair["delta_exits"], 0)
        expected = json.dumps(out, default=str, sort_keys=True, separators=(",", ":")) + "\n"
        path = Path(__file__).resolve().parents[1] / "validation/standby_exit_notice/report.json"
        self.assertEqual(path.read_text(encoding="utf-8"), expected)
