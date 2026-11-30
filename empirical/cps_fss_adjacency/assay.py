"""Sharp calendar bounds conditional on reported CPS-FSS whole-day food shortfall."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import chain
import json
from pathlib import Path
from zipfile import ZipFile

YEARS = (2023, 2024)
HASHES = {
    2023: "54b3dfd49d89563b40907c81c5c7814ff99bf0d2c5e5e13d7017f703209cce4c",
    2024: "5764d1fde4e53eab06616cc9d07ef0d9dfce80db4dca653d394b4f91b492c48d",
}
INTERVIEWS = {2023: 30863, 2024: 32719}
TENURE = {1: "owned_or_buying", 2: "cash_rent", 3: "no_cash_rent"}
MISSING = {-9, -3, -2}
ROOT = "https://www2.census.gov/programs-surveys/cps/datasets"


def day_range(year, code):
    """HETSSHMF1 in attachment 7 of each year's technical documentation."""
    singles = 7 if year == 2023 else 5 if year == 2024 else None
    if singles is None:
        raise ValueError("unsupported archive year")
    if 1 <= code <= singles:
        return code, code
    if year == 2024 and code == 7:
        return 6, 7
    if code in (14, 21, 30):
        return {14: (8, 14), 21: (15, 21), 30: (22, 30)}[code]
    if code in MISSING:
        return 1, 30  # Parent says at least one day; no count detail.
    raise ValueError("unexpected count code within affirmative 30-day item")


def adjacency(lo, hi):
    if not 1 <= lo <= hi <= 30:
        raise ValueError("expected day-count interval within [1,30]")
    return int(lo >= 16), int(hi >= 2)


def read_records(path, year):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != HASHES[year]:
        raise ValueError("CPS release archive does not match its pinned digest")
    with ZipFile(path) as archive, archive.open(f"dec{year%100}pub.dat") as rows:
        refs = set()
        for line in rows:
            row = line.rstrip(b"\r\n")
            if len(row) != 1272:
                raise ValueError("unexpected fixed-width record size")

            def field(first, last):
                return int(row[first-1:last])

            if (field(57, 58) != 1 or field(1215, 1216) != 1
                    or field(118, 119) not in (40, 41)):
                continue
            key = (row[:15], row[70:75])
            if key in refs:
                raise ValueError("duplicate interviewed household")
            refs.add(key)
            if field(59, 60) == 1 and field(61, 62) in (6, 7) and field(122, 123) >= 18:
                yield (field(29, 30), field(1195, 1204), field(1086, 1087),
                       field(1090, 1091), field(1092, 1093))
        if len(refs) != INTERVIEWS[year]:
            raise ValueError("supplement interviews do not match Census technical documentation")


def audit_rows(rows, year):
    census = defaultdict(Counter)
    groups = defaultdict(list)
    for tenure, weight, annual, month, count in rows:
        if tenure not in TENURE or weight <= 0:
            raise ValueError("unexpected tenure code or nonpositive supplement weight")
        scope = TENURE[tenure]
        if annual not in ({-1, 1, 2} | MISSING) or month not in ({-1, 1, 2} | MISSING):
            raise ValueError("unexpected linked survey responses")
        if month == 1 and annual != 1:
            raise ValueError("affirmative day outside edited annual universe")
        census[scope][annual, month] += 1
        if month == 1:
            groups[scope].append((count, weight))
        elif count != -1 or (annual != 1) != (month == -1):
            raise ValueError("edited questionnaire skips did not reconcile")

    out = {}
    for scope in (*TENURE.values(), "all"):
        hist, weights = Counter(), Counter()
        pairs = (groups[scope] if scope != "all" else list(chain.from_iterable(groups.values())))
        lo_n = hi_n = lo_w = hi_w = repeated = total = 0
        for code, weight in pairs:
            hist[code] += 1
            weights[code] += weight
            lo, hi = day_range(year, code)
            guaranteed, possible = adjacency(lo, hi)
            lo_n += guaranteed
            hi_n += possible
            lo_w += weight*guaranteed
            hi_w += weight*possible
            repeated += weight*(lo >= 2)
            total += weight
        routing = census[scope] if scope != "all" else sum(census.values(), Counter())
        out[scope] = dict(
            eligible_households=sum(routing.values()), affirmative_households=len(pairs),
            routing_counts={f"{a},{b}": n for (a, b), n in routing.items()},
            count_codes=hist, count_code_weight_units=weights,
            unresolved_follow_up=sum(hist[c] for c in MISSING),
            adjacent_count_bounds=(lo_n, hi_n),
            adjacent_weighted_share_bounds=(Fraction(lo_w, total), Fraction(hi_w, total)) if total else None,
            # Contrast the guaranteed count-only repeat share with adjacency.
            at_least_two_days_guaranteed_weighted_share=Fraction(repeated, total) if total else None)
    return out


def build(archives):
    return dict(schema="institutional-lab/cps-fss-adjacency/v1",
                releases={y: dict(url=f"{ROOT}/{y}/supp/dec{y%100}pub.zip",
                                  sha256=HASHES[y], ref_interviews=INTERVIEWS[y],
                                  by_tenure=audit_rows(read_records(archives[y], y), y))
                          for y in YEARS},
                interpretation="Weighted calendar identification ranges conditional on a recorded "
                               "affirmative adult household response, not sampling intervals.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for year in YEARS:
        p.add_argument(f"--release-{year}", required=True, type=Path)
    args = p.parse_args()
    print(json.dumps(build({y: getattr(args, f"release_{y}") for y in YEARS}),
                     indent=2, sort_keys=True, default=str))
