"""Construct size-and-price edge graphs and test signed owner-loss thresholds."""
from dataclasses import dataclass
import json

from institutional_lab.joint_exit_allocation import analyze, verify


@dataclass(frozen=True)
class Household:
    name: str
    minimum_size: int
    rent_limit: int
    owner_loss: int


@dataclass(frozen=True)
class Vacancy:
    name: str
    size: int
    rent: int


def _inputs(households, vacancies, gain):
    households, vacancies = tuple(households), tuple(vacancies)
    if type(gain) is not int or gain < 0:
        raise ValueError("gain must be a nonnegative integer")
    if len(households) > 64 or not 1 <= len(vacancies) <= 8:
        raise ValueError("expected at most 64 households and 1..8 distinct vacant units")
    for rows, cls, quantities in (
        (households, Household, ("minimum_size", "rent_limit")),
        (vacancies, Vacancy, ("size", "rent")),
    ):
        if any(
            not isinstance(r, cls)
            or type(r.name) is not str
            or not 1 <= len(r.name) <= 64
            or any(type(getattr(r, q)) is not int or getattr(r, q) < 0 for q in quantities)
            for r in rows
        ) or len({r.name for r in rows}) != len(rows):
            raise ValueError("invalid identifiers or nonnegative integer quantities")
    if any(type(h.owner_loss) is not int or abs(h.owner_loss) > 10**9 for h in households):
        raise ValueError("expected bounded signed integer owner losses")
    return tuple(sorted(households, key=lambda r: r.name)), tuple(sorted(vacancies, key=lambda r: r.name))


def fit_audit(households, vacancies, *, gain: int) -> dict:
    """Certify each projection and the intersection on the *same* frozen rosters."""
    households, vacancies = _inputs(households, vacancies, gain)
    cap = {u.name: 1 for u in vacancies}
    results = {}
    for mode in ("size_only", "price_only", "joint"):
        rows = [
            {"id": h.name, "loss": h.owner_loss, "destinations": [
                u.name for u in vacancies
                if (mode == "price_only" or u.size >= h.minimum_size)
                and (mode == "size_only" or u.rent <= h.rent_limit)
            ]}
            for h in households
        ]
        cert = analyze(rows, cap)
        if not verify(rows, cap, cert):
            raise ArithmeticError(f"invalid flow certificate in {mode}")
        results[mode] = cert

    # Signed margins are gain minus each feasible owner-loss aggregate, at
    # every attainable exit count. Maximum-cardinality behavior is not assumed.
    frontier = [{
        "household_exits": row["count"],
        "min_extraction_margin": gain - row["maximum"]["loss"],
        "max_extraction_margin": gain - row["minimum"]["loss"],
    } for row in results["joint"]["frontier"]]
    projection_ceiling = min(results[m]["maximum_exit_count"] for m in ("size_only", "price_only"))
    return {
        "households": [vars(h).copy() for h in households],
        "vacancies": [vars(u).copy() for u in vacancies],
        "gain": gain,
        "projection_ceiling": projection_ceiling,
        "projection_overstatement": projection_ceiling - results["joint"]["maximum_exit_count"],
        "flows": results,
        "extraction_margin_at_each_attainable_count": frontier,
    }


def assay() -> dict:
    households = (
        Household("flexible", 0, 10, 2),
        Household("large_a", 1, 5, 4),
        Household("large_b", 1, 5, 4),
    )
    # Keep total vacancies, both size/rent marginals, households and losses fixed.
    # Only which price attaches to which unit changes.
    crossed = (Vacancy("small", 0, 4), Vacancy("large_1", 1, 5), Vacancy("large_2", 1, 9))
    uncrossed = (Vacancy("small", 0, 9), Vacancy("large_1", 1, 5), Vacancy("large_2", 1, 4))
    return {
        "schema": "institutional-lab/joint-rental-fit/v1",
        "scope": "Synthetic frozen stock and demand; one dwelling per household; no real-market estimates.",
        "rent_crossed_against_size": fit_audit(households, crossed, gain=7),
        "rent_aligned_with_need": fit_audit(households, uncrossed, gain=7),
    }


if __name__ == "__main__":
    print(json.dumps(assay(), indent=2, sort_keys=True))
