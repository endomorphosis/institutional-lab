"""Separate uncertain private exposure duration from pure time discount."""

import json
from fractions import Fraction as F

from empirical.regional_tax_base.levy_discipline_horizon import (
    report as fiscal_discipline, tail_weight,
)
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


def _inputs(first, tail, discount, exposure):
    b, g, q, k = map(_exact, (first, tail, discount, exposure))
    if min(b, g, k) < 0 or not 0 <= q <= 1:
        raise ValueError("loss and exposure must be nonnegative; discount must be in [0, 1]")
    return b, g, q, k


def _horizon(h):
    if type(h) is not int or h < 1:
        raise ValueError("exposure horizon must be a positive integer")
    return h


def evaluate(first, tail, discount, exposure, distribution):
    """Risk-neutral expected loss for a positive-integer horizon PMF.

    The first period is certain; each draw ends private exposure permanently
    after that many periods. It does not stop the public fiscal loss.
    """
    b, g, q, k = _inputs(first, tail, discount, exposure)
    mean = weight = loss = F(0)
    for h, raw_mass in distribution:
        _horizon(h)
        mass = _exact(raw_mass)
        if mass < 0:
            raise ValueError("probability masses must be nonnegative")
        mean += h*mass
        loss += mass*k*(b+g*tail_weight(q, h))
        weight += mass
    if weight != 1:
        raise ValueError("probability masses must sum to one")
    return {"mean_horizon": mean, "expected_private_loss": loss}


def sharp_bounds(first, tail, discount, exposure, low, mean, high):
    """Extrema over all distributions on [low, high] with exact mean.

    The lower extremizer uses interval endpoints. The upper extremizer
    uses the one or two nearest integers bracketing the mean.
    """
    _horizon(low)
    _horizon(high)
    m = _exact(mean)
    if not low <= m <= high:
        raise ValueError("mean must be inside the support bounds")
    floor = m.numerator//m.denominator
    ceil = floor+(m != floor)

    def mix(l, u):
        if l == u:
            return [(l, F(1))]
        return [(l, (u-m)/(u-l)), (u, (m-l)/(u-l))]

    lower, upper = mix(low, high), mix(floor, ceil)
    values = [evaluate(first, tail, discount, exposure, pmf)["expected_private_loss"]
              for pmf in (lower, upper)]
    return {"loss_bounds": values, "lower_attained_at": lower, "upper_attained_at": upper}


def _choice(gain, expected_loss):
    if gain < expected_loss:
        return "strict_restraint"
    if gain > expected_loss:
        return "strict_deviation"
    return "tie"


def report():
    prior = fiscal_discipline()
    b, g = prior["durable_first_gap"], prior["durable_stationary_tail_gap"]
    q, k, gain = F(99, 100), 1, prior["private_gain"]
    bounds = sharp_bounds(b, g, q, k, 1, 45, 89)
    cases = {}
    for name, key in (("guaranteed", "upper_attained_at"), ("endpoint_lottery", "lower_attained_at")):
        pmf = bounds[key]
        discounted = evaluate(b, g, q, k, pmf)
        loss = discounted["expected_private_loss"]
        cases[name] = {
            "distribution": pmf,
            **discounted,
            "undiscounted_expected_private_loss": evaluate(b, g, 1, k, pmf)["expected_private_loss"],
            "deviation_advantage": gain-loss,
            "outcome": _choice(gain, loss),
        }
    return {
        "scope": "Conditional simulation, not measured tenure, private exposure or payoffs.",
        "first_public_gap": b,
        "stationary_public_tail": g,
        "pure_time_discount": q,
        "private_exposure_while_in_office": k,
        "private_exposure_after_departure": 0,
        "immediate_private_gain": gain,
        "horizon_support": [1, 89],
        "expected_periods": 45,
        "sharp_private_loss_bounds": bounds["loss_bounds"],
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
