"""Opt-in attendance entitlement clock and matched exit fixture, not a fit."""
from fractions import Fraction
from itertools import product
import argparse
import json
from pathlib import Path

from institutional_lab.expiring_exit_offer import compare_offer


def _rational(value):
    if type(value) not in (int, Fraction):
        raise TypeError("expected an exact rational")
    return Fraction(value)


def entitlements(prior, actual, *, rule):
    """Project funded units (not dollars); prior is exactly three years, oldest first."""
    if len(prior) != 3 or not 1 <= len(actual) <= 4:
        raise ValueError("need three prior years and one to four actual years")
    if rule not in ("current", "rolling"):
        raise ValueError("unknown entitlement rule")
    history = [_rational(x) for x in (*prior, *actual)]
    if min(history) < 0:
        raise ValueError("negative attendance")
    result = []
    for i in range(3, len(history)):
        now = history[i]
        result.append(now if rule == "current" else
                      max(now, history[i-1], sum(history[i-3:i])/3))
    return tuple(result)


def compare_clock(*, rule, deadline, path, horizon, discount, exposure, gain):
    """Compare two owner actions with the same stipulated attendance loss on B and C."""
    if type(horizon) is not int or not 1 <= horizon <= 4:
        raise ValueError("horizon must be one to four years")
    discount, exposure, gain = map(_rational, (discount, exposure, gain))
    if not (0 <= discount <= 1 and 0 <= exposure <= 1 and gain >= 0):
        raise ValueError("invalid discount, exposure or gain")
    counts = {"permanent": (1, 1, 1, 1), "pulse": (1, 0, 0, 0)}
    if path not in counts:
        raise ValueError("unknown attendance path")
    pre = (100,)*3
    reference = (100,)*horizon
    depart = tuple(x-d for x, d in zip(reference, counts[path][:horizon]))
    funded_stay = entitlements(pre, reference, rule=rule)
    funded_depart = entitlements(pre, depart, rule=rule)
    public = tuple(x-y for x, y in zip(funded_stay, funded_depart))
    per_exit = sum(loss*discount**t for t, loss in enumerate(public))
    # Owner arithmetic is computed below; only the resident-side result is reused.
    menu = compare_offer(p=Fraction(1, 2), b=4, c=10, deadline=deadline,
                         early_tie="accept", loss_b=0, loss_c=0, gain=0)
    exit_p = Fraction(menu["exit_probability"])
    expected = exit_p*per_exit*exposure
    margin = gain-expected
    return dict(rule=rule, deadline=deadline, path=path, horizon=horizon,
                discount=str(discount), exposure=str(exposure), gain=str(gain),
                attendance_if_depart=list(depart), funded_stay=list(map(str, funded_stay)),
                funded_depart=list(map(str, funded_depart)),
                public_loss_per_year=list(map(str, public)),
                discounted_public_loss_if_depart=str(per_exit),
                resident=menu["resident"], wait_value=menu["wait_value"],
                accept_value=menu["accept_value"], branches=menu["branches"],
                exit_if_extract=str(exit_p), exit_if_restrain="0",
                private_expected_loss=str(expected), owner_margin=str(margin),
                owner="extract" if margin > 0 else "restrain" if margin < 0 else "tie")


def build_report():
    axes = dict(rule=("current", "rolling"), deadline=(0, 1),
                path=("permanent", "pulse"), horizon=(1, 4),
                discount=(Fraction(1, 2), 1), exposure=(0, 1),
                gain=(Fraction(3, 2), 2))
    return {"scope": "synthetic attendance units and stipulated payoff exposure, not payment data",
            "rows": [compare_clock(**dict(zip(axes, values)))
                     for values in product(*axes.values())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(build_report(), indent=2) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
