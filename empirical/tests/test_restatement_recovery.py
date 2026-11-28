"""Use independent SQL windowing and source-coded expectations for the fixture."""
from copy import deepcopy
import json
import sqlite3
import unittest

from empirical.restatement_recovery.assay import INPUT, report, snapshot


class RestatementRecoveryTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(INPUT.read_bytes())

    def test_replay(self):
        self.assertEqual(report(), json.loads(INPUT.with_name("report.json").read_bytes()))

    def test_independently_coded_case_outcomes(self):
        rows = snapshot(self.data, "2026-08-10")
        self.assertEqual(
            [(r["cik"], r["restatement_date"], r["filed_on"], r["determination"],
              r["excess_usd"], r["reported_recovered_usd"], r["collection_date"])
             for r in rows],
            [("0001169445", "2025-03-17", "2026-04-30", "positive", 162621, 162621, None),
             ("0001169445", "2026-03-28", "2026-04-30", "positive", 28988, None, None),
             ("0001828972", "2025-12-31", "2026-04-23", "pending", None, None, None),
             ("0001834488", "2026-08-10", "2026-08-10", "no_recovery_required", 0, None, None)],
        )
        self.assertEqual(rows[1]["amount_undetermined_as_of"], "2025-12-31")
        self.assertTrue(rows[2]["expects_no_recovery"])

    def test_cutoffs_and_amendment_against_sql(self):
        # Synthetic replacement only to exercise version selection. It is
        # not a claim about BuzzFeed or any additional filing.
        data = self.data
        old = next(r for r in data["observations"] if r["determination"] == "pending")
        data["sources"]["synthetic"] = {"cik": old["cik"], "filed_on": "2026-05-01"}
        data["sources"]["synthetic_silent"] = {"cik": old["cik"], "filed_on": "2026-06-01"}
        data["observations"].insert(0, {
            **old, "source": "synthetic", "determination": "no_recovery_required",
            "excess_usd": 0, "expects_no_recovery": False,
        })
        with sqlite3.connect(":memory:") as con:
            con.execute("CREATE TABLE obs (cik TEXT, event TEXT, filed TEXT, excess INT, collection TEXT)")
            con.executemany("INSERT INTO obs VALUES (?, ?, ?, ?, ?)", [
                (r["cik"], r["restatement_date"], data["sources"][r["source"]]["filed_on"],
                 r["excess_usd"], r["collection"]) for r in data["observations"]
            ])
            for cutoff in ("2025-12-31", "2026-04-22", "2026-04-23", "2026-04-29",
                           "2026-04-30", "2026-05-01", "2026-06-01", "2026-08-09", "2026-08-10"):
                with self.subTest(cutoff=cutoff):
                    expected = list(con.execute("""
                        SELECT cik, event, filed, excess,
                               CASE WHEN collection = 'reported_full' THEN excess END,
                               CAST(julianday(filed) - julianday(event) AS INT)
                        FROM (
                            SELECT *, row_number() OVER (PARTITION BY cik, event ORDER BY filed DESC) AS n
                            FROM obs WHERE filed <= ?
                        )
                        WHERE n = 1 ORDER BY cik, event
                    """, (cutoff,)))
                    actual = [(r["cik"], r["restatement_date"], r["filed_on"], r["excess_usd"],
                               r["reported_recovered_usd"], r["filing_days_from_restatement"])
                              for r in snapshot(data, cutoff)]
                    self.assertEqual(actual, expected)
        self.assertEqual(snapshot(data, "2026-05-01"), snapshot(data, "2026-06-01"))

    def test_future_filing_not_exposed(self):
        early = report(cutoff="2026-04-29")
        self.assertEqual(set(early["filing_sources"]), {"buzzfeed_2026_proxy"})
        self.assertEqual(len(early["last_disclosed_observations"]), 1)

    def test_reject_mismatched_issuer_or_filing_before_case(self):
        for changes in ({"cik": "0001169445"}, {"restatement_date": "2026-08-11"}):
            data = deepcopy(self.data)
            data["observations"][0].update(changes)
            with self.assertRaisesRegex(ValueError, "issuer or chronology"):
                snapshot(data, "2026-08-10")

    def test_reject_wrong_amount_or_collection_states(self):
        for i, changes in ((0, {"excess_usd": False}), (1, {"excess_usd": 0}),
                           (1, {"collection": "reported_full"}), (2, {"excess_usd": 0}),
                           (3, {"expects_no_recovery": True})):
            data = deepcopy(self.data)
            data["observations"][i].update(changes)
            with self.assertRaises(ValueError):
                snapshot(data, "2026-08-10")

    def test_duplicate_same_case_same_day_is_ambiguous(self):
        self.data["observations"].append(dict(self.data["observations"][0]))
        with self.assertRaisesRegex(ValueError, "ambiguous same-day"):
            snapshot(self.data, "2026-08-10")
