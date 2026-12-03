"""Whole-roster CPS-FSS adult classification and conditional calendar identification."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

from empirical.cps_fss_adjacency.assay import (
    HASHES, INTERVIEWS, MISSING, ROOT, TENURE, YEARS, audit_rows, day_range,
)
from empirical.cps_fss_longest_run.assay import longest_bounds

ARCHIVE_BYTES = {2023: 12826844, 2024: 12939063}
MEMBER_BYTES = {2023: 161457136, 2024: 161343839}
DOCUMENT_PAGE = {2023: 287, 2024: 270}
PRIOR = Path(__file__).resolve().parents[1] / "cps_fss_adjacency" / "report.json"
PRIOR_RELPATH = "empirical/cps_fss_adjacency/report.json"
PRIOR_SHA256 = "bc559fb8cfeee6ba615a4d544a9eebe6557afed0a21414a754b960b38b1fe70b"
SINGLE = "civilian_one_person_control"
ONE_WITH_CHILDREN = "one_public_defined_adult_with_public_defined_children"
MULTI = "multiple_public_defined_adults"
EXCLUDED = "group_quarters"
SCOPES = (SINGLE, ONE_WITH_CHILDREN, MULTI)


class Person(NamedTuple):
    basic_interview: int
    members: int
    household_type: int
    relationship: int
    age: int
    line: int
    supplement_interview: int
    weight: int
    tenure: int
    annual: int
    month: int
    count: int


class Household(NamedTuple):
    reference: Person
    public_adults: int
    age_only_adults: int
    literal_public_le45_adults: int
    noncontiguous_lines: bool


def _parse_person(row):
    if len(row) != 1272:
        raise ValueError("unexpected CPS record size")

    def field(lo, hi):
        return int(row[lo-1:hi])

    return (row[:15], row[70:75]), Person(
        field(57, 58), field(59, 60), field(61, 62), field(118, 119), field(122, 123),
        field(147, 148), field(1215, 1216), field(1195, 1204), field(29, 30),
        field(1086, 1087), field(1090, 1091), field(1092, 1093),
    )


def _is_interview(person):
    return (person.basic_interview, person.supplement_interview) == (1, 1)


def adult_counts(people):
    """Operational public-use bridge, plus intentionally distinct comparison predicates."""
    if not people or any(not 0 <= p.age <= 85 or not 40 <= p.relationship <= 59 for p in people):
        raise ValueError("invalid public roster age or relationship")
    return (
        sum(p.age >= 18 or 40 <= p.relationship <= 47 for p in people),
        sum(p.age >= 18 for p in people),
        sum(p.age >= 18 or p.relationship <= 45 for p in people),
    )


def collapse(people):
    """Validate responding complete rosters, with one weight and response per household."""
    flags = [_is_interview(person) for person in people]
    if not any(flags):
        return None
    if not all(flags):
        raise ValueError("interview flags differ inside a responding household")
    refs = [p for p in people if p.relationship in (40, 41)]
    if len(refs) != 1:
        raise ValueError("responding roster does not have exactly one reference")
    ref = refs[0]
    if not 1 <= ref.members <= 16 or len(people) != ref.members or any(p.members != ref.members for p in people):
        raise ValueError("public roster count does not match HRNUMHOU")
    lines = {p.line for p in people}
    if len(lines) != ref.members or any(not 1 <= line <= 99 for line in lines):
        raise ValueError("duplicate or invalid person line number")
    if ref.weight <= 0 or any(p.weight != ref.weight for p in people):
        raise ValueError("nonpositive or inconsistent household supplement weight")
    if not 1 <= ref.household_type <= 10 or any(
            (p.household_type, p.tenure, p.annual, p.month, p.count) !=
            (ref.household_type, ref.tenure, ref.annual, ref.month, ref.count) for p in people):
        raise ValueError("invalid household type or inconsistent copied household fields")
    return Household(ref, *adult_counts(people), lines != set(range(1, ref.members+1)))


def read_households(path, year):
    raw = Path(path).read_bytes()
    if len(raw) != ARCHIVE_BYTES[year] or sha256(raw).hexdigest() != HASHES[year]:
        raise ValueError("CPS release archive does not match its pinned bytes")
    member = f"dec{year%100}pub.dat"
    with ZipFile(BytesIO(raw)) as z:
        if z.namelist() != [member] or z.getinfo(member).file_size != MEMBER_BYTES[year]:
            raise ValueError("unexpected CPS archive member or size")
        rosters = defaultdict(list)
        with z.open(member) as rows:
            for line in rows:
                key, record = _parse_person(line.rstrip(b"\r\n"))
                rosters[key].append(record)
    households = []
    for people in rosters.values():
        house = collapse(people)
        if house is not None:
            households.append(house)
    if len(households) != INTERVIEWS[year]:
        raise ValueError("supplement interview count differs from Census documentation")
    return households, {"archive_rows": sum(map(len, rosters.values())), "archive_grouping_keys": len(rosters),
                        "responding_households": len(households),
                        "responding_roster_rows": sum(h.reference.members for h in households)}


def _category(house, n):
    r = house.reference
    if r.household_type in (9, 10):
        return EXCLUDED
    if r.members == 1:
        if n == 1 and r.age >= 18 and r.household_type in (6, 7):
            return SINGLE
        return "other_outside_civilian_singleton_control"
    if n == 1:
        return ONE_WITH_CHILDREN
    if n >= 2:
        return MULTI
    return "other_no_defined_adult_under_comparison_rule"


def _route(person):
    a, b, c = person.annual, person.month, person.count
    if a not in ({-1, 1, 2} | MISSING) or b not in ({-1, 1, 2} | MISSING):
        raise ValueError("unexpected annual or 30-day code")
    if (a != 1) != (b == -1) or (b != 1 and c != -1):
        raise ValueError("edited whole-day survey routing does not reconcile")
    return f"{a},{b}"


def _ratio(n, d):
    return str(Fraction(n, d)) if d else None


def _bounds(pairs, event):
    """Endpoints by independent compatible conditional calendars, not sampling intervals."""
    lo_n, hi_n, lo_w, hi_w = 0, 0, 0, 0
    total = 0
    for days, runs, n, w in pairs:
        lo, hi = event(days, runs)
        lo_n += n*lo
        hi_n += n*hi
        lo_w += w*lo
        hi_w += w*hi
        total += w
    return {
        "unweighted_numerator_bounds": [lo_n, hi_n],
        "weighted_numerator_bounds_units": [lo_w, hi_w],
        "weighted_bounds": [_ratio(lo_w, total), _ratio(hi_w, total)] if total else None,
    }


def summarize(households, year, *, calendars):
    counts, weights, route_n, route_w = Counter(), Counter(), Counter(), Counter()
    for house in households:
        p = house.reference
        route = _route(p)
        route_n[route] += 1
        route_w[route] += p.weight
        if p.month == 1:
            day_range(year, p.count)  # Validate published bins without interpreting multi-adult answers.
            counts[p.count] += 1
            weights[p.count] += p.weight
    summary = {
        "eligible_interviewed_households": len(households),
        "eligible_household_weight_units": sum(route_w.values()),
        "routing_counts_annual_then_month": dict(route_n),
        "routing_weight_units_annual_then_month": dict(route_w),
        "affirmative_households": route_n["1,1"],
        "affirmative_weight_units": route_w["1,1"],
        "affirmative_count_code_households": dict(counts),
        "affirmative_count_code_weight_units": dict(weights),
        "unresolved_count_households": sum(counts[k] for k in MISSING),
        "unresolved_count_weight_units": sum(weights[k] for k in MISSING),
    }
    if not calendars:
        return summary

    intervals = [(day_range(year, code), longest_bounds(30, *day_range(year, code)), n, weights[code])
                 for code, n in counts.items()]
    summary["conditional_calendar_diagnostics"] = {
        "count_only_at_least_two_days": _bounds(intervals, lambda days, _: tuple(int(d >= 2) for d in days)),
        "at_least_two_consecutive_days": _bounds(intervals, lambda _, runs: tuple(int(d >= 2) for d in runs)),
        "at_least_five_consecutive_days": _bounds(intervals, lambda _, runs: tuple(int(d >= 5) for d in runs)),
        "weighted_mean_longest_run_days": _bounds(intervals, lambda _, runs: runs)["weighted_bounds"],
        "duration_intervals_by_observed_code": {code: day_range(year, code) for code in counts},
    }
    return summary


def _mismatch_summary(houses, other):
    result = {}
    for key, selected in (
        ("all_supplement_respondents", houses),
        ("nongroup_quarters_supplement_respondents",
         [h for h in houses if h.reference.household_type not in (9, 10)]),
    ):
        changes = [(h, _category(h, h.public_adults), _category(h, getattr(h, other))) for h in selected]
        result[key] = {
            "responding_rosters": len(changes),
            "adult_count_disagreement_households": sum(h.public_adults != getattr(h, other) for h, _, _ in changes),
            "one_adult_with_children_membership_disagreement_households": sum(
                (actual == ONE_WITH_CHILDREN) != (alt == ONE_WITH_CHILDREN) for _, actual, alt in changes),
            "category_disagreement_transitions": dict(Counter(
                f"{actual} -> {alt}" for _, actual, alt in changes if actual != alt
            )),
        }
    return result


def _check_singleton(year, households, summary, prior_release):
    h = [p.reference for p in households]
    actual = audit_rows(((p.tenure, p.weight, p.annual, p.month, p.count) for p in h), year)
    canonical = json.loads(json.dumps(actual, default=str))
    if canonical != prior_release["by_tenure"]:
        raise ValueError("civilian one-person group disagrees with frozen adjacency report")
    reference = prior_release["by_tenure"]["all"]
    adjacency = summary["conditional_calendar_diagnostics"]["at_least_two_consecutive_days"]
    if (
        adjacency["unweighted_numerator_bounds"] != reference["adjacent_count_bounds"]
        or adjacency["weighted_bounds"] != reference["adjacent_weighted_share_bounds"]
        or summary["eligible_interviewed_households"] != reference["eligible_households"]
        or summary["affirmative_households"] != reference["affirmative_households"]
        or {str(k): v for k, v in summary["affirmative_count_code_weight_units"].items()}
        != reference["count_code_weight_units"]
    ):
        raise ValueError("new civilian singleton diagnostics disagree with frozen adjacency")
    return {"frozen_all_and_three_tenure_scopes_byte_values_match": True, "tenure_levels": list(TENURE.values())}


def _read_prior():
    raw = PRIOR.read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA256:
        raise ValueError("frozen singleton adjacency report SHA256 mismatch")
    return json.loads(raw)["releases"], len(raw)


def _report_year(year, path, prior_release):
    households, roster = read_households(path, year)
    by_kind = defaultdict(list)
    for household in households:
        by_kind[_category(household, household.public_adults)].append(household)
    if set(by_kind) - {*SCOPES, EXCLUDED}:
        raise ValueError("responding rosters do not partition into the expected release scopes")
    scopes = {label: summarize(by_kind[label], year, calendars=label != MULTI) for label in SCOPES}
    singleton_parity = _check_singleton(year, by_kind[SINGLE], scopes[SINGLE], prior_release)
    docs = f"https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec{year%100}.pdf"
    return {
        "archive": {"url": f"{ROOT}/{year}/supp/dec{year%100}pub.zip", "sha256": HASHES[year],
                    "bytes": ARCHIVE_BYTES[year], "uncompressed_member_bytes": MEMBER_BYTES[year]},
        "documentation_public_adult_bridge": {"url": docs, "physical_pdf_page": DOCUMENT_PAGE[year]},
        "roster_audit": {**roster, "respondent_rosters_with_noncontiguous_person_line_numbers":
                         sum(h.noncontiguous_lines for h in households)},
        "excluded_group_quarters": {"responding_households": len(by_kind[EXCLUDED]),
                                    "whole_day_month_affirmative_households":
                                        sum(h.reference.month == 1 for h in by_kind[EXCLUDED])},
        "rule_sensitivity_not_alternative_official_coding": {
            "age_only": _mismatch_summary(households, "age_only_adults"),
            "age_or_literal_public_perrp_le45": _mismatch_summary(households, "literal_public_le45_adults"),
        },
        "civilian_singleton_control": singleton_parity,
        "scopes": scopes,
    }


def union_control():
    """Illustrate nonidentification even under an unverified distinct-day union reading."""
    cases = (
        {"person_a_days": [1, 2], "person_b_days": []},
        {"person_a_days": [1], "person_b_days": [2]},
        {"person_a_days": [1, 3], "person_b_days": []},
    )
    out = []
    for case in cases:
        a, b = set(case["person_a_days"]), set(case["person_b_days"])
        days = a | b
        out.append({**case, "number_of_distinct_household_days": len(days),
                    "some_adult_repeated": max(len(a), len(b)) >= 2,
                    "some_adult_had_consecutive_days": any(d+1 in s for s in (a, b) for d in s),
                    "household_union_had_consecutive_days": any(d+1 in days for d in days)})
    return out


def build(archives):
    prior, size = _read_prior()
    return {
        "schema": "institutional-lab/cps-fss-adult-roster/v1",
        "prior_singleton_report": {"path": PRIOR_RELPATH, "sha256": PRIOR_SHA256, "bytes": size},
        "public_classification": {
            "adult": "PRTAGE >= 18 or PERRP in 40..47",
            "child": "all other valid sampled household members",
            "group_key": ["HRHHID", "HRHHID2"],
            "interview_filter": "HRINTSTA=1 and HRSUPINT=1 on responding rosters",
            "excluded_from_analytic_scopes": "group quarters (HRHTYPE 9 or 10)",
            "household_weight": "HHSUPWGT once per responding roster; integers have four implied decimals",
            "qa_alternative": "Age >=18 alone, or age >=18 OR literal public PERRP<=45, "
                              "not the raw questionnaire PURRP flag or reconstructed interview wording.",
        },
        "releases": {year: _report_year(year, archives[year], prior[str(year)]) for year in YEARS},
        "illustrative_distinct_day_union_assumption_only": union_control(),
        "scope": [
            "Household-level published edited responses; no roster identifiers or individual answers retained. "
            "An affirmative HESSHM1 follows affirmative HESSH1, and HETSSHMF1 is a count or public interval, not calendar dates.",
            "For one public-defined adult only, condition the calendar calculation on the count being distinct days "
            "of that adult's reported whole-day item; even here household roster classification is not a direct "
            "observation of the original interview wording or respondent identity.",
            "Unresolved affirmative follow-up values -9, -3, -2 allow 1 through 30 days because the parent item is affirmative. "
            "Bounds are identification intervals conditional on the recorded item, not confidence intervals or estimates of timing.",
            "Multi-adult analyses report routing and count-code frequencies only. The separate hypothetical examples assume "
            "a household-day union, which the public releases do not establish. They do not recover actual distinct days, "
            "individual recurrence, or temporal adjacency.",
            "No comparison of prevalence changes across years, causal inference, or generalisation to all households "
            "from the affirmative duration subset.",
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for year in YEARS:
        p.add_argument(f"--release-{year}", required=True, type=Path)
    p.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = p.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        p.error("refusing to overwrite an existing file")
    payload = json.dumps(build({y: getattr(args, f"release_{y}") for y in YEARS}),
                         indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(payload, end="")
    else:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(payload)


if __name__ == "__main__":
    main()
