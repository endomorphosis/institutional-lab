from datetime import date, datetime, timedelta
from fractions import Fraction
from itertools import product
import unittest

from institutional_lab.smartcard_day14_coverage import (
    Classification as C,
    LinkedWeek,
    ReportedStatus as S,
    audit_coverage,
    classify_week,
)


END = date(2012, 6, 24)


def day(offset):
    return None if offset is None else END + timedelta(days=offset)


def row(key, interview, status, collected=None):
    return LinkedWeek(key, END, day(interview), status, day(collected))


def synthetic_weeks():
    return (
        row("a", 19, S.PAID, 14),
        row("b", 19, S.PAID, 15),
        row("c", 13, S.UNPAID),
        row("d", 14, S.UNPAID),
        row("e", 15, S.UNPAID),
        row("f", 30, S.PAID),
        row("g", 13, S.PAID, 14),
    ), tuple("abcdefgh")


class SmartcardDay14CoverageTests(unittest.TestCase):
    def test_calendar_boundary(self):
        self.assertEqual(day(14), date(2012, 7, 8))
        self.assertEqual((date(2012, 7, 17) - END).days, 23)
        self.assertIs(classify_week(row("x", 14, S.PAID, 14)), C.TIMELY)
        self.assertIs(classify_week(row("x", 14, S.UNPAID)), C.INTERVIEW_TOO_EARLY)
        self.assertIs(classify_week(row("x", 15, S.UNPAID)), C.UNPAID_AFTER_DEADLINE)
        self.assertIs(classify_week(row("x", 15, S.PAID, 15)), C.LATE_RECEIPT)

    def test_bound_and_coverage(self):
        data, roster = synthetic_weeks()
        out = audit_coverage(data, owed_roster=roster)
        self.assertEqual(out.denominator, 8)
        self.assertEqual(out.observed, 7)
        self.assertEqual(out.resolved, 3)
        self.assertEqual(dict(out.counts), dict(zip(C, (1, 1, 1, 2, 1, 1, 1))))
        feasible = {Fraction(1 + sum(bits), 8) for bits in product((0, 1), repeat=5)}
        self.assertEqual(out.timely_bounds, (min(feasible), max(feasible)))

    def test_paid_only_is_not_a_denominator(self):
        data, roster = synthetic_weeks()
        paid = data[:2]
        unreconstructed = audit_coverage(paid)
        self.assertIsNone(unreconstructed.denominator)
        self.assertIsNone(unreconstructed.timely_bounds)
        pinned = audit_coverage(paid, owed_roster=roster)
        self.assertEqual(dict(pinned.counts)[C.UNLINKED_OWED_WEEK], 6)
        self.assertEqual(pinned.timely_bounds, (Fraction(1, 8), Fraction(7, 8)))

    def test_entirely_unlinked_and_empty(self):
        uncovered = audit_coverage([], owed_roster=["x", "y"])
        self.assertEqual(uncovered.timely_bounds, (0, 1))
        self.assertEqual(uncovered.denominator, 2)
        empty = audit_coverage([], owed_roster=[])
        self.assertIsNone(empty.timely_bounds)
        self.assertEqual(empty.denominator, 0)

    def test_duplicate_and_extra_keys_fail_closed(self):
        a = row("a", 14, S.PAID, 14)
        for data, roster in (((a, a), ("a",)), ((a,), ("b",)), ((a,), ("a", "a")),
                             ((a,), "a"), ((a,), ("",))):
            with self.subTest(data=data, roster=roster), self.assertRaises(ValueError):
                audit_coverage(data, owed_roster=roster)
        with self.assertRaises(ValueError):
            audit_coverage([a, a])

    def test_missing_and_conflicting_records_are_not_negatives(self):
        for rec in (row("a", None, S.PAID, 14), row("b", 18, S.PAID),
                    row("c", 18, S.UNKNOWN, 14), LinkedWeek("d", None, day(15), S.UNPAID)):
            self.assertIs(classify_week(rec), C.MISSING_INFORMATION)
        for rec in (row("a", 14, S.PAID, 15), row("b", 16, S.PAID, -1),
                    row("c", -1, S.UNPAID), row("d", 18, S.UNPAID, 14)):
            self.assertIs(classify_week(rec), C.INCONSISTENT_DATES)

    def test_non_normalized_input_is_rejected(self):
        with self.assertRaises(ValueError):
            LinkedWeek("a", datetime(2012, 6, 24), day(14), S.PAID, day(14))
        with self.assertRaises(ValueError):
            LinkedWeek("a", END, day(14), "paid", day(14))

    def test_aggregate_contains_no_identifiers(self):
        out = audit_coverage([row("private key", 14, S.PAID, 14)],
                             owed_roster=["private key", "missing key"])
        self.assertNotIn("private key", repr(out))
        self.assertNotIn("missing key", repr(out))


if __name__ == "__main__":
    unittest.main()
