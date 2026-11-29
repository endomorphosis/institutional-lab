import json
from pathlib import Path
import unittest

from validation.regime_queue_request_audit import assay


def options(m1, m2, a1=True, a2=True):
    return [(0, 1, m1, a1, "admitted" if a1 else "capacity"),
            (0, 2, m2, a2, "admitted" if a2 else "capacity")]


class RegimeQueueRequestAuditTests(unittest.TestCase):
    def test_screen_abstentions_and_eligible_fallback(self):
        for fixture, label, selected in (
            (options(None, "2"), "incomplete_comparison", None),
            (options("-1", "0"), "nonpositive_margin", None),
            (options("2", "3", False, False), "positive_quotes_all_rejected", None),
            (options("2", "2"), "eligible_tie", None),
            (options("3", "2", False, True), "unique_eligible_positive", 2),
        ):
            self.assertEqual(assay.screen_options(fixture), (selected, label))

    def test_first_rejection_is_not_failure_if_fallback_commits(self):
        first = dict(event="migration_rejected", destination=1, reason="admission:capacity")
        last = dict(event="migration_committed", destination=2, reason="accepted",
                    admission={"reason": "admitted"},
                    scores={"benefit": "9/4", "moving_threshold": "1/4"})
        row = assay.request_path([first, last], options("3", "2", True, False), 1)
        self.assertEqual(row["disposition"], "fallback_commit")
        self.assertEqual(row["preferred_request_outcome"], "admission:capacity")
        self.assertEqual(row["committed_opening_quote"], "capacity")
        self.assertEqual(row["committed_live_quote"], "admitted")
        self.assertEqual(row["request_margins"], [None, "2"])
        with self.assertRaisesRegex(ArithmeticError, "request sequence"):
            assay.request_path([last, first], options("3", "2"), 1)

    def test_no_application_is_different_from_rejection(self):
        row = assay.request_path([dict(event="migration_no_application",
                                      reason="no_comparable_origin_observations")],
                                 options(None, None), None)
        self.assertEqual(row["disposition"], "no_application")
        self.assertEqual(row["requests"], [])
        self.assertIsNone(row["committed"])

    def test_published_discrepancies_match_risk_and_household_partitions(self):
        path = Path(assay.__file__).with_name("report.json")
        report = json.loads(path.read_bytes())
        self.assertEqual(report["worlds"], 48)
        self.assertEqual(report["forecast_archive_sha256"], assay.FORECAST_SHA256)
        for tick, expected in ((2, (31, 4)), (3, (16, 3))):
            for index, group in enumerate(("on_noncross", "off_cross")):
                records = [r for r in report["exceptions"] if r["tick"] == tick
                           and assay.group_name(r) == group]
                summary = report["pooled"][str(tick)][group]
                self.assertEqual(summary["households"], len(records))
                self.assertEqual(summary["founders"], expected[index])
                self.assertEqual(summary["founders"], sum(len(r["eligible"]) for r in records))
                for field in ("first_result", "queue_disposition", "opening_screen"):
                    self.assertEqual(sum(v["founders"] for v in summary[field].values()), expected[index])


if __name__ == "__main__":
    unittest.main()
