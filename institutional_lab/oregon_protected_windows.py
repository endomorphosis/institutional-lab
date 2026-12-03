"""Source-version counterexamples for an assumed ordinary one-account garnishment fixture."""

import argparse
from calendar import monthrange
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path

from .protected_balance import lookback as federal_lookback


FIXTURES = Path(__file__).resolve().parents[1] / "validation/oregon_protected_windows/fixtures.json"
SOURCES = {
    "or18.html": {
        "url": "https://www.oregonlegislature.gov/bills_laws/ors/ors018.html",
        "sha256": "2ee60d26f4827abdba597b9cd72262b37b4db767fc6cd6b3da8a0745dfa69c0f",
        "bytes": 1173035, "version": "2025 Oregon Revised Statutes, Chapter 18",
        "pin_covers": ["ORS 18.785(2)(d)", "ORS 18.838 instruction (4)"],
    },
    "or-table.pdf": {
        "url": ("https://www.courts.oregon.gov/Documents/"
                "Base-Protected-Account-Balance-Exemption-Adjustments-Table.pdf"),
        "sha256": "22bfe598341d0a61fe271c9611ec510a3b6bdaabafe3db679ee1ec9e46a50fc0",
        "bytes": 86671, "version": "OJD schedule with known amounts through June 2027",
    },
    "federal.xhtml": {
        "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title31-vol2/xhtml/CFR-2025-title31-vol2-part212.html",
        "sha256": "795aa4d07b8e4d5c7c7424479bb14d9783386de8cd289add44d6398eaae87e93",
        "bytes": 89331, "version": "2025 annual edition as of 2025-07-01",
        "pin_covers": ["31 CFR 212.3", "31 CFR 212.9"],
    },
}
SCHEDULE = (
    (date(2025, 1, 1), date(2025, 7, 1), 250000),
    (date(2025, 7, 1), date(2026, 7, 1), 260000),
    (date(2026, 7, 1), date(2027, 7, 1), 260000),
)
CATEGORIES = {"federal_benefit_both", "oregon_only_workers_compensation", "nonqualifying"}
READINGS = ("oregon_statute_literal", "oregon_prescribed_form_wording", "federal_part_212")


def _check(condition, error):
    if not condition:
        raise ValueError(error)


def _date(value):
    _check(type(value) is str, "expected canonical ISO calendar date")
    parsed = date.fromisoformat(value)
    _check(parsed.isoformat() == value, "expected canonical ISO calendar date")
    return parsed


def _money(value, *, positive=False):
    _check(type(value) is int and value >= int(positive), "invalid integer cents")
    return value


def _literal_oregon_window(review):
    latest = review - timedelta(days=1)
    ordinal_month = review.year*12 + review.month-1-2
    year, m0 = divmod(ordinal_month, 12)
    month = m0+1
    return date(year, month, min(latest.day, monthrange(year, month)[1])), latest


def windows(review):
    """Three separate source references; identical endpoints do not merge provenance."""
    _check(type(review) is date, "review must be a calendar date")
    # The bounded fixture reads the form's parenthetical as back two months
    # from the preceding date; it does not adjudicate the form's statutory cross-reference.
    return {
        "oregon_statute_literal": _literal_oregon_window(review),
        "oregon_prescribed_form_wording": federal_lookback(review),
        "federal_part_212": federal_lookback(review),
    }


def oregon_base(applicability_date):
    _check(type(applicability_date) is date, "applicability must be a supplied calendar date")
    match = next((base for start, stop, base in SCHEDULE if start <= applicability_date < stop), None)
    if match is not None:
        return "published_amount", match
    if applicability_date < SCHEDULE[0][0]:
        return "not_applicable_in_pinned_table", None
    return "not_yet_determined_in_pinned_table", None


def _oregon_floor(balance, base, benefit_sum):
    if base is None:
        return None
    # For this hypothetical ordinary path, truncate the illustrative floor to
    # the dollars actually in the one assumed account snapshot.
    return min(balance, max(base, benefit_sum))


def evaluate_case(fixture):
    _check(type(fixture) is dict and set(fixture) == {
        "case", "review_date", "garnishment_applicability_date",
        "same_effective_and_review_balance_cents", "deposits",
    }, "unexpected case shape or unsupported path")
    _check(type(fixture["case"]) is str and bool(fixture["case"]), "invalid case name")
    review = _date(fixture["review_date"])
    applicable = _date(fixture["garnishment_applicability_date"])
    _check(applicable <= review, "garnishment applicability date after modeled review")
    base_status, base = oregon_base(applicable)
    balance = _money(fixture["same_effective_and_review_balance_cents"])
    _check(type(fixture["deposits"]) is list, "deposits must be a list")
    deposits = []
    for row in fixture["deposits"]:
        _check(type(row) is dict and set(row) == {"book_date", "amount_cents", "category"}
               and type(row["category"]) is str and row["category"] in CATEGORIES,
               "invalid preclassified deposit")
        deposits.append((_date(row["book_date"]), _money(row["amount_cents"], positive=True), row["category"]))

    estimates = {}
    for key, (early, late) in windows(review).items():
        masks = [
            n for n, (book, _, classification) in enumerate(deposits)
            if early <= book <= late and classification != "nonqualifying"
            and (key != "federal_part_212" or classification == "federal_benefit_both")
        ]
        eligible = sum(deposits[n][1] for n in masks)
        if key == "federal_part_212":
            floor = min(balance, eligible) if eligible else None
            status = "computed_qualifying_deposit_path" if eligible else "no_qualifying_deposit_customary_path"
        else:
            floor = _oregon_floor(balance, base, eligible)
            status = "computed_assumed_ordinary_path" if base is not None else base_status
        estimates[key] = {
            "first_book_date_inclusive": early.isoformat(),
            "last_book_date_inclusive": late.isoformat(),
            "included_deposit_zero_based_indices": masks,
            "qualifying_window_sum_cents": eligible,
            "modeled_protected_snapshot_portion_cents": floor,
            "status": status,
        }
    literal, form, fed = [estimates[x] for x in READINGS]
    literal_amount, form_amount, federal_amount = (
        row["modeled_protected_snapshot_portion_cents"] for row in (literal, form, fed)
    )
    window_differs = literal["first_book_date_inclusive"] != form["first_book_date_inclusive"]
    amount_differs = None if base is None else literal_amount != form_amount
    common_floors = {
        name: max(value, federal_amount) if value is not None and federal_amount is not None else None
        for name, value in (("with_oregon_statute_literal", literal_amount), ("with_oregon_prescribed_form_wording", form_amount))
    }
    return {
        **fixture,
        "oregon_base_schedule_status": base_status,
        "oregon_base_cents": base,
        "source_readings": estimates,
        "oregon_window_disagreement": window_differs,
        "oregon_modeled_amount_disagreement": amount_differs,
        "source_comparison_review_flag": window_differs or base is None,
        "conditional_same_snapshot_nested_floor_not_disposition_cents": common_floors,
    }


def verify_sources(source_dir):
    for name, source in SOURCES.items():
        raw = (Path(source_dir) / name).read_bytes()
        if len(raw) != source["bytes"] or sha256(raw).hexdigest() != source["sha256"]:
            raise ValueError(f"{name}: pinned source bytes mismatch")


def report(fixtures):
    _check(type(fixtures) is dict and set(fixtures) == {"schema", "cases"}
           and fixtures["schema"] == "oregon-protected-window-fixtures/v1"
           and type(fixtures["cases"]) is list and bool(fixtures["cases"]), "invalid fixture batch")
    cases = [evaluate_case(case) for case in fixtures["cases"]]
    _check(len({case["case"] for case in cases}) == len(cases), "duplicated case name")
    return {
        "schema": "oregon-protected-window-source-version-replay/v1",
        "pinned_sources": SOURCES,
        "source_rules": {
            "oregon_statute_literal": "Ends the previous day; takes its day number in the second month "
                                      "preceding the review month, clamped to month end.",
            "oregon_prescribed_form_wording": "Reads the form parenthetical as counting two months back "
                                              "from the preceding date itself, clamped to month end. "
                                              "The form also cross-references ORS 18.785(2)(d).",
            "federal_part_212": "Counts two months back from the preceding date as in the federal lookback "
                                "definition. No qualifying payment routes to customary handling, not a zero floor.",
        },
        "pinned_oregon_base_schedule": [
            {"start_inclusive": start.isoformat(), "end_exclusive": stop.isoformat(), "base_cents": base}
            for start, stop, base in SCHEDULE
        ],
        "scope": [
            "Hypothetical date-only accounting fixtures, not a choice of legally controlling source and not "
            "authorization to freeze, release, or transfer funds. The review flag identifies a source-window "
            "difference or an unavailable scheduled amount, not a comprehensive compliance decision.",
            "All dates are preclassified book dates; both endpoints included, review day excluded. No "
            "bank calendar, intraday ordering, qualification authentication, or exemption determination.",
            "Assume an ordinary covered single account with no special notice or attestation; the statutory "
            "internal cross-reference and any alternative routing, other state-law rights and action rules "
            "are outside scope. Both state readings keep the source's modeled ordinary base plus above-base "
            "in-window amounts, limited to the dollars in this fixture's common snapshot.",
            "Oregon base uses the supplied garnishment applicability date, not the review date. The "
            "table marks before January 2025 N/A and does not provide amounts from July 2027 onward.",
            "Federal calculations use the review balance, while the modeled Oregon ordinary calculation has "
            "an effective-garnishment balance basis. The fixture makes them equal, not generally equivalent.",
            "Under the stipulated same-account, same-snapshot, nested-dollar floors, and only when both "
            "branches calculate an amount, the illustrative overlap-safe combined minimum floor is their "
            "maximum, not a sum. This is not a conclusion about conflict, preemption, legal entitlement "
            "or disposition under 31 CFR 212.9.",
            "Pinned source digests are optionally verified against supplied files; the fixture uses a manual "
            "source-rule transcription and does not refresh the law or schedule.",
        ],
        "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=FIXTURES)
    parser.add_argument("--verify-source-dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    protected_inputs = [args.fixtures]
    if args.verify_source_dir is not None:
        verify_sources(args.verify_source_dir)
        protected_inputs.extend(args.verify_source_dir / name for name in SOURCES)
    if args.output is not None:
        for source in protected_inputs:
            aliases = (args.output.resolve() == source.resolve()
                       or (args.output.exists() and args.output.samefile(source)))
            _check(not aliases, "output must not overwrite source or fixture input")
    payload = report(json.loads(args.fixtures.read_text(encoding="utf-8")))
    rendered = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
