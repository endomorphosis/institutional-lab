from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from institutional_lab.oregon_protected_windows import (
    FIXTURES, READINGS, evaluate_case, oregon_base, report, verify_sources, windows,
)


def fixture():
    return json.loads(FIXTURES.read_text(encoding="utf-8"))


def case(name):
    return next(x for x in fixture()["cases"] if x["case"] == name)


def protected(row):
    return [row["source_readings"][key]["modeled_protected_snapshot_portion_cents"] for key in READINGS]


class OregonProtectedWindowsTest(unittest.TestCase):
    def test_first_of_month_dispute_three_source_lineages_and_floor(self):
        row = evaluate_case(case("first_of_month_federal_deposit"))
        readings = row["source_readings"]
        self.assertEqual([readings[key]["first_book_date_inclusive"] for key in READINGS],
                         ["2027-01-28", "2026-12-28", "2026-12-28"])
        self.assertEqual({x["last_book_date_inclusive"] for x in readings.values()}, {"2027-02-28"})
        self.assertEqual([readings[key]["included_deposit_zero_based_indices"] for key in READINGS], [[], [0], [0]])
        self.assertEqual(protected(row), [260000, 350000, 350000])
        self.assertTrue(row["oregon_window_disagreement"])
        self.assertTrue(row["oregon_modeled_amount_disagreement"])
        self.assertTrue(row["source_comparison_review_flag"])
        self.assertEqual(set(row["conditional_same_snapshot_nested_floor_not_disposition_cents"].values()),
                         {350000})  # No double counting of the same dollars.

    def test_state_only_conflict_and_window_only_control(self):
        state = evaluate_case(case("first_of_month_oregon_only_workers_compensation"))
        self.assertEqual(protected(state), [260000, 350000, None])
        self.assertTrue(state["oregon_modeled_amount_disagreement"])
        self.assertEqual(state["source_readings"]["federal_part_212"]["status"],
                         "no_qualifying_deposit_customary_path")
        self.assertEqual(set(state["conditional_same_snapshot_nested_floor_not_disposition_cents"].values()), {None})
        control = evaluate_case(case("first_of_month_different_windows_same_amount"))
        self.assertTrue(control["oregon_window_disagreement"])
        self.assertFalse(control["oregon_modeled_amount_disagreement"])
        self.assertTrue(control["source_comparison_review_flag"])
        self.assertEqual(protected(control), [350000] * 3)

    def test_non_first_agrees_and_literal_alternate_calendar_clamps(self):
        nonfirst = evaluate_case(case("non_first_of_month"))
        self.assertFalse(nonfirst["oregon_window_disagreement"])
        self.assertFalse(nonfirst["source_comparison_review_flag"])
        self.assertEqual(protected(nonfirst), [350000] * 3)
        for review, expected_low in (
            (date(2027, 4, 1), (date(2027, 2, 28), date(2027, 1, 31), date(2027, 1, 31))),
            (date(2028, 4, 1), (date(2028, 2, 29), date(2028, 1, 31), date(2028, 1, 31))),
            (date(2027, 3, 31), (date(2027, 1, 30),) * 3),
        ):
            self.assertEqual(tuple(windows(review)[key][0] for key in READINGS), expected_low)

    def test_applicability_not_review_anchors_schedule_and_unknown_is_not_zero(self):
        old = evaluate_case(case("pre_adjustment_garnishment_reviewed_in_july"))
        new = evaluate_case(case("adjusted_garnishment_same_review_date"))
        self.assertEqual(old["review_date"], new["review_date"])
        self.assertEqual(protected(old), [250000, 250000, None])
        self.assertEqual(protected(new), [260000, 260000, None])
        self.assertEqual(oregon_base(date(2026, 7, 1)), ("published_amount", 260000))
        self.assertEqual(oregon_base(date(2024, 12, 31)), ("not_applicable_in_pinned_table", None))
        future = evaluate_case(case("after_published_oregon_schedule"))
        self.assertEqual(protected(future), [None, None, 350000])
        self.assertIsNone(future["oregon_modeled_amount_disagreement"])
        self.assertEqual(future["oregon_base_schedule_status"], "not_yet_determined_in_pinned_table")
        self.assertTrue(future["source_comparison_review_flag"])

    def test_date_only_endpoints_and_below_base_balance_snapshot(self):
        c = case("first_of_month_federal_deposit")
        c["same_effective_and_review_balance_cents"] = 60
        c["deposits"] = [
            {"book_date": book, "amount_cents": 100, "category": "federal_benefit_both"}
            for book in ("2026-12-27", "2026-12-28", "2027-01-28", "2027-02-28", "2027-03-01")
        ]
        row = evaluate_case(c)
        r = row["source_readings"]
        self.assertEqual(r["oregon_statute_literal"]["included_deposit_zero_based_indices"], [2, 3])
        self.assertEqual(r["oregon_prescribed_form_wording"]["included_deposit_zero_based_indices"], [1, 2, 3])
        self.assertEqual(r["federal_part_212"]["included_deposit_zero_based_indices"], [1, 2, 3])
        self.assertEqual(protected(row), [60] * 3)

    def test_invalid_inputs_and_uncertain_source_refused(self):
        for field, value in (("garnishment_applicability_date", "2027-03-02"),
                             ("review_date", "20270301"), ("same_effective_and_review_balance_cents", True),
                             ("deposits", [{"book_date": "2027-03-01", "amount_cents": 100, "category": "invented"}])):
            c = case("first_of_month_federal_deposit")
            c[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                evaluate_case(c)
        with TemporaryDirectory() as temp:
            (Path(temp)/"or18.html").write_bytes(b"fake")
            with self.assertRaisesRegex(ValueError, "pinned source"):
                verify_sources(temp)

    def test_deterministic_retained_report(self):
        data = json.dumps(report(fixture()), sort_keys=True, indent=2) + "\n"
        self.assertEqual(FIXTURES.with_name("report.json").read_text(encoding="utf-8"), data)
