from copy import deepcopy
import json
import sqlite3
import unittest

from empirical.restatement_filing_lineage.assay import (
    CUTOFF, ERROR, INPUT, RECOVERY, analyze, frame_report, report,
)


class RestatementFilingLineageTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(INPUT.read_bytes())
        self.frame = frame_report()

    def test_report_and_same_amendment_membership(self):
        r = report()
        self.assertEqual(r, json.loads(INPUT.with_name("report.json").read_bytes()))
        self.assertEqual(len(r["lineages"]), 5)
        self.assertEqual(sum(g["proxy_observation"] is not None for g in r["lineages"]), 3)
        self.assertEqual({a["accession"] for g in r["lineages"] for a in g["annual_observations"]
                          if a["role"] == "amendment"},
                         {a["accession"] for a in self.frame["filings"]})
        self.assertIsNone(r["outcome_denominator"])

    def test_lesaka_later_unchecked_does_not_erase_original(self):
        r = report()
        g = next(x for x in r["lineages"] if x["cik"] == "0001041514")
        self.assertEqual(g["fiscal_end"], "2025-06-30")
        self.assertEqual(g["latest_annual_cover"], {ERROR: "unchecked", RECOVERY: "unchecked"})
        self.assertEqual(g["positive_error_correction_accessions"], ["0001562762-25-000245"])
        self.assertEqual([o["cover"][RECOVERY] for o in g["annual_observations"]],
                         ["unchecked", "unchecked"])
        self.assertEqual(g["proxy_observation"]["days_from_fiscal_end"], 121)
        self.assertEqual(r["error_correction_positive"], {
            "originals": 1, "amendments": 0, "latest_annual_only": 0, "ever_visible_within_lineage": 1,
        })

    def test_as_of_counts_and_proxy_accessions_against_sql(self):
        amend = {x["accession"]: x for x in self.frame["filings"]}
        rows = []
        proxies = []
        for g in self.data["lineages"]:
            original, a, proxy = (g[k] for k in ("original", "amendment", "proxy"))
            key = original["cik"], original["fiscal_end"]
            ma = amend[a["accession"]]
            rows.append((*key, original["accession"], original["filed_on"].replace("-", ""), 0,
                         int(original["cover"][ERROR] == "checked")))
            rows.append((*key, a["accession"], ma["filed"], 1,
                         int(ma["evidence"][ERROR]["cover"] == "checked")))
            if proxy:
                proxies.append((*key, proxy["accession"], proxy["filed_on"].replace("-", "")))
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE annual(cik TEXT, fy TEXT, id TEXT, issued TEXT, role INT, pos INT)")
            db.execute("CREATE TABLE proxy(cik TEXT, fy TEXT, id TEXT, issued TEXT)")
            db.executemany("INSERT INTO annual VALUES (?,?,?,?,?,?)", rows)
            db.executemany("INSERT INTO proxy VALUES (?,?,?,?)", proxies)
            for cutoff in ("2025-07-14", "2025-07-15", "2025-09-29", "2025-10-28", "2025-10-29",
                           "2026-02-03", "2026-02-04", "2026-02-06", "2026-03-26", "2026-03-27"):
                with self.subTest(cutoff=cutoff):
                    params = cutoff.replace("-", ""), cutoff.replace("-", "")
                    expected = list(db.execute("""
                        WITH public AS (
                            SELECT *, row_number() OVER
                              (PARTITION BY cik,fy ORDER BY issued DESC,role DESC) AS rank,
                              max(pos) OVER (PARTITION BY cik,fy) AS ever
                            FROM annual WHERE issued <= ?
                        )
                        SELECT annual.cik, annual.fy, annual.id, pos, ever, proxy.id
                        FROM public annual LEFT JOIN proxy
                            ON annual.cik=proxy.cik AND annual.fy=proxy.fy AND proxy.issued <= ?
                        WHERE rank=1 ORDER BY annual.cik,annual.fy
                    """, params))
                    actual = [(g["cik"], g["fiscal_end"], g["annual_observations"][-1]["accession"],
                               int(g["latest_annual_cover"][ERROR] == "checked"),
                               int(bool(g["positive_error_correction_accessions"])),
                               (g["proxy_observation"] or {}).get("accession"))
                              for g in report(cutoff)["lineages"]]
                    self.assertEqual(actual, expected)

    def test_filing_identity_date_and_frame_mismatches_fail(self):
        mutations = [
            (("amendment", "fiscal_end"), "2024-09-30"),
            (("original", "filed_on"), "2026-02-07"),
            (("proxy", "cik"), "0000002488"),
            (("proxy", "accession"), "0001562762-25-000245"),
        ]
        for (record, field), val in mutations:
            with self.subTest(record=record, field=field):
                data = deepcopy(self.data)
                g = next(x for x in data["lineages"] if x["original"]["cik"] == "0001041514")
                g[record][field] = val
                with self.assertRaises(ValueError):
                    analyze(data, self.frame, CUTOFF)
        bad = deepcopy(self.data)
        bad["lineages"].pop()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            analyze(bad, self.frame, CUTOFF)
        bad = deepcopy(self.data)
        bad["amendment_input_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "mismatched"):
            analyze(bad, self.frame, CUTOFF)
