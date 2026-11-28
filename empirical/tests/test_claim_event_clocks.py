import copy
import json
import sqlite3
import unittest

from empirical.claim_event_clocks.assay import INPUT, analyze, lags, order, report


class ClaimEventClocksTest(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(INPUT.read_bytes())

    def test_exact_report(self):
        expected = json.dumps(report(), indent=2, sort_keys=True) + "\n"
        self.assertEqual(INPUT.with_name("report.json").read_text(), expected)

    def test_source_roles_and_known_anchors(self):
        result = report()
        self.assertEqual(result["executive_clocks"]["tolstedt"]["office_end"], "2016-07-31")
        self.assertEqual(result["executive_clocks"]["tolstedt"]["temporary_exercise_restriction_start"],
                         "2016-09-27")
        rows = {r["id"]: r for r in result["actions"]}
        self.assertEqual(rows["stumpf-unvested"]["implementation_days_from_office_end"], [-15, -15])
        self.assertEqual(rows["stumpf-paid"]["implementation_days_from_office_end"], [177, 200])
        self.assertEqual(rows["tolstedt-options"]["implementation_days_from_office_end"], [250, 273])
        self.assertEqual(rows["tolstedt-unvested"]["order_vs_office_end"], "after")
        self.assertEqual(rows["tolstedt-unvested"]["order_vs_employment_end"], "same_day")

    def test_independent_sql_calendar_and_order(self):
        out = {r["id"]: r for r in report()["actions"]}
        rows = []
        for action in self.source["actions"]:
            sources = self.source["executives"][action["executive"]]
            for name, anchor in (
                ("decision", action["decision_date"]),
                ("office_end", sources["office_end"]),
                ("employment_end", sources["employment_end"]),
            ):
                rows.append((action["id"], name, anchor, *action["implementation_window"]))
        with sqlite3.connect(":memory:") as conn:
            conn.execute("CREATE TABLE clock(id, name, anchor, first, last)")
            conn.executemany("INSERT INTO clock VALUES (?, ?, ?, ?, ?)", rows)
            results = conn.execute("""
                SELECT id, name,
                       CAST(julianday(first)-julianday(anchor) AS INTEGER),
                       CAST(julianday(last)-julianday(anchor) AS INTEGER),
                       CASE WHEN last < anchor THEN 'before'
                            WHEN first > anchor THEN 'after'
                            WHEN first = anchor AND last = anchor THEN 'same_day'
                            ELSE 'not_identified' END
                FROM clock
            """).fetchall()
        self.assertEqual(len(results), 12)
        for identifier, name, lo, hi, signed_order in results:
            self.assertEqual(out[identifier][f"implementation_days_from_{name}"], [lo, hi])
            if name != "decision":
                self.assertEqual(out[identifier][f"order_vs_{name}"], signed_order)

    def test_missing_not_zero_and_interval_touch_not_strict(self):
        self.source["actions"][0]["implementation_window"] = None
        row = analyze(self.source)["actions"][0]
        self.assertIsNone(row["implementation_days_from_decision"])
        self.assertEqual(row["order_vs_office_end"], "unobserved")
        for interval in ([-1, 0], [0, 1], [-2, 3]):
            self.assertEqual(order(interval), "not_identified")
        self.assertEqual(order([0, 0]), "same_day")

    def test_invalid_dates_and_windows(self):
        for bad in (["20160925", "2016-09-27"],
                    ["2016-09-27", "2016-09-25"]):
            with self.assertRaises(ValueError):
                lags(bad, "2016-10-12")
        self.source["actions"][0]["implementation_window"] = ["2016-09-24", "2016-09-26"]
        with self.assertRaisesRegex(ValueError, "precedes"):
            analyze(self.source)

    def test_provenance_and_duplicate_validation(self):
        changed = copy.deepcopy(self.source)
        changed["actions"][0]["sources"].append("missing")
        with self.assertRaisesRegex(ValueError, "source"):
            analyze(changed)
        self.source["actions"].append(self.source["actions"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            analyze(self.source)
