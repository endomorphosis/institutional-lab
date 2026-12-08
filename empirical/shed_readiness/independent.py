"""Reproduce the privacy-filtered linked savings-band aggregates using SQL."""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
import sqlite3
import zipfile

HERE = Path(__file__).resolve().parent
PIN = "96b4c69aa981ba2bdf416daaf8b338bce93762632ba1dbdf3e0d8a8e8881aef4"
TOP = ("$500 to $999", "$1,000 to $1,999")
ORIGINAL = ("Under $100", "$100 to $499", *TOP, "$2,000 or more")
ALTERNATE = (*ORIGINAL[:-1], "$2,000 to $4,999", "$5,000 or more")


def require(ok):
    if not ok:
        raise ValueError("independent SHED audit failed")


def weight(raw):
    value = 10000*Q(raw)
    require(value > 0 and value.denominator == 1)
    return int(value)


def band(raw):
    return {"Under $100": 0, "$100 to $499": 1}.get(raw, 2)


def records(path, pin, wave):
    raw = path.read_bytes()
    require((len(raw), sha256(raw).hexdigest()) == (pin["bytes"], pin["sha256"]))
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(archive.namelist() == [pin["member"]])
        require(archive.getinfo(pin["member"]).file_size == pin["member_bytes"])
        with io.TextIOWrapper(archive.open(pin["member"]), encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            head = next(reader)
            require(len(head) == len(set(head)))
            fields = ("shedid", "EF7", "EF7_iflag")
            if wave == 2025:
                fields += ("panel_weight", "dov_ef7", "EF7A", "EF7A_iflag")
            idx = [head.index(f) for f in fields]
            for row in reader:
                require(len(row) == len(head))
                uid, ef7, imp7, *extra = [row[i] for i in idx]
                require(bool(uid) and imp7 in ("0", "1"))
                if wave == 2024:
                    require(ef7 in ORIGINAL)
                    yield uid, band(ef7), int(imp7)
                    continue
                panel, split, ef7a, imp7a = extra
                require(imp7a in ("0", "1"))
                if split == "1":
                    require(ef7 in ORIGINAL and ef7a == "" and imp7a == "0")
                    answer, imputed = ef7, imp7
                elif split == "0":
                    require(ef7a in ALTERNATE and ef7 == "" and imp7 == "0")
                    answer, imputed = ef7a, imp7a
                else:
                    require(False)
                yield uid, band(answer), int(imputed), int(split), weight(panel) if panel else None


def interval(cells, states):
    total = sum(w for _, _, _, w in cells)
    result = {}
    events = ("old", "new", "both", "gained", "lost", "switch", "net")
    endpoints = [[0, 0] for _ in events]
    for old, new, _, w in cells:
        transitions = [(a, b, a*b, (1-a)*b, a*(1-b), a != b, b-a)
                       for a, b in product(states[old], states[new])]
        for j, values in enumerate(zip(*transitions)):
            endpoints[j][0] += w*min(values)
            endpoints[j][1] += w*max(values)
    l0, u0 = endpoints[0]
    l1, u1 = endpoints[1]
    endpoints.append([max(0, l0 + l1 - total), min(u0, u1)])
    for key, bounds in zip((*events, "unlinked_both"), endpoints):
        result[key] = [round(Q(x*10000, total)) for x in bounds]
    return result


def build(old, new):
    manifest = (HERE.parent / "shed_panel" / "sources.json").read_bytes()
    require(sha256(manifest).hexdigest() == PIN)
    pin = json.loads(manifest)
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            PRAGMA temp_store=MEMORY;
            CREATE TABLE earlier (uid TEXT PRIMARY KEY, band INT, isimp INT);
            CREATE TABLE later (uid TEXT PRIMARY KEY, band INT, isimp INT, original INT, w INT);
            CREATE VIEW panel AS
              SELECT o.band AS a,n.band AS b,n.original AS same_form,n.w AS weight,
                (o.isimp=0 AND n.isimp=0) AS clean
              FROM later n JOIN earlier o USING(uid) WHERE n.w IS NOT NULL;
        """)
        db.executemany("INSERT INTO earlier VALUES (?,?,?)", records(old, pin["microdata_2024"], 2024))
        db.executemany("INSERT INTO later VALUES (?,?,?,?,?)", records(new, pin["microdata_2025"], 2025))
        n = db.execute("SELECT COUNT(*) FROM panel").fetchone()[0]
        require(n == db.execute("SELECT COUNT(*) FROM later WHERE w IS NOT NULL").fetchone()[0] == 4419)
        frames = {}
        for tag, clause in (("same_form", "same_form"), ("pooled_forms", "1"),
                            ("same_form_no_imputation", "same_form AND clean")):
            cells = list(db.execute(f"""
                SELECT a,b,COUNT(*),SUM(weight) FROM panel WHERE {clause} GROUP BY a,b
            """))
            if len(cells) != 9 or any(r[2] < 20 for r in cells):
                frames[tag] = dict(suppressed=True)
            else:
                frames[tag] = dict(n=sum(r[2] for r in cells), thresholds={
                    "400": interval(cells, ((0,), (0, 1), (1,))),
                    "500": interval(cells, ((0,), (0,), (1,))),
                })
    return dict(schema="shed-readiness-v1", source_manifest_sha256=PIN, panel_n=n, frames=frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old", "new", "report"):
        parser.add_argument("--"+name, type=Path, required=True)
    opt = parser.parse_args()
    try:
        actual = build(opt.old, opt.new)
        require(actual == json.loads(opt.report.read_bytes()))
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
        raise SystemExit("independent SHED audit failed") from None
    print("verified exact pinned SHED panel and privacy thresholds")
    print("independent SQL: all released basis-point endpoints and frame decisions matched")


if __name__ == "__main__":
    main()
