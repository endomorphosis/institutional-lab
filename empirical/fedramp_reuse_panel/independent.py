"""Recount matched FedRAMP snapshots using in-memory SQL and integer clocks."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3

HERE = Path(__file__).resolve().parent
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
QUERIES = {
    "scope": "SELECT DISTINCT product, agency FROM records WHERE sample=? AND active AND reuse",
    "witness": """SELECT DISTINCT product, agency FROM records
                  WHERE sample=? AND active AND reuse AND expiry>=?""",
}


def require(ok):
    if not ok:
        raise ValueError("invalid pinned input")


def time_us(value):
    require(type(value) is str and
            re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?(Z|[+-]\d{2}:\d{2})", value))
    stamped = datetime.fromisoformat(value)
    delta = stamped - EPOCH
    return (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds


def load(source):
    pins = json.loads((HERE / "sources.json").read_bytes())
    db = sqlite3.connect(":memory:")
    db.executescript("""
      PRAGMA temp_store=MEMORY;
      CREATE TABLE clocks (sample INTEGER PRIMARY KEY, us INTEGER NOT NULL);
      CREATE TABLE records (
        sample INTEGER, uid TEXT, product TEXT, agency TEXT,
        active INTEGER, reuse INTEGER, expiry INTEGER, expiry_raw TEXT,
        PRIMARY KEY(sample, uid));
      CREATE INDEX match_uid ON records(uid, sample);
      CREATE VIEW statuses AS
        SELECT r.*, CASE WHEN NOT(active AND reuse) THEN 'out_of_scope'
          WHEN expiry IS NULL THEN 'blank' WHEN expiry < c.us THEN 'earlier'
          ELSE 'at_or_after' END AS state
        FROM records r JOIN clocks c USING(sample);
    """)
    last = None
    for i, pin in enumerate(pins):
        raw = (source / pin["local_name"]).read_bytes()
        require(len(raw) == pin["bytes"] and hashlib.sha256(raw).hexdigest() == pin["sha256"])
        data = json.loads(raw)
        clock = time_us(data["metadata"]["export_timestamp"])
        require(last is None or clock > last)
        last = clock
        db.execute("INSERT INTO clocks VALUES (?,?)", (i, clock))
        rows = data["data"]["atos"]
        require(type(data["metadata"]["total_entries"]) is int
                and data["metadata"]["total_entries"] == len(rows))
        for row in rows:
            require(all(type(row[k]) is str for k in ("uuid", "product_id", "agency_id", "exp_date"))
                    and row["uuid"] and row["product_id"]
                    and all(type(row[k]) is bool for k in ("is_active", "is_reuse", "is_uplift")))
            raw_exp = row["exp_date"]
            db.execute("INSERT INTO records VALUES (?,?,?,?,?,?,?,?)",
                       (i, row["uuid"], row["product_id"], row["agency_id"], row["is_active"],
                        row["is_reuse"], time_us(raw_exp) if raw_exp else None, raw_exp))
    db.executescript("""CREATE TABLE state_index AS SELECT * FROM statuses;
        CREATE UNIQUE INDEX state_lookup ON state_index(sample, uid);""")
    return db, len(pins)


def compare(db, old, new):
    def one(sql, *args):
        return db.execute(sql, args).fetchone()[0]

    old_us, new_us = [one("SELECT us FROM clocks WHERE sample=?", i) for i in (old, new)]
    cohort = """WITH u(uid) AS (
        SELECT uid FROM records WHERE sample IN (?,?) GROUP BY uid)
        SELECT coalesce(a.state,'absent'), coalesce(b.state,'absent'), COUNT(*)
        FROM u LEFT JOIN state_index a ON a.sample=? AND a.uid=u.uid
        LEFT JOIN state_index b ON b.sample=? AND b.uid=u.uid GROUP BY 1,2"""
    transitions = {f"{x}->{y}": n for x, y, n in db.execute(cohort, (old, new, old, new))}
    f = " JOIN state_index b USING(uid) WHERE a.sample=? AND b.sample=?"
    fields = ("product", "agency", "active", "reuse", "expiry_raw")
    changes = {key: one(f"SELECT COUNT(*) FROM state_index a{f} AND a.{key}<>b.{key}", old, new)
               for key in fields}
    pure = one(f"""SELECT COUNT(*) FROM state_index a{f}
                   AND a.state='at_or_after' AND b.state='earlier'
                   AND a.expiry_raw=b.expiry_raw""", old, new)
    blanks = [one("SELECT COUNT(DISTINCT product) FROM records WHERE sample=? AND active AND reuse AND agency=''", i)
              for i in (old, new)]

    def bridge(query, a, b):
        sizes = [one(f"SELECT COUNT(*) FROM ({query})", *values) for values in (a, b)]
        added = one(f"SELECT COUNT(*) FROM ({query} EXCEPT {query})", *b, *a)
        removed = one(f"SELECT COUNT(*) FROM ({query} EXCEPT {query})", *a, *b)
        shared = one(f"SELECT COUNT(*) FROM ({query} INTERSECT {query})", *a, *b)
        require(sizes == [shared + removed, shared + added])
        return [*sizes, added, removed, shared]

    uuids = bridge("SELECT uid FROM records WHERE sample=?", (old,), (new,))
    scope = bridge(QUERIES["scope"], (old,), (new,))
    witness = bridge(QUERIES["witness"], (old, old_us), (new, new_us))
    rolled = bridge(QUERIES["witness"], (old, old_us), (old, new_us))
    after_roll = bridge(QUERIES["witness"], (old, new_us), (new, new_us))
    clock = rolled[2] - rolled[3]
    registry = after_roll[2] - after_roll[3]
    require(rolled[2] == 0 and clock + registry == witness[1] - witness[0])
    return {"transitions": transitions, "changes": changes, "pure_unchanged_crossings": pure,
            "blank_agency": blanks, "uuids": uuids, "pairs": scope, "witness": witness, "rolled": rolled,
            "after_roll": after_roll, "signed": [clock, registry]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    try:
        db, n = load(args.source)
        checks = [compare(db, i, i+1) for i in range(n-1)] + [compare(db, 0, n-1)]
        db.close()
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error):
        raise SystemExit("independent audit: invalid pinned input or failed identity") from None
    print(json.dumps(checks, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
