"""Recount from the raw TSV with SQL and compare against the published extract."""

import csv
from fractions import Fraction
import json
from pathlib import Path
import sqlite3
import sys


def audit(path, expected_path):
    columns = ("id_country", "id_reign", "year", "ascension", "descension",
               "dum_interregnum", "primogeniture", "reign_end", "deposed_our", "deposed_dow")
    with sqlite3.connect(":memory:") as db, path.open(encoding="utf-8", newline="") as f:
        db.execute("CREATE TABLE panel (" + ",".join(c + " INTEGER" for c in columns) + ")")
        db.executemany("INSERT INTO panel VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (tuple(int(float(row[k])) for k in columns)
                        for row in csv.DictReader(f, delimiter="\t")))
        db.execute("""
            CREATE TEMP TABLE spells AS
            SELECT id_country, id_reign, min(year) first, max(year) last,
                   min(ascension) accession, sum(reign_end) terminal,
                   min(primogeniture) <> max(primogeniture) changed,
                   sum(deposed_our) own, sum(deposed_dow) dow
            FROM panel WHERE dum_interregnum=0 GROUP BY id_country,id_reign
        """)
        report = json.loads(expected_path.read_text())
        assert db.execute("SELECT count(*) FROM panel").fetchone()[0] == 13823
        metadata = db.execute("""
            SELECT count(*), count(DISTINCT id_country), sum(first <> accession),
                   sum(terminal=0), sum(terminal=0 AND last=1799), sum(terminal=0 AND last<1799),
                   sum(terminal=1 AND accession=last), sum(changed), sum(own=1 AND dow=1),
                   sum(own=1 AND dow=0), sum(own=0 AND dow=1)
            FROM spells
        """).fetchone()
        assert metadata == tuple(report[k] for k in (
            "reign_records", "polities", "late_entry_excluded_from_accession_cohort",
            "terminal_row_not_observed", "cutoff_censored_1799", "earlier_end_of_coverage",
            "same_calendar_year_complete", "primogeniture_changes_within_observed_reign",
        )) + tuple(report["terminal_coding_overlap"][k] for k in ("both", "authors_only", "dow_only"))
        assert db.execute("""
            SELECT count(DISTINCT id_reign) FROM panel WHERE dum_interregnum=1
        """).fetchone()[0] == report["interregna_not_reigns"]
        for regime in (0, 1):
            for k in (1, 5, 10):
                # The horizon is a year on the accession calendar, not an elapsed duration.
                n, unknown, own, dow = db.execute("""
                    SELECT count(*), sum(s.terminal=0 AND s.last < s.accession+:k-1),
                           sum(s.last <= s.accession+:k-1 AND s.own=1),
                           sum(s.last <= s.accession+:k-1 AND s.dow=1)
                    FROM spells s JOIN panel p USING (id_country,id_reign)
                    WHERE p.year=s.accession AND s.first=s.accession AND p.primogeniture=:r
                """, {"k": k, "r": regime}).fetchone()
                for field, events in (("authors_deposition", own), ("dow_deposition", dow)):
                    target = report["by_inclusive_calendar_year_bin"][
                        f"source_label_{regime}_at_accession"][str(k)][field]
                    assert target == dict(n=n, events=events, unresolved_before_horizon=unknown,
                                          bounds=[str(Fraction(events, n)), str(Fraction(events+unknown, n))])
    print("Raw SQL independently matches 11 metadata totals and all 12 endpoint cells.")


if __name__ == "__main__":
    audit(Path(sys.argv[1]), Path(__file__).with_name("report.json"))
