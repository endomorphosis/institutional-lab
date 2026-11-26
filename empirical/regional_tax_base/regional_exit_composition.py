"""Attainable exit-exposure ranges at a fixed outside headcount."""

import json
from dataclasses import dataclass
from fractions import Fraction

from empirical.regional_tax_base.regional_exit_routing import _classify
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


@dataclass(frozen=True)
class ExposureClass:
    """Counts of completed movers, grouped by same exposure and eligibility."""

    exposure: Fraction | int | str
    inside_only: int
    outside_only: int
    flexible: int


def _book(rows, remainder, *, heavy_first):
    outside_counts = [r.outside_only for r in rows]
    order = sorted(range(len(rows)), key=lambda i: rows[i].exposure, reverse=heavy_first)
    for i in order:
        take = min(remainder, rows[i].flexible)
        outside_counts[i] += take
        remainder -= take
    return tuple(outside_counts)


def assay(classes, inside_slots, outside_slots, y, *, pool_share, origin_weight,
          owner_value_per_capacity, nonfiscal_loss_per_move, gain):
    """Sharp bounds for the common pooled-capacity model with typed movers.

    Every included mover completes exactly one departure under the deviation
    and none under restraint. Outside counts in endpoint books follow the
    input class order. No route probabilities or matching priority are assumed.
    """
    if any(type(x) is not int or x < 0 for x in (inside_slots, outside_slots, y)):
        raise ValueError("slot and route counts must be nonnegative integers")
    rows = []
    for row in classes:
        counts = row.inside_only, row.outside_only, row.flexible
        if any(type(x) is not int or x < 0 for x in counts):
            raise ValueError("class counts must be nonnegative integers")
        e = _exact(row.exposure)
        if e < 0:
            raise ValueError("class exposure must be nonnegative")
        rows.append(ExposureClass(e, *counts))

    p, w, k, other, g = map(_exact, (pool_share, origin_weight,
                                    owner_value_per_capacity, nonfiscal_loss_per_move, gain))
    if not (0 <= p <= 1 and 0 <= w <= 1 and min(k, other, g) >= 0):
        raise ValueError("invalid pool parameters or owner-value assumptions")

    mass = sum(r.inside_only + r.outside_only + r.flexible for r in rows)
    forced = sum(r.outside_only for r in rows)
    may_go_outside = forced + sum(r.flexible for r in rows)
    ylo, yhi = max(0, mass - inside_slots, forced), min(mass, outside_slots, may_go_outside)
    if not ylo <= y <= yhi:
        raise ValueError("outside count infeasible given class eligibility and joint slots")

    exposure = sum(r.exposure * (r.inside_only + r.outside_only + r.flexible) for r in rows)
    books = tuple(_book(rows, y - forced, heavy_first=heavy) for heavy in (False, True))
    outside = tuple(sum(r.exposure * n for r, n in zip(rows, book)) for book in books)
    public = tuple((1-p) * exposure + p*w*e for e in outside)
    owner = tuple(k * loss + other * mass for loss in public)
    score_lo, score_hi = g - owner[1], g - owner[0]
    return {
        "completed_incremental_moves": mass,
        "observed_outside_moves": y,
        "whole_cohort_exposure": exposure,
        "feasible_outside_count_bounds": (ylo, yhi),
        "outside_allocation_lowest_then_highest_exposure": books,
        "outside_exposure_bounds": outside,
        "origin_public_capacity_loss_bounds": public,
        "owner_continuation_loss_bounds": owner,
        "owner_deviation_advantage_bounds": (score_lo, score_hi),
        "classification": _classify(score_lo, score_hi),
    }


def report():
    settings = dict(pool_share="2/5", origin_weight="3/8", owner_value_per_capacity=1,
                    nonfiscal_loss_per_move=0, gain=70)
    low = ExposureClass(Fraction(1, 2), 0, 0, 50)
    high = ExposureClass(Fraction(3, 2), 0, 0, 50)

    def evaluate(y, a=low, b=high):
        return assay((a, b), 50, 80, y, **settings)

    range_rows = {y: evaluate(y) for y in range(50, 81)}
    return {
        "scope": "Synthetic typed mover exposure and private continuation values; no estimated migration or tax-base weights.",
        "slots_inside_outside": (50, 80),
        "settings": settings,
        "mover_class_counts_and_exposure": ((50, "1/2"), (50, "3/2")),
        "all_feasible_counts": {
            y: r["owner_continuation_loss_bounds"] for y, r in range_rows.items()
        },
        "minimum_feasible_count_where_strict_restraint_possible": min(
            y for y, r in range_rows.items() if r["owner_deviation_advantage_bounds"][0] < 0
        ),
        "minimum_feasible_count_guaranteeing_strict_restraint": min(
            y for y, r in range_rows.items() if r["classification"] == "strict_restraint"
        ),
        "fixed_67_outside": {
            "heterogeneous_all_flexible": range_rows[67],
            "high_exposure_30_inside_only": evaluate(67, low, ExposureClass(high.exposure, 30, 0, 20)),
            "high_exposure_34_outside_only": evaluate(67, low, ExposureClass(high.exposure, 0, 34, 16)),
            "equal_weight_control": evaluate(67, ExposureClass(1, 0, 0, 50), ExposureClass(1, 0, 0, 50)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
