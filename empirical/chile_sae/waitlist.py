"""Replay the observed Chile SAE wait-list transitions; emit aggregates only."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from .benchmark import OUTCOMES, SOURCE, records, rows_c, sha

FIELDS = (
    "mrun", "cod_nivel", "rbd_admitido", "cod_curso_admitido", "respuesta_postulante",
    "rbd_admitido_post_resp", "cod_curso_admitido_post_resp",
    "respuesta_postulante_post_lista_espera",
)
POST_CODES = (1, 3, 5, 6)


def _destination(school, course):
    if bool(school) != bool(course):
        raise ValueError("Half-missing D1 destination")
    return (int(school), int(course)) if school else (None, None)


def rows(path):
    for ident, grade, school, course, response, post_school, post_course, post in records(path, FIELDS):
        yield (int(ident), int(grade), *_destination(school, course), int(response),
               *_destination(post_school, post_course), int(post) if post else None)


def compute(choices, outcomes):
    with tempfile.TemporaryDirectory(prefix="sae-waitlist-") as tmp, closing(
            sqlite3.connect(Path(tmp) / "working.sqlite")) as db:
        db.executescript("""
            CREATE TABLE c(i INTEGER, l INTEGER, s INTEGER CHECK(s>0), c INTEGER CHECK(c>0),
                           r INTEGER CHECK(r>0), auto INTEGER CHECK(auto IN (0,1)),
                           PRIMARY KEY(i,r), UNIQUE(i,l,s,c)) WITHOUT ROWID;
            CREATE TABLE d(i INTEGER PRIMARY KEY, l INTEGER NOT NULL,
                           s INTEGER CHECK(s>0), c INTEGER CHECK(c>0),
                           r INTEGER NOT NULL CHECK(r BETWEEN 1 AND 7),
                           ps INTEGER CHECK(ps>0), pc INTEGER CHECK(pc>0),
                           pr INTEGER CHECK(pr IN (1,3,5,6)),
                           CHECK((s IS NULL)=(c IS NULL)),
                           CHECK((ps IS NULL)=(pc IS NULL)),
                           CHECK((ps IS NOT NULL)=(pr IS NOT NULL AND pr<>6)));
        """)
        try:
            db.executemany("INSERT INTO c VALUES(?,?,?,?,?,?)", choices)
            db.executemany("INSERT INTO d VALUES(?,?,?,?,?,?,?,?)", outcomes)
        except sqlite3.IntegrityError:
            raise ValueError("Duplicate or invalid choice, outcome, or response fields") from None
        if db.execute("""SELECT 1 FROM c LEFT JOIN d USING(i)
                     WHERE d.i IS NULL OR d.l<>c.l LIMIT 1""").fetchone():
            raise ValueError("C1 applicant and grade must match D1")

        db.executescript("""
            CREATE TABLE first AS SELECT i,min(r) r FROM c WHERE auto=0 GROUP BY i;
            CREATE UNIQUE INDEX first_i ON first(i);
            CREATE TABLE paired AS
                SELECT d.r,d.pr,
                    CASE WHEN d.s IS NULL THEN 'unassigned'
                         WHEN a.auto=0 AND a.r=f.r THEN 'first'
                         WHEN a.auto=0 THEN 'later'
                         WHEN a.auto=1 THEN 'continuity_only'
                         ELSE 'destination_unlinked' END initial,
                    CASE WHEN d.pr IS NULL THEN NULL
                         WHEN d.ps IS NULL THEN 'unassigned'
                         WHEN b.auto=0 AND b.r=f.r THEN 'first'
                         WHEN b.auto=0 THEN 'later'
                         WHEN b.auto=1 THEN 'continuity_only'
                         ELSE 'destination_unlinked' END post,
                    CASE WHEN d.s IS NOT NULL AND d.ps IS NOT NULL
                         THEN d.s<>d.ps END different_school,
                    CASE WHEN d.s IS NOT NULL AND d.ps IS NOT NULL
                         THEN d.s<>d.ps OR d.c<>d.pc END different_program
                FROM d LEFT JOIN first f USING(i)
                LEFT JOIN c a ON (d.i,d.l,d.s,d.c)=(a.i,a.l,a.s,a.c)
                LEFT JOIN c b ON (d.i,d.l,d.ps,d.pc)=(b.i,b.l,b.s,b.c);
        """)
        tab = {i: {j: 0 for j in OUTCOMES} for i in OUTCOMES}
        initial = dict.fromkeys(OUTCOMES, 0)
        for i, j, n in db.execute("SELECT initial, post, count(*) FROM paired GROUP BY initial,post"):
            initial[i] += n
            if j is not None:
                tab[i][j] += n
        responses = {str(i): dict.fromkeys(("not_recorded", *map(str, POST_CODES)), 0)
                     for i in range(1, 8)}
        for r, pr, n in db.execute("SELECT r,pr,count(*) FROM paired GROUP BY r,pr"):
            responses[str(r)]["not_recorded" if pr is None else str(pr)] = n
        both, switched_school, switched_program = db.execute("""
            SELECT count(different_program),coalesce(sum(different_school),0),
                coalesce(sum(different_program),0) FROM paired""").fetchone()

    observed = sum(sum(row.values()) for row in tab.values())
    terminal = {j: sum(row[j] for row in tab.values()) for j in OUTCOMES}
    post_first_gains = terminal["first"] - tab["first"]["first"]
    post_first_losses = sum(tab["first"].values()) - tab["first"]["first"]
    post_place_gains = sum(n for j, n in tab["unassigned"].items() if j != "unassigned")
    post_place_losses = terminal["unassigned"] - tab["unassigned"]["unassigned"]
    return {
        "applicants": sum(initial.values()),
        "initial_outcomes_all": initial,
        "response_code_counts": responses,
        "with_post_response": observed,
        "without_post_response": sum(initial.values()) - observed,
        "initial_to_post_observed": tab,
        "post_outcomes_observed": terminal,
        "first_choice_gains": post_first_gains,
        "first_choice_losses": post_first_losses,
        "first_choice_net_gain": post_first_gains - post_first_losses,
        "destination_gains": post_place_gains,
        "destination_losses": post_place_losses,
        "destination_net_gain": post_place_gains - post_place_losses,
        "destination_both_stages": both,
        "changed_school_both_stages": switched_school,
        "changed_program_both_stages": switched_program,
        "changed_program_or_placement_status": switched_program + post_place_gains + post_place_losses,
    }


def report(directory):
    source = json.loads(SOURCE.read_bytes())
    paths = {}
    for name in ("C1", "D1"):
        spec = source["tables"][name]
        path = directory / spec["file"]
        if sha(path) != spec["sha256"] or sha(directory / spec["dictionary"]) != spec["dictionary_sha256"]:
            raise ValueError(f"{name}: input or dictionary checksum mismatch")
        paths[name] = path
    summary = compute(rows_c(paths["C1"]), rows(paths["D1"]))
    if (summary["applicants"] != source["published"]["applicants"] or
            summary["applicants"] - summary["initial_outcomes_all"]["unassigned"]
            != source["published"]["initial_assigned_preprint"]):
        raise ArithmeticError("Initial assignment totals did not reconcile")
    return dict(schema="institutional-lab/chile-sae-observed-waitlist/v1",
                source_sha256=sha(SOURCE), application_year=source["application_year"],
                admission_year=source["admission_year"],
                scope="Within applicant, compare exact program endpoints only where D1 "
                      "records a post-wait-list response. Not final enrollment or a causal estimate.",
                **summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extracted_archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.extracted_archive), indent=2, sort_keys=True))
