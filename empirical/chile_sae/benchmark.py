"""Replay initial Chile SAE matches using A1/C1/D1 only; emit aggregates only."""
import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path
import sqlite3
import tempfile
from contextlib import closing

SOURCE = Path(__file__).with_name("source.json")
OUTCOMES = ("first", "later", "continuity_only", "unassigned", "destination_unlinked")
BINS = ("no_submitted", "missing_program", "zero_vacancies", "positive_not_over",
        "positive_over")


def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def records(path, fields):
    with path.open(encoding="latin1", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        if reader.fieldnames is None or not set(fields) <= set(reader.fieldnames):
            raise ValueError(f"{path.name}: required columns missing")
        for r in reader:
            if None in r or any(r[k] is None for k in fields):
                raise ValueError(f"{path.name}: malformed record")
            yield tuple(r[k].strip() for k in fields)


def rows_a(path):
    for school, level, course, vacancies in records(path, ("rbd", "cod_nivel", "cod_curso", "vacantes")):
        yield int(school), int(level), int(course), int(vacancies)


def rows_c(path):
    fields = ("mrun", "cod_nivel", "rbd", "cod_curso", "preferencia_postulante", "agregada_por_continuidad")
    for row in records(path, fields):
        yield tuple(map(int, row))


def rows_d(path):
    fields = ("mrun", "cod_nivel", "rbd_admitido", "cod_curso_admitido")
    for ident, level, school, course in records(path, fields):
        if bool(school) != bool(course):
            raise ValueError("Half-missing initial destination")
        yield int(ident), int(level), (int(school) if school else None), (int(course) if course else None)


def compute(programs, choices, results):
    """Use a bounded-lifetime SQLite working store; no rows in the result."""
    with tempfile.TemporaryDirectory(prefix="sae-benchmark-") as tmp, closing(
            sqlite3.connect(str(Path(tmp) / "working.sqlite"))) as db:
        db.executescript("""
            CREATE TABLE a(s INTEGER CHECK(s>0), l INTEGER, c INTEGER CHECK(c>0),
                           v INTEGER CHECK(v>=0), PRIMARY KEY(s,l,c)) WITHOUT ROWID;
            CREATE TABLE c(i INTEGER, l INTEGER, s INTEGER CHECK(s>0), c INTEGER CHECK(c>0),
                           r INTEGER CHECK(r>0), auto INTEGER CHECK(auto IN (0,1)),
                           PRIMARY KEY(i,r), UNIQUE(i,l,s,c)) WITHOUT ROWID;
            CREATE TABLE d(i INTEGER PRIMARY KEY, l INTEGER NOT NULL, s INTEGER CHECK(s>0),
                           c INTEGER CHECK(c>0));
        """)
        try:
            db.executemany("INSERT INTO a VALUES(?,?,?,?)", programs)
            db.executemany("INSERT INTO c VALUES(?,?,?,?,?,?)", choices)
            db.executemany("INSERT INTO d VALUES(?,?,?,?)", results)
        except sqlite3.IntegrityError:
            raise ValueError("Duplicate key, invalid vacancy, rank, or program fields") from None
        scalar = lambda sql: db.execute(sql).fetchone()[0]
        if scalar("""SELECT count(*) FROM c LEFT JOIN d ON d.i=c.i
                     WHERE d.i IS NULL OR d.l<>c.l"""):
            raise ValueError("C1 applicant and level must match D1")
        if scalar("SELECT count(*) FROM d WHERE (s IS NULL)<>(c IS NULL)"):
            raise ValueError("Half-missing initial destination")
        db.executescript("""
            CREATE TABLE first_choice AS SELECT c.i,c.l,c.s,c.c,c.r FROM c JOIN
                (SELECT i,min(r) r FROM c WHERE auto=0 GROUP BY i) f USING(i,r);
            CREATE UNIQUE INDEX first_i ON first_choice(i);
            CREATE TABLE load AS SELECT s,l,c,count(*) demand FROM first_choice GROUP BY s,l,c;
            CREATE UNIQUE INDEX load_program ON load(s,l,c);
            CREATE VIEW outcome AS
                SELECT e.i,f.s AS fs,f.l AS fl,f.c AS fc,
                   CASE WHEN f.i IS NULL THEN 'no_submitted'
                        WHEN a.s IS NULL THEN 'missing_program'
                        WHEN a.v=0 THEN 'zero_vacancies'
                        WHEN ld.demand>a.v THEN 'positive_over'
                        ELSE 'positive_not_over' END AS bin,
                   CASE WHEN e.s IS NULL THEN 'unassigned'
                        WHEN k.auto=0 AND k.r=f.r THEN 'first'
                        WHEN k.auto=0 THEN 'later'
                        WHEN k.auto=1 THEN 'continuity_only'
                        ELSE 'destination_unlinked' END AS endpoint
                FROM d e LEFT JOIN first_choice f ON f.i=e.i
                LEFT JOIN load ld ON (ld.s,ld.l,ld.c)=(f.s,f.l,f.c)
                LEFT JOIN a ON (a.s,a.l,a.c)=(f.s,f.l,f.c)
                LEFT JOIN c k ON (k.i,k.l,k.s,k.c)=(e.i,e.l,e.s,e.c);
        """)
        grid = {b: {o: 0 for o in OUTCOMES} for b in BINS}
        for b, o, n in db.execute("SELECT bin, endpoint, count(*) FROM outcome GROUP BY bin,endpoint"):
            grid[b][o] = n
        prog, seats = db.execute("SELECT count(*),coalesce(sum(v),0) FROM a").fetchone()
        observed, demand_at_programs, shortage = db.execute("""
            SELECT count(*),coalesce(sum(load.demand),0),
                   coalesce(sum(max(0,load.demand-a.v)),0)
            FROM load JOIN a USING(s,l,c)""").fetchone()
        miss_link = scalar("SELECT count(*) FROM c LEFT JOIN a USING(s,l,c) WHERE a.s IS NULL")
        excess = scalar("""
            WITH accepted AS (
                SELECT fs s,fl l,fc c,count(*) n FROM outcome WHERE endpoint='first' GROUP BY fs,fl,fc
            ) SELECT coalesce(sum(max(0,n-v)),0) FROM accepted JOIN a USING(s,l,c)""")
        totals = {o:sum(grid[b][o] for b in BINS) for o in OUTCOMES}
        if sum(totals.values()) != scalar("SELECT count(*) FROM d"):
            raise ArithmeticError("Applicant counts did not reconcile")
        known_miss = sum(grid[b][o] for b in ("zero_vacancies", "positive_not_over", "positive_over")
                         for o in OUTCOMES if o != "first")
        if shortage > known_miss + excess:
            raise ArithmeticError("Known-program arithmetic shortfall bound violated")
        return dict(applicants=sum(totals.values()), programs=prog, published_vacancies=seats,
                    choice_rows=scalar("SELECT count(*) FROM c"),
                    continuity_choice_rows=scalar("SELECT count(*) FROM c WHERE auto=1"),
                    choice_rows_missing_a1_key=miss_link,
                    first_demand_at_known_programs=demand_at_programs,
                    known_programs_with_first_demand=observed,
                    vacancies_at_programs_with_no_first_demand=scalar(
                        "SELECT coalesce(sum(v),0) FROM a LEFT JOIN load USING(s,l,c) WHERE load.s IS NULL"),
                    pooled_first_choice_capacity_shortfall=max(0,scalar("SELECT count(*) FROM first_choice")-seats),
                    summed_known_program_first_demand_minus_vacancies_positive_parts=shortage,
                    first_assignments_above_published_vacancies_positive_parts=excess,
                    missed_first_at_known_programs=known_miss,
                    outcomes=totals, by_first_submitted_congestion=grid)


def report(directory):
    source = json.loads(SOURCE.read_bytes())
    inputs = []
    for name in ("A1","C1","D1"):
        spec=source["tables"][name]
        path=directory/spec["file"]
        if sha(path)!=spec["sha256"] or sha(directory/spec["dictionary"])!=spec["dictionary_sha256"]:
            raise ValueError(f"{name}: input or dictionary checksum mismatch")
        inputs.append(path)
    summary=compute(rows_a(inputs[0]),rows_c(inputs[1]),rows_d(inputs[2]))
    pub=source["published"]
    if (summary["applicants"],summary["published_vacancies"],
            summary["applicants"]-summary["outcomes"]["unassigned"]) != (
            pub["applicants"],pub["vacancies"],pub["initial_assigned_preprint"]):
        raise ArithmeticError("Official national totals did not reconcile")
    comparison = {}
    for key, label in zip(OUTCOMES[:4], ("first_choice", "later_choice", "continuity", "unassigned"), strict=True):
        observed = (2000 * summary["outcomes"][key] + summary["applicants"]) // (2 * summary["applicants"])
        reported = pub[f"{label}_tenths_percent_ministry"]
        comparison[key] = dict(exact_program_replay_tenths_percent=observed,
                               ministry_graph_tenths_percent=reported,
                               replay_minus_ministry=observed-reported)
    return dict(schema="institutional-lab/chile-sae-observed-first-load/v1", source_sha256=sha(SOURCE),
                application_year=source["application_year"], admission_year=source["admission_year"],
                published=pub, ministry_graph_comparison=comparison,
                scope="Exact D1 initial program codes against submitted C1 lists and A1 vacancies. "
                      "Not final enrollment, system replay, or a causal priority estimate.", **summary)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extracted_archive",type=Path)
    args=parser.parse_args()
    print(json.dumps(report(args.extracted_archive),indent=2,sort_keys=True))
