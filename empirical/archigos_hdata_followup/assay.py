"""Cross-archive linkage audit; conditional continuation, not label replacement."""
from collections import Counter, defaultdict
import argparse
import csv
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import normalize
import warnings

from empirical.archigos_spell_clocks import assay as arch

HDATA = "https://www.su.se/download/18.7d392a0b19b2c02e51839b4/1767948924669/Leadership%20Survival%20Dataset_last%20update%2020250224.csv"
HDATA_SHA = "2a32ca2236ca931c7c74839dec7dd406881de931d17676af6869bf8624437c1b"
PRIOR = Path(arch.__file__).with_name("report.json")
PRIOR_SHA = "57ea84a977c1eef3f96fcda001320be2f727e92c8aff87eb04bb5d1c82bde526"


@dataclass(frozen=True)
class Spell:
    label: str
    person: str
    code: int
    name: tuple
    birth: int
    start: date
    end: date | None
    entry: str
    exit: str


def words(name):
    return tuple(re.findall("[a-z0-9]+", normalize("NFKD", name.casefold()).encode("ascii", "ignore").decode()))


def matching_names(a, b):
    """Require all Archigos name tokens in a contiguous H-DATA name span."""
    return bool(a and b) and any(b[i:i+len(a)] == a for i in range(len(b)-len(a)+1))


def integer(s):
    if not s or not s.strip():
        return None
    try:
        v = F(s)
    except (ValueError, ZeroDivisionError):
        return None
    return int(v) if v.denominator == 1 else None


def exact(row, stem):
    if integer(row[stem+"dateyearuncertainty"]) != 0:
        return None
    try:
        return date(*(integer(row[stem+"date"+part]) for part in ("year", "month", "day")))
    except (TypeError, ValueError):
        return None


def load_arch(path):
    import pandas as pd
    if sha256(path.read_bytes()).hexdigest() != arch.SHA:
        raise ValueError("wrong Archigos bytes")
    cols = ["obsid", "leadid", "ccode", "leader", "yrborn", "startdate", "enddate", "entry", "exit"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UnicodeWarning)
        df = pd.read_stata(path, columns=cols, convert_dates=False)
    return [Spell(o, lid, c, words(name), year, date.fromisoformat(a), date.fromisoformat(b), i, e)
            for o, lid, c, name, year, a, b, i, e in df[cols].itertuples(index=False, name=None)]


def load_hdata(path):
    if sha256(path.read_bytes()).hexdigest() != HDATA_SHA:
        raise ValueError("wrong H-DATA bytes")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            # Only sole de facto heads of state/government with explicit certainty.
            if (integer(r["Officetype"]) not in {0, 4} or r["Officetypeuncertainty"] != "0"
                    or r["Interregnum"] != "0"):
                continue
            code, birth, start = integer(r["Territorycode"]), integer(r["Birthyear"]), exact(r, "Entry")
            if not code or not birth or not start or r["Birthyearuncertainty"] != "0":
                continue
            end = exact(r, "Exit")
            if end and end < start:
                continue
            yield Spell(str(i), "", code, words(r["Name1"]), birth, start, end, "",
                        r["Exit"].strip() if r["Exituncertainty"] == "0" else "")


def cohort(records, window):
    lo, hi = arch.WINDOWS[window]
    return [a for a in records if lo <= a.start.year <= hi]


def candidate_index(hdata):
    lookup = defaultdict(list)
    for h in hdata:
        lookup[h.birth, h.start].append(h)
    return lookup


def candidates(a, lookup):
    return [h for h in lookup[a.birth, a.start] if matching_names(a.name, h.name)]


def crosswalk(calibration, lookup):
    edges = defaultdict(set)
    for a in calibration:
        if a.exit == "Still in Office":
            continue
        hits = candidates(a, lookup)
        if len(hits) == 1 and hits[0].end == a.end:
            edges[a.code, hits[0].code].add(a.person)
    a_deg, h_deg = (Counter(k[j] for k in edges) for j in (0, 1))
    return {a: h for (a, h), people in edges.items()
            if len(people) >= 2 and a_deg[a] == h_deg[h] == 1}


def links(frame, lookup, mapping):
    dispositions, provisional, reuse = {}, {}, Counter()
    for a in frame:
        if a.code not in mapping:
            dispositions[a.label] = "no_calibration_crosswalk"
            continue
        hits = [h for h in candidates(a, lookup) if h.code == mapping[a.code]]
        reuse.update(h.label for h in hits)
        if len(hits) != 1:
            dispositions[a.label] = "ambiguous" if hits else "no_exact_candidate"
        else:
            provisional[a.label] = hits[0]
    links = {a:h for a,h in provisional.items() if reuse[h.label] == 1}
    dispositions.update({a: "unique" if a in links else "reused_candidate" for a in provisional})
    return links, dispositions


def h_outcome(a, h, years, targets):
    """H-DATA same-row office outcome; uncertain or split-office exit stays unknown."""
    if h is None or h.end is None or h.end < a.start:
        return None
    cutoff = arch.anniversary(a.start, years)
    if h.end > cutoff:
        return 0
    if h.exit in {"", "7", "8", "1c", "5e"} or h.exit[0] not in "123456":
        return None
    return int((h.exit[0] == "5" and "Irregular" in targets)
               or (h.exit[0] == "6" and "Foreign" in targets))


def study(records, hdata, prior):
    index = candidate_index(hdata)
    mapping = crosswalk(cohort(records, "training"), index)
    hold, tail = cohort(records, "held_out"), cohort(records, "right_edge")
    # Enforce no reused H-DATA row on the joined evaluation frame.
    linked, reasons = links(hold+tail, index, mapping)
    runs = {}
    for name, frame in (("held_out", hold), ("right_edge", tail)):
        runs[name] = dict(linkage=dict(Counter(reasons[a.label] for a in frame)),
                          n=len(frame), linked_same_end_date=sum(
                              a.label in linked and linked[a.label].end == a.end for a in frame))
    scores = []
    for f in prior["fixed_forecast_scores"]:
        years, endpoint = f["years"], f["endpoint"]
        targets = arch.ENDPOINTS[endpoint]
        agreements, contradicted = Counter(), 0
        baseline, conditional = (defaultdict(Counter), defaultdict(Counter))
        for a in hold+tail:
            if a.entry not in arch.STRATA:
                continue
            y = arch.outcome(a.start, a.end, a.exit, years, targets)
            h = linked.get(a.label)
            z = h_outcome(a, h, years, targets)
            if a.start.year < 2010:
                if h is not None:
                    agreements[f"arch_{y}_hdata_{z}"] += 1
                    if y == 1 and h.end is not None and h.end > arch.anniversary(a.start, years):
                        contradicted += 1
            else:
                baseline[a.entry][y] += 1
                # Sensitivity only: a linked sole-office row beyond horizon
                # may count as continued effective tenure in this scenario.
                filled = (y is None and a.exit == "Still in Office" and h is not None
                          and h.end is not None and h.end > arch.anniversary(a.start, years))
                conditional[a.entry][0 if filled else y] += 1
        specific = {g:F(x) for g, x in f["train_by_entry"].items()}
        before, after = ({g:arch.counted(vals[g]) for g in arch.STRATA} for vals in (baseline, conditional))
        start, end = (arch.brier_contrast(vals, F(f["train_pooled"]), specific) for vals in (before, after))
        if json.loads(json.dumps(start, default=str)) != f["right_edge"]:
            raise ArithmeticError("original cohort or frozen score changed")
        scores.append(dict(years=years, endpoint=endpoint, holdout_linked_label_counts=dict(agreements),
                           holdout_continuation_conflicts=contradicted, archigos_only=start,
                           conditional_continuation=end,
                           conditionally_filled_by_entry={g:before[g]["unresolved"]-after[g]["unresolved"] for g in arch.STRATA}))
    return dict(schema="institutional-lab/archigos-hdata-continuation-audit/v1",
                hdata_csv=HDATA, hdata_sha256=HDATA_SHA, archigos_sha256=arch.SHA,
                prior_sha256=PRIOR_SHA, polity_pairs=len(mapping), evaluation=runs, scores=scores)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archigos", type=Path)
    p.add_argument("hdata", type=Path)
    args = p.parse_args()
    raw = PRIOR.read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError("prior aggregate changed")
    print(json.dumps(study(load_arch(args.archigos), load_hdata(args.hdata), json.loads(raw)),
                     indent=2, sort_keys=True, default=str))
