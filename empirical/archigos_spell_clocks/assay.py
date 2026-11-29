"""Version-pinned Archigos benchmark for effective leader-spell clocks."""
from collections import Counter
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
import argparse
import json
from pathlib import Path
import warnings

SOURCE = "https://rochester.edu/college/faculty/hgoemans/Archigos_4.1_stata14.dta"
SHA = "3e3b4092a7ac5a7e78cd86df6e6287c69027bf6fe60c9396adf136a39b1943ad"
ENTRIES = {"Regular", "Irregular", "Foreign Imposition", "Unknown"}
EXITS = {"Regular", "Irregular", "Foreign", "Natural Death", "Retired Due to Ill Health",
         "Suicide", "Still in Office", "Unknown"}
STRATA = ("Regular", "Irregular")
WINDOWS = {"training": (1950, 1974), "held_out": (1980, 2009), "right_edge": (2010, 2015)}
HORIZONS = (1, 5)
ENDPOINTS = {"strict": {"Irregular"}, "broad": {"Irregular", "Foreign"}}
RELEASE_END = date(2015, 12, 31)


def anniversary(start, years):
    """Calendar-years horizon; use February 28 for a non-leap anniversary."""
    if start.month == 2 and start.day == 29:
        try:
            return start.replace(year=start.year+years)
        except ValueError:
            return date(start.year+years, 2, 28)
    return start.replace(year=start.year+years)


def outcome(start, end, exit_type, years, targets):
    """1=event by horizon, 0=no event by horizon, None=unresolved."""
    if end < start or exit_type not in EXITS:
        raise ValueError("invalid spell")
    horizon = anniversary(start, years)
    if end > horizon:
        return 0
    if exit_type == "Still in Office":
        return None if end < horizon else 0
    if exit_type == "Unknown":
        return None
    return int(exit_type in targets)


def counted(statuses):
    n = sum(statuses.values())
    pos, neg, unknown = (statuses.get(j, 0) for j in (1, 0, None))
    if n != pos+neg+unknown:
        raise ValueError("invalid horizon cohort")
    return dict(n=n, events=pos, no_event=neg, unresolved=unknown,
                incidence_bounds=[F(pos, n), F(pos+unknown, n)] if n else None)


def brier_contrast(rows, pools, specific):
    """Sharp bounds on Brier(pooled) minus Brier(entry-specific)."""
    n, missing, lo, hi = 0, 0, F(0), F(0)
    for group in STRATA:
        p, q = pools, specific[group]
        gap0, gap1 = (p*p-q*q), ((1-p)**2-(1-q)**2)
        c = rows[group]
        known = c["events"]*gap1 + c["no_event"]*gap0
        lo += known+c["unresolved"]*min(gap0, gap1)
        hi += known+c["unresolved"]*max(gap0, gap1)
        n += c["n"]
        missing += c["unresolved"]
    return dict(n=n, unresolved=missing, brier_gap_pooled_minus_entry=[lo/n, hi/n])


def build(records):
    seen = set()
    cohorts = {name: [] for name in WINDOWS}
    excluded = Counter()
    for obs, code, t0, t1, entry, exit_type in records:
        if (not obs or obs in seen or entry not in ENTRIES or exit_type not in EXITS
                or not t0 <= t1 <= RELEASE_END):
            raise ValueError("invalid or duplicate source spell")
        seen.add(obs)
        for name, (a, b) in WINDOWS.items():
            if a <= t0.year <= b:
                cohorts[name].append((code, t0, t1, entry, exit_type))
                break
        else:
            excluded["buffer_1975_1979" if 1975 <= t0.year <= 1979 else "before_1950"] += 1
    summaries = {}
    for name, cohort in cohorts.items():
        cuts = []
        for h in HORIZONS:
            for target, labels in ENDPOINTS.items():
                counts = {g:Counter() for g in (*STRATA, "Other")}
                for _code, t0, t1, entry, exit_type in cohort:
                    counts[entry if entry in STRATA else "Other"][outcome(t0, t1, exit_type, h, labels)] += 1
                cuts.append(dict(years=h, endpoint=target, groups={g:counted(c) for g, c in counts.items()}))
        summaries[name] = dict(start_years=WINDOWS[name], spells=len(cohort),
                               state_codes=len({row[0] for row in cohort}), cuts=cuts)
    scores = []
    for a, b, c in zip(*(summaries[name]["cuts"] for name in WINDOWS), strict=True):
        if (b["years"], b["endpoint"]) != (a["years"], a["endpoint"]) or (c["years"], c["endpoint"]) != (a["years"], a["endpoint"]):
            raise ArithmeticError("mismatched report panels")
        train = [a["groups"][g] for g in STRATA]
        if any(x["unresolved"] for x in train):
            raise ValueError("training cohort must have resolved horizon labels")
        pooled = F(sum(x["events"] for x in train), sum(x["n"] for x in train))
        separate = {g:F(x["events"], x["n"]) for g, x in zip(STRATA, train, strict=True)}
        scores.append(dict(years=a["years"], endpoint=a["endpoint"],
                           train_pooled=pooled, train_by_entry=separate,
                           held_out=brier_contrast(b["groups"],pooled,separate),
                           right_edge=brier_contrast(c["groups"],pooled,separate)))
    return dict(schema="institutional-lab/archigos-spell-clocks/v1", source_url=SOURCE,
                source_sha256=SHA, source_spells=len(seen), excluded_spells=dict(excluded),
                cohorts=summaries, fixed_forecast_scores=scores)


def read_records(path):
    import pandas as pd  # Only for regeneration against the author-hosted Stata file.
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected Archigos release or bytes")
    cols = ["obsid", "ccode", "startdate", "enddate", "entry", "exit"]
    with warnings.catch_warnings():
        # Archive includes non-UTF8 strings in unselected fields; validate retained codes below.
        warnings.filterwarnings("ignore", category=UnicodeWarning, module="pandas")
        df = pd.read_stata(path, columns=cols, convert_dates=False)
    return [(o, int(code), date.fromisoformat(a), date.fromisoformat(b), i, e)
            for o, code, a, b, i, e in df[cols].itertuples(index=False, name=None)]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    print(json.dumps(build(read_records(args.source)), sort_keys=True, indent=2, default=str))
