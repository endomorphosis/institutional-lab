"""Contrast for-rent vacancies with the prior-year renter cohort still housed."""
import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import file_digest
import json
from pathlib import Path

from .estimate import SOURCES, WEIGHTS, count, estimate, index_rows, join, read_source, total_weights


OCCUPIED_SHA256 = "a3ea29294d9198f3a267b5e7e9db5106290d0a0687fdb8c1fd1bd1f65dd90776"


@dataclass(frozen=True)
class Renter:
    bedrooms: int
    contract_rent: int
    earliest_move_year: int
    weights: tuple[D, ...]


def read_occupied(path):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != OCCUPIED_SHA256:
            raise ValueError(f"source digest does not match pinned occupied 2023 PUF: {path}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def join_renters(all_rows, occupied_rows):
    a, o = index_rows(all_rows), index_rows(occupied_rows)
    if set(o) != {k for k, row in a.items() if row["OCC"] == "1"}:
        raise ValueError("occupied roster does not match all-unit roster")
    if any(row["TENURE"] not in ("1", "2") for row in o.values()):
        raise ValueError("unexpected tenure code")
    out = []
    for k, row in o.items():
        if row["TENURE"] != "1":
            continue
        all_unit = a[k]
        bedrooms, rent, year = int(all_unit["BEDROOMS"]), int(row["RENT_AMOUNT"]), int(row["HHFIRSTMOVEIN"])
        if not 0 <= bedrooms <= 6 or rent < 0 or not 0 < year <= 2023:
            raise ValueError("invalid renter field in pinned release")
        weights = tuple(D(row[w]) for w in WEIGHTS)
        if weights != tuple(D(all_unit[w]) for w in WEIGHTS):
            raise ValueError("occupied roster weights do not agree")
        if any(not w.is_finite() or w < 0 for w in weights) or weights[0] <= 0:
            raise ValueError("invalid renter weight")
        out.append(Renter(bedrooms, rent, year, weights))
    return out


def _shares(group, universe):
    num, den = total_weights(group), total_weights(universe)
    if any(w <= 0 for w in den):
        raise ValueError("positive domain weight required for every replicate")
    return tuple(100 * n / d for n, d in zip(num, den, strict=True))


def analyze(renters, vacancies):
    recent = [r for r in renters if r.earliest_move_year == 2022]
    out = {}
    for floor in (1, 2, 3):
        occupied_low = [r for r in renters if r.bedrooms >= floor and 0 < r.contract_rent < 2400]
        recent_low = [r for r in occupied_low if r.earliest_move_year == 2022]
        vacant_low = [v for v in vacancies if v.bedrooms >= floor and v.rent_band == 1]
        cohort_shares = _shares(recent_low, recent)
        vacancy_shares = _shares(vacant_low, vacancies)
        out[str(floor)] = {
            "renter_occupied_positive_contract_rent_below_2400": count(occupied_low),
            "retained_2022_cohort_positive_contract_rent_below_2400": count(recent_low),
            "vacant_lower_asking_rent_band": count(vacant_low),
            "share_of_prior_year_renter_cohort_pct": estimate(cohort_shares),
            "share_of_for_rent_vacancies_pct": estimate(vacancy_shares),
            "cohort_minus_vacancy_share_pp": estimate(tuple(
                x - y for x, y in zip(cohort_shares, vacancy_shares, strict=True)
            )),
        }
    return {
        "schema": "institutional-lab/nychvs-2023-recent-renters/v1",
        "scope": "2023 cross-section, asking-stock vs current contract-rent profile of surviving 2022 renter cohort",
        "source_sha256": {**{key: digest for key, (_, digest) in SOURCES.items()},
                          "occupied": OCCUPIED_SHA256},
        "renter_occupied_universe": count(renters),
        "retained_2022_renter_cohort": count(recent),
        "vacant_available_for_rent": count(vacancies),
        "minimum_bedrooms": out,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("all_units", "occupied", "vacant"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    all_rows = read_source(args.all_units, "all_units")
    report = analyze(
        join_renters(all_rows, read_occupied(args.occupied)),
        join(all_rows, read_source(args.vacant, "vacant")),
    )
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
