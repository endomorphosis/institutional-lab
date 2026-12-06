"""SQL population oracle and literal squared-score check for the frozen report.

Uses only the pinned derived CSV and design. Optionally checks every projected
field against a locally supplied copy of the exact archived raw TSV.
"""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).parent
DERIVED = HERE.parent / "succession_ruler_records" / "reigns.csv"
RAW_HASH = "23b5740558bba45c50af20e99f38343451d8ed4dcc965c6cfefce7b9af14b4d7"
DESIGN_HASH = "87a73b5f245165fa12efccb768eac3d0600b19e4d0121b4c0d516282da8a3cea"
DERIVED_HASH = "530eeae1cee2f606756b6d447d9a8a9deec9711008c4196535023356a96685f2"


def _load(db, file):
    fields = ("polity", "reign", "ruler", "first", "last", "accession", "printed_end",
              "terminal_observed", "initial_primogeniture", "final_primogeniture",
              "primogeniture_changed", "authors_deposition", "dow_deposition")
    db.execute("CREATE TABLE reigns (" + ", ".join(f"{k} INTEGER NOT NULL" for k in fields)
               + ", PRIMARY KEY(polity,reign))")
    with file.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames) != fields:
            raise ValueError("Unexpected projection columns")
        db.executemany("INSERT INTO reigns VALUES (" + ",".join("?" * len(fields)) + ")",
                       (tuple(int(row[k]) for k in fields) for row in reader))


def audit_raw(db, file):
    if sha256(file.read_bytes()).hexdigest() != RAW_HASH:
        raise ValueError("Raw-source pin mismatch")
    columns = ("id_country", "id_reign", "id_monarch", "year", "ascension", "descension",
               "dum_interregnum", "reign_end", "primogeniture", "deposed_our", "deposed_dow")
    db.execute("CREATE TABLE panel (" + ",".join(c + " INTEGER" for c in columns) + ")")
    with file.open(newline="", encoding="utf-8") as handle:
        rows = csv.DictReader(handle, delimiter="\t")
        db.executemany("INSERT INTO panel VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                       (tuple(int(Decimal(row[k])) for k in columns) for row in rows))
    db.execute("""
        CREATE TEMP VIEW reconstructed AS
        WITH details AS (
          SELECT *,
            row_number() OVER (PARTITION BY id_country,id_reign ORDER BY year) AS left_rn,
            row_number() OVER (PARTITION BY id_country,id_reign ORDER BY year DESC) AS right_rn
          FROM panel WHERE dum_interregnum=0
        )
        SELECT id_country, id_reign, min(id_monarch), min(year), max(year),
               min(ascension), min(descension), max(reign_end),
               max(CASE WHEN left_rn=1 THEN primogeniture END),
               max(CASE WHEN right_rn=1 THEN primogeniture END),
               min(primogeniture) <> max(primogeniture),
               max(deposed_our), max(deposed_dow)
        FROM details GROUP BY id_country,id_reign
    """)
    assert db.execute("SELECT count(*) FROM panel").fetchone()[0] == 13823
    for a, b in (("reconstructed", "reigns"), ("reigns", "reconstructed")):
        assert db.execute(f"SELECT * FROM {a} EXCEPT SELECT * FROM {b}").fetchall() == []
    print("Pinned TSV independently reconstructs all 723 projected rows and 13 fields.")


def _mean(values):
    values = tuple(values)
    return sum(values, Fraction()) / len(values) if values else None


def _stats(rows):
    known = [row for row in rows if row[1] is not None]
    return dict(n=len(rows), resolved=len(known), unresolved=len(rows) - len(known),
                events_resolved=sum(r[1] for r in known),
                base_fallback=sum(r[4] for r in rows), label_fallback=sum(r[5] for r in rows),
                resolved_mean_gain=_mean(r[2 + r[1]] for r in known),
                paired_mean_gain_bounds=[_mean(r[2 + r[1]] if r[1] is not None else choose(r[2:4])
                                               for r in rows) for choose in (min, max)])


def _encode(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    raise TypeError(type(obj))


def _balanced(groups):
    resolved = [v["resolved_mean_gain"] for v in groups if v["resolved"]]
    return dict(resolved_mean_gain=_mean(resolved), paired_mean_gain_bounds=[
        _mean(g["paired_mean_gain_bounds"][i] for g in groups) for i in range(2)
    ])


def _fitting(db, in_training, in_evaluation, args, *, match_century):
    # Independent risk-set construction: SQL generates separate group counts on the
    # actual eligible binary outcomes, then joins each evaluation row to its groups.
    query = f"""
      WITH train AS (SELECT * FROM eligible WHERE target IS NOT NULL AND ({in_training})),
      pooled AS (SELECT count(*) as n, sum(target) as s FROM train),
      label_only AS (SELECT rule, count(*) as n, sum(target) as s FROM train GROUP BY rule),
      by_century AS (SELECT cent, count(*) as n, sum(target) as s FROM train GROUP BY cent),
      by_both AS (SELECT cent,rule,count(*) as n,sum(target) as s FROM train GROUP BY cent,rule)
      SELECT e.polity,e.target,p.n,p.s,l.n,l.s,c.n,c.s,b.n,b.s
      FROM eligible e CROSS JOIN pooled p
        LEFT JOIN label_only l ON l.rule=e.rule
        LEFT JOIN by_century c ON c.cent=e.cent
        LEFT JOIN by_both b ON b.cent=e.cent AND b.rule=e.rule
      WHERE ({in_evaluation})
      ORDER BY e.polity,e.reign
    """
    raw = db.execute(query, args).fetchall()
    assert raw and len({r[2] for r in raw}) == 1 and raw[0][2]
    scored = []
    for polity, target, n, s, nr, sr, nc, sc, nb, sb in raw:
        base_n, base_s = (nc, sc) if match_century else (n, s)
        lab_n, lab_s = (nb, sb) if match_century else (nr, sr)
        base = Fraction((s if base_n is None else base_s) + 1,
                        (n if base_n is None else base_n) + 2)
        labeled = base if lab_n is None else Fraction(lab_s + 1, lab_n + 2)
        g0 = (0 - base) ** 2 - (0 - labeled) ** 2
        g1 = (1 - base) ** 2 - (1 - labeled) ** 2
        scored.append((polity, target, g0, g1, int(base_n is None), int(lab_n is None)))
    return raw[0][2], scored


def independent(db, design):
    result = {}
    for coding in design["separate_codings"]:
        if coding not in ("authors_deposition", "dow_deposition"):
            raise ValueError("Unknown frozen practice coding")
        db.execute("DROP VIEW IF EXISTS eligible")
        db.execute(f"""
            CREATE TEMP VIEW eligible AS
            SELECT polity,reign,accession, accession / 100 AS cent,
              initial_primogeniture AS rule,
              CASE WHEN terminal_observed=0 AND last<accession+4 THEN NULL
                   WHEN terminal_observed=1 AND last<=accession+4 AND {coding}=1 THEN 1
                   ELSE 0 END AS target
            FROM reigns WHERE first=accession
        """)
        held = [row[0] for row in db.execute("SELECT DISTINCT polity FROM eligible ORDER BY polity")]
        lopo = {}
        for contrast, within in (("pooled_to_label", False), ("century_to_century_label", True)):
            folds, combined = {}, []
            for p in held:
                nt, score = _fitting(db, "polity <> :held", "e.polity = :held",
                                     {"held": p}, match_century=within)
                folds[str(p)] = {**_stats(score), "train_resolved": nt}
                combined.extend(score)
            lopo[contrast] = dict(folds=folds, reign_weighted=_stats(combined),
                                  polity_equal=_balanced(tuple(folds.values())))
        forward = {}
        for cutoff in design["forward_cutoffs"]:
            nt, score = _fitting(db, "accession + 4 < :c", "e.accession BETWEEN :c AND :c + 99",
                                 {"c": cutoff}, match_century=False)
            groups = tuple(_stats([r for r in score if r[0] == p])
                           for p in sorted({r[0] for r in score}))
            forward[str(cutoff)] = dict(**_stats(score), train_resolved=nt, polities=len(groups),
                                        polity_equal=_balanced(groups))
        result[coding] = dict(lopo=lopo, forward=forward)
    return result


def audit(report, *, raw_tsv=None, expected=None):
    if (sha256(DERIVED.read_bytes()).hexdigest() != DERIVED_HASH or
            sha256((HERE / "design.json").read_bytes()).hexdigest() != DESIGN_HASH):
        raise ValueError("Input pin mismatch")
    design = json.loads((HERE / "design.json").read_text())
    with sqlite3.connect(":memory:") as db:
        _load(db, DERIVED)
        if raw_tsv is not None:
            audit_raw(db, raw_tsv)
        n, late, p = db.execute("""
            SELECT count(*) FILTER (WHERE first=accession),
                   count(*) FILTER (WHERE first<>accession),
                   count(DISTINCT polity) FILTER (WHERE first=accession)
            FROM reigns
        """).fetchone()
        actual = dict(source_sha256=DERIVED_HASH, design_sha256=DESIGN_HASH,
                      horizon_bins=5, accessions=n, late_entry_excluded=late, polities=p,
                      codings=independent(db, design))
    encoded = json.loads(json.dumps(actual, default=_encode))
    if expected is not None:
        expected.write_text(json.dumps(encoded, indent=2, sort_keys=True) + "\n")
    checked = json.loads(report.read_text())
    # Check every key and leaf, with paths on mismatch.
    def compare(observed, exp, path=()):
        if isinstance(exp, dict):
            assert set(observed) == set(exp), "/".join(path)
            for name, value in exp.items():
                assert name in observed, "/".join((*path, name))
                compare(observed[name], value, (*path, name))
        else:
            assert observed == exp, ("/".join(path), observed, exp)
    compare(checked, encoded)
    print("SQL and literal squares match both codings, 108 holdout folds, and six forward windows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=HERE / "report.json")
    parser.add_argument("--raw-tsv", type=Path)
    parser.add_argument("--oracle-output", type=Path)
    args = parser.parse_args()
    audit(args.report, raw_tsv=args.raw_tsv, expected=args.oracle_output)
