"""Reconstruct the pinned aggregate report with a separate in-memory SQL audit."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
CLASSES = ("earlier", "at_or_after", "blank")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def timestamp(value):
    dt = datetime.fromisoformat(value)
    require(dt.utcoffset() is not None, "expected aware timestamp")
    return dt.astimezone(timezone.utc)


def load(path, spec, key):
    raw = path.read_bytes()
    require(len(raw) == spec["bytes"] and sha256(raw).hexdigest() == spec["sha256"],
            f"{key} source pin mismatch")
    doc = json.loads(raw)
    rows = doc["data"][key]
    require(type(doc["metadata"]["total_entries"]) is int
            and doc["metadata"]["total_entries"] == len(rows), f"{key} row count")
    return rows, doc["metadata"]["export_timestamp"]


def run(ato, agency):
    sources = json.loads((HERE / "sources.json").read_bytes())
    rows, published = load(ato, sources["ato"], "atos")
    mappings, agency_stamp = load(agency, sources["agency"], "agencies")
    compare = timestamp(published)
    timestamp(agency_stamp)
    db = sqlite3.connect(":memory:")
    db.executescript("""
        PRAGMA temp_store=MEMORY;
        CREATE TABLE issue (
          uid TEXT NOT NULL PRIMARY KEY CHECK(uid <> ''),
          product TEXT NOT NULL CHECK(product <> ''), agency TEXT NOT NULL,
          scope INT, instant INT, day INT
        );
        CREATE TABLE mapping (
          agency TEXT NOT NULL PRIMARY KEY CHECK(agency <> ''),
          parent TEXT NOT NULL CHECK(parent <> '')
        );
        CREATE VIEW scoped AS SELECT * FROM issue WHERE scope;
    """)
    for row in mappings:
        require(all(type(row[k]) is str for k in ("id", "parent_agency_id"))
                and type(row["is_cfo_act_agency"]) is bool, "malformed agency row")
        db.execute("INSERT INTO mapping VALUES (?,?)", (row["id"], row["parent_agency_id"]))
    for row in rows:
        require(all(type(row[k]) is str for k in ("uuid", "product_id", "agency_id", "exp_date"))
                and all(type(row[k]) is bool for k in ("is_active", "is_reuse", "is_uplift")),
                "malformed ATO row")
        instant = timestamp(row["exp_date"]) if row["exp_date"] else None
        db.execute("INSERT INTO issue VALUES (?,?,?,?,?,?)",
                   (row["uuid"], row["product_id"], row["agency_id"],
                    row["is_active"] and row["is_reuse"],
                    4 if instant is None else 1 << (instant >= compare),
                    4 if instant is None else 1 << (instant.date() >= compare.date())))
    scalar = lambda sql: db.execute(sql).fetchone()[0]
    groups = {}
    for mode, field, suffix in (
        ("literal", "s.agency", ""),
        ("nonblank", "s.agency", "WHERE s.agency <> ''"),
        ("parent", "m.parent", "JOIN mapping m ON m.agency = s.agency"),
    ):
        masks = dict(db.execute(f"""
            SELECT mask, COUNT(*) FROM (
              SELECT MAX(instant = 1) + 2 * MAX(instant = 2) + 4 * MAX(instant = 4) mask
              FROM scoped s {suffix}
              GROUP BY s.product, {field}
            ) GROUP BY mask
        """))
        groups[mode] = {
            "pairs": sum(masks.values()),
            "classes": {"+".join(label for i, label in enumerate(CLASSES) if m & (1 << i)): n
                        for m, n in masks.items()},
            "timestamp_witness_bounds": [
                sum(n for m, n in masks.items() if m & bit) for bit in (2, 6)
            ],
        }
    counts = {
        "all_rows": scalar("SELECT COUNT(*) FROM issue"),
        "agency_mapping_rows": scalar("SELECT COUNT(*) FROM mapping"),
        "active_reuse_rows": scalar("SELECT COUNT(*) FROM scoped"),
        "active_reuse_offerings": scalar("SELECT COUNT(DISTINCT product) FROM scoped"),
        "blank_agency_rows": scalar("SELECT COUNT(*) FROM scoped WHERE agency = ''"),
        "unmapped_agency_rows": scalar("""SELECT COUNT(*) FROM scoped s WHERE NOT EXISTS
                                         (SELECT 1 FROM mapping m WHERE m.agency = s.agency)"""),
    }
    expiration = {
        label: {cls: count.get(1 << i, 0) for i, cls in enumerate(CLASSES)}
        for label, count in (
            ("exact", dict(db.execute("SELECT instant, COUNT(*) FROM scoped GROUP BY instant"))),
            ("utc_day", dict(db.execute("SELECT day, COUNT(*) FROM scoped GROUP BY day"))),
        )
    }
    db.close()
    return {
        "schema": "fedramp-reuse-v1",
        "design_sha256": sha256((HERE / "DESIGN.md").read_bytes()).hexdigest(),
        "export_timestamp": published,
        "counts": counts, "expiration": expiration, "groups": groups,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("ato", "agency", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        actual = run(args.ato, args.agency)
        expected = json.loads(args.report.read_bytes())
        for field in sorted(actual.keys() | expected.keys()):
            require(actual.get(field) == expected.get(field), f"report mismatch: {field}")
    except (ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        # Keep SQLite diagnostics (which could contain raw values) out of CLI output.
        raise SystemExit("independent audit failed: " +
                         (str(exc) if type(exc) is ValueError and str(exc).startswith("report mismatch")
                          else "invalid pinned input")) from None
    print(f"independent SQL: {actual['counts']['all_rows']} ATO rows; "
          f"{actual['counts']['active_reuse_rows']} scoped; three grouping views; exact report")


if __name__ == "__main__":
    main()
