"""Partial identification from official EAC provisional-ballot margins."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

STATES = frozenset("AK AL AR AZ CA CO CT DC DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT NC ND NE NH NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY".split())
TERRITORIES = frozenset("AS GU MP PR VI".split())
SOURCE = {
    2022: (
        "https://www.eac.gov/sites/default/files/2023-12/2022_EAVS_for_Public_Release_nolabel_V1.1_CSV.zip",
        "063a38eca8ee1e82aa4b60ef33eee124a58bd288f10d05126957620719d32acc",
        "2022_EAVS_for_Public_Release_nolabel_V1.1_CSV.csv", 6460),
    2024: (
        "https://www.eac.gov/sites/default/files/2026-02/2024_EAVS_for_Public_Release_nolabel_V2_csv.zip",
        "4073b9f48e1791d44a78ddc543379f6c040c31ce733dfa47676330b4d7f6d6df",
        "2024_EAVS_for_Public_Release_nolabel_V2.csv", 6461),
}
PARTITIONS = ("retained", "unreported_cast", "zero_cast", "unreported_required_margin",
              "inconsistent_required_margin")


def overlap(n, reason, counted):
    """Sharp integer interval given two subset sizes of a common population."""
    if any(type(k) is not int for k in (n, reason, counted)) or not (
            0 <= reason <= n and 0 <= counted <= n):
        raise ValueError("subset sizes must be nonnegative integers at most the total")
    return max(0, reason + counted - n), min(reason, counted)


def _field(value):
    # Do not promote unavailable, not applicable or empty cells to zero.
    if value in ("", "-88", "-99"):
        return None
    if not re.fullmatch(r"[0-9]+", value or ""):
        raise ValueError(f"unexpected EAVS count encoding: {value!r}")
    return int(value)


def read_source(path, year):
    url, sha, member, expected_rows = SOURCE[year]
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"unexpected {year} EAVS archive digest")
    reasons = ("E2a", "E2i") if year == 2024 else ("E2a",)
    columns = ("E1a", "E1b", "E1c", *reasons)
    rows = []
    with zipfile.ZipFile(path) as archive:
        if archive.namelist() != [member]:
            raise ValueError(f"unexpected EAVS archive member: {member}")
        with archive.open(member) as raw:
            records = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""),
                                     strict=True)
            names = records.fieldnames
            if len(names) != len(set(names)) or not set(
                    (*columns, "State_Abbr", "FIPSCode", "Jurisdiction_Name")) <= set(names):
                raise ValueError("unexpected EAVS schema")
            for row in records:
                key = (row["State_Abbr"], row["FIPSCode"], row["Jurisdiction_Name"])
                if key[0] not in STATES | TERRITORIES or not all(key[1:]) or None in row:
                    raise ValueError("unexpected jurisdiction record")
                rows.append((key, {c: _field(row[c]) for c in columns}))
    if len(rows) != expected_rows or len({key for key, _ in rows}) != len(rows):
        raise ValueError("unexpected EAVS row count or duplicate source identity")
    short_keys = Counter(key[:2] for key, _ in rows)
    duplicated = sorted(key for key, count in short_keys.items() if count > 1)
    # The named duplicate in the pinned 2022 release has zero submitted
    # ballots on both rows. Preserve both rows in coverage counts.
    if ((year == 2024 and duplicated) or
        (year == 2022 and (len(duplicated) != 1 or duplicated[0][0] != "WI" or
         any(row["E1a"] != 0 or "GREENVILLE - OUTAGAMIE COUNTY" not in key[2]
             for key, row in rows if key[:2] in duplicated)))):
        raise ValueError("unexpected jurisdiction-code collision")
    return rows, dict(url=url, archive_sha256=sha, member=member, source_rows=len(rows),
                      duplicate_state_codes_with_zero_cast=[list(k) for k in duplicated],
                      territory_rows_omitted=sum(key[0] in TERRITORIES for key, _ in rows))


def _sum_bounds(bounds):
    lo = hi = 0
    for a, b in bounds:
        lo += a
        hi += b
    return lo, hi


def _fraction(a, b):
    return str(Fraction(a, b)) if b else None


def summarize(rows, *, reason, outcome, require_partial=False):
    """Keep complete required margins; never infer or repair unavailable cells."""
    if outcome not in ("full", "full_or_partial"):
        raise ValueError("unsupported outcome")
    if reason not in ("E2a", "E2i"):
        raise ValueError("unsupported reason")
    need_partial = outcome == "full_or_partial" or require_partial
    reasons = dict.fromkeys(PARTITIONS, 0)
    known_cast = excluded_cast = 0
    cells = defaultdict(list)
    for (state, _, _), row in rows:
        if state not in STATES:
            continue
        n, r, y, p = (row[k] for k in ("E1a", reason, "E1b", "E1c"))
        if n is None:
            label = "unreported_cast"
        elif not n:
            label = "zero_cast"
        else:
            known_cast += n
            if r is None or y is None or (need_partial and p is None):
                label = "unreported_required_margin"
            elif max(r, y + p if need_partial else y) > n:
                label = "inconsistent_required_margin"
            else:
                label = "retained"
                cells[state].append((n, r, y + p if outcome == "full_or_partial" else y))
            if label != "retained":
                excluded_cast += n
        reasons[label] += 1

    def counts(records):
        return tuple(sum(col) for col in zip(*records)) if records else (0, 0, 0)

    states = {}
    all_rows = []
    for state, records in sorted(cells.items()):
        margins = counts(records)
        all_rows.extend(records)
        states[state] = dict(rows=len(records), margins=list(margins),
                             state_pool_bounds=list(overlap(*margins)),
                             local_sum_bounds=list(_sum_bounds(overlap(*r) for r in records)))
    n, m, a = counts(all_rows)
    pooled = overlap(n, m, a)
    state = _sum_bounds(s["state_pool_bounds"] for s in states.values())
    local = _sum_bounds(s["local_sum_bounds"] for s in states.values())
    if not pooled[0] <= state[0] <= local[0] <= local[1] <= state[1] <= pooled[1]:
        raise ArithmeticError("disaggregating the same frame must yield nested bounds")
    if n + excluded_cast != known_cast:
        raise ArithmeticError("cast coverage partition failed")
    ranges = dict(pooled=list(pooled), state=list(state), local=list(local))
    return dict(reason_field=reason, outcome=outcome, requires_reported_partial=need_partial,
                row_partition=reasons, known_cast_including_excluded_rows=known_cast,
                known_positive_cast_excluded=excluded_cast, margins=[n, m, a],
                bounds=ranges, rate_bounds={k: [_fraction(x, m) for x in v] for k, v in ranges.items()},
                all_ballots_rate_in_same_frame=_fraction(a, n),
                pooled_common_rate_compatible_with_local_bounds=(
                    local[0]*n <= a*m <= local[1]*n if m else None), states=states)


def build(path_2022, path_2024):
    years = {}
    for year, path in ((2022, path_2022), (2024, path_2024)):
        rows, source = read_source(path, year)
        reasons = {"not_on_eligible_list": "E2a"}
        if year == 2024:
            reasons["same_day_registration"] = "E2i"
        panels = {}
        for name, code in reasons.items():
            panels[name] = {
                "full_available": summarize(rows, reason=code, outcome="full"),
                "full_on_matched_partial_frame": summarize(rows, reason=code, outcome="full",
                                                           require_partial=True),
                "full_or_partial_on_matched_frame": summarize(rows, reason=code,
                                                              outcome="full_or_partial"),
            }
        years[str(year)] = dict(source=source, panels=panels)
    return dict(schema="institutional-lab/eavs-provisional-margins/v1",
                geography="50 states and District of Columbia; excludes US territories",
                margin_order=["submitted", "submitted_under_reported_reason", "counted_for_outcome"],
                role="descriptive partial identification on co-reported margins, not a causal or simulator calibration",
                empirical_data_used=True, whole_society_validated=False, years=years)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-2022", required=True)
    parser.add_argument("--archive-2024", required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.archive_2022, args.archive_2024), indent=2, sort_keys=True))
