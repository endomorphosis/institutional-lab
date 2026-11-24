"""Exact count-law assay for noisy information and capacity-limited exit."""

from fractions import Fraction as F
from itertools import combinations
from math import comb
from typing import Sequence

from validation.score_exit_capacity.assay import ALWAYS, CONTESTABLE, EXIT_LOSS_X8, settle

DESTINATION_SLOTS = (2, 2)
SERVICE_BASE = settle("service", 0, DESTINATION_SLOTS, True)
DISPLAY_BASE = settle("display", 0, DESTINATION_SLOTS, True)
DISPLAY_PREMIUM = DISPLAY_BASE.private_payoff_x8 - SERVICE_BASE.private_payoff_x8


def independent(n: int, p: F) -> tuple[F, ...]:
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def common(n: int, p: F) -> tuple[F, ...]:
    return (1 - p, *((F(0),) * (n - 1)), p)


def concentrated(n: int, p: F) -> tuple[F, ...]:
    """Concentrate the count on the two integers bracketing its mean."""
    mean = n * p
    k = mean.numerator // mean.denominator
    mass = [F(0)] * (n + 1)
    mass[k] = k + 1 - mean
    if mean != k:
        mass[k + 1] = mean - k
    return tuple(mass)


def moments(law: Sequence[F], spare: int) -> tuple[F, F, F]:
    """Per-resident flag rate, per-pair joint flag rate, settled extra exits."""
    n = len(law) - 1
    if n < 2 or not (0 <= spare <= n) or sum(law) != 1 or any(w < 0 for w in law):
        raise ValueError("invalid count law or capacity")
    return (
        sum(k * w for k, w in enumerate(law)) / n,
        sum(k * (k - 1) * w for k, w in enumerate(law)) / (n * (n - 1)),
        sum(min(k, spare) * w for k, w in enumerate(law)),
    )


def bounds(n: int, spare: int, p_display: F, p_service: F) -> tuple[F, F]:
    """Sharp settlement-gap interval when the two count laws are free."""
    if n < 2 or not (0 <= spare <= n) or not (
        0 <= p_service <= 1 and 0 <= p_display <= 1
    ):
        raise ValueError("invalid probabilities or capacity")
    return (
        spare * p_display - min(n * p_service, spare),
        min(n * p_display, spare) - spare * p_service,
    )


def scenario(display: Sequence[F], service: Sequence[F], spare: int) -> dict:
    pd, jd, ed = moments(display, spare)
    ps, js, es = moments(service, spare)
    margin = EXIT_LOSS_X8 * (ed - es) - DISPLAY_PREMIUM
    return {
        "display_count_mass": [str(w) for w in display],
        "service_count_mass": [str(w) for w in service],
        "display_flag_rate": str(pd),
        "service_false_alarm_rate": str(ps),
        "display_joint_flag_rate": str(jd),
        "service_joint_flag_rate": str(js),
        "display_extra_settled": str(ed),
        "service_extra_settled": str(es),
        "settled_gap": str(ed - es),
        "service_advantage": str(margin),
        "best_response": "service" if margin > 0 else "display" if margin < 0 else "tie",
    }


def report() -> dict:
    n, spare = CONTESTABLE, sum(DESTINATION_SLOTS) - sum(SERVICE_BASE.arrivals)
    pd, ps = F(3, 5), F(1, 5)
    # Conditional on a count, select a subset uniformly within that action world.
    return {
        "kind": "synthetic_exact_assay",
        "baseline_exits": ALWAYS,
        "baseline_arrivals_b_c": list(SERVICE_BASE.arrivals),
        "destination_slots_b_c": list(DESTINATION_SLOTS),
        "reachable_spare": spare,
        "conditional_flag_recipients": n,
        "display_premium": DISPLAY_PREMIUM,
        "incumbent_loss_per_exit": EXIT_LOSS_X8,
        "sharp_gap_bounds": [str(v) for v in bounds(n, spare, pd, ps)],
        "cases": {
            "independent": scenario(independent(n, pd), independent(n, ps), spare),
            "common_shocks": scenario(common(n, pd), common(n, ps), spare),
            "lower_bound": scenario(common(n, pd), concentrated(n, ps), spare),
            "upper_bound": scenario(concentrated(n, pd), common(n, ps), spare),
            "matched_pairwise_leave_display": scenario(
                tuple(F(v, 10) for v in (0, 4, 0, 4, 2)), common(n, ps), spare
            ),
            "matched_pairwise_deter_display": scenario(
                tuple(F(v, 10) for v in (1, 0, 6, 0, 3)), common(n, ps), spare
            ),
        },
    }


def subset_settlements(law: Sequence[F], spare: int) -> F:
    """Independent review oracle: enumerate exchangeable masks and assign slots."""
    n = len(law) - 1
    total = F(0)
    for count, mass in enumerate(law):
        for claimants in combinations(range(n), count):
            slots = list(range(spare))
            settled = 0
            for _ in claimants:
                if slots:
                    slots.pop(0)
                    settled += 1
            total += settled * (mass / comb(n, count))
    return total


if __name__ == "__main__":
    import json

    print(json.dumps(report(), indent=2, sort_keys=True))
