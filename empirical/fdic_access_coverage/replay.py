"""Separate FDIC performance reporting from a synthetic coverage bound."""

from dataclasses import asdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path

from institutional_lab.fdic_access_coverage import CoveredBalance, Mass, bound_at, complete_at

HERE = Path(__file__).resolve().parent
DAY = 1
UNKNOWN = (
    CoveredBalance("smaller-a", 200_000, None),
    CoveredBalance("smaller-b", 300_000, None),
    CoveredBalance("smaller-c", 500_000, None),
    CoveredBalance("larger", 2_000_000, None),
)
POPULATION = tuple(CoveredBalance(f"verified-{i}", 10_000, 1) for i in range(100)) + (
    CoveredBalance("verified-late", 1_000_000, 2),
) + UNKNOWN


def _rates(mass: Mass, total: Mass) -> dict:
    return {"by_people": str(Fraction(mass.people, total.people)),
            "by_associated_balance": str(Fraction(mass.cents, total.cents))}


def report() -> dict:
    raw = (HERE / "observed.json").read_bytes()
    pins = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(raw).hexdigest()
    if digest != pins["observed_projection"]["sha256"] or len(raw) != pins["observed_projection"]["bytes"]:
        raise ValueError("documentary projection byte seal changed")
    bounds = bound_at(DAY, POPULATION)
    ids = tuple(row.subject for row in UNKNOWN)
    outcomes = {
        complete_at(DAY, POPULATION, chosen)
        for size in range(len(ids) + 1)
        for chosen in combinations(ids, size)
    }
    small = complete_at(DAY, POPULATION, ids[:-1])
    large = complete_at(DAY, POPULATION, ids[-1:])
    return {
        "schema": "institutional-lab/fdic-access-coverage/v1",
        "documentary_projection_sha256": digest,
        "documentary_observations": json.loads(raw),
        "hypothetical_only": {
            "cutoff_inclusive": DAY,
            "known_and_unknown_masses": asdict(bounds),
            "denominator": asdict(bounds.total),
            "lower": {**asdict(bounds.lower), **_rates(bounds.lower, bounds.total)},
            "upper": {**asdict(bounds.upper), **_rates(bounds.upper, bounds.total)},
            "joint_support": [asdict(m) for m in sorted(outcomes, key=lambda x: (x.people, x.cents))],
            "ranking_reversal": {
                "three_smaller_unknowns_timely": asdict(small),
                "only_largest_unknown_timely": asdict(large),
            },
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
