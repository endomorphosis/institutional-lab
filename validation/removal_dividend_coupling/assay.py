"""Sharp exact payoff sensitivity to removal–successor-dividend coupling."""

import argparse
from fractions import Fraction
import json
from pathlib import Path


def _exact(value, name):
    if type(value) not in (int, str, Fraction):
        raise ValueError(f"{name} must be an integer, rational string, or Fraction")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be an exact rational") from exc


def _probability(value, name):
    value = _exact(value, name)
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be in [0, 1]")
    return value


def overlap_bounds(p_high, q_removed):
    """Return the attainable P(high and removed) interval given the marginals."""
    p = _probability(p_high, "p_high")
    q = _probability(q_removed, "q_removed")
    return max(Fraction(), p + q - 1), min(p, q)


def joint_law(p_high, q_removed, x):
    """Return four exact conditional-on-diversion cell masses."""
    p = _probability(p_high, "p_high")
    q = _probability(q_removed, "q_removed")
    x = _probability(x, "overlap")
    lower, upper = overlap_bounds(p, q)
    if not lower <= x <= upper:
        raise ValueError("overlap is incompatible with the marginals")
    return {
        "high_removed": x,
        "low_removed": q - x,
        "high_stays": p - x,
        "low_stays": 1 - p - q + x,
    }


def sensitivity(p_high, q_removed, retained_share, *,
                gain=3, restraint_continuation=12, diversion_stay_continuation=10,
                successor_low=4, successor_high=16):
    """Analyze one-shot D-minus-C gap when restraint never triggers replacement."""
    p = _probability(p_high, "p_high")
    q = _probability(q_removed, "q_removed")
    r = _probability(retained_share, "retained_share")
    gain, restraint, stay, lo, hi = (
        _exact(value, name) for value, name in (
            (gain, "gain"), (restraint_continuation, "restraint_continuation"),
            (diversion_stay_continuation, "diversion_stay_continuation"),
            (successor_low, "successor_low"), (successor_high, "successor_high"),
        )
    )
    if gain < 0 or hi < lo:
        raise ValueError("gain must be nonnegative and successor dividends ordered")
    lower, upper = overlap_bounds(p, q)
    intercept = gain + (1 - q) * stay - restraint + r * q * lo
    slope = r * (hi - lo)
    root = -intercept / slope if slope else None

    def witness(x):
        law = joint_law(p, q, x)
        removal_dividend_mass = lo * law["low_removed"] + hi * law["high_removed"]
        retained_continuation = r * removal_dividend_mass
        diversion = gain + (1 - q) * stay + retained_continuation
        gap = diversion - restraint
        if gap != intercept + slope * x:
            raise ArithmeticError("affine gap and branch-by-branch expectation disagree")
        return {
            "overlap": str(x),
            "joint_masses": {name: str(value) for name, value in law.items()},
            "realized_successor_dividend_given_removal": str(removal_dividend_mass / q) if q else None,
            "expected_retained_successor_receipt_given_diversion": str(retained_continuation),
            "expected_diversion_net_of_restraint": str(gap),
        }

    minimum, maximum = intercept + slope * lower, intercept + slope * upper
    return {
        "inputs": {
            "p_high_given_diversion": str(p),
            "q_actually_removed_given_diversion": str(q),
            "retained_share_only_after_removal": str(r),
            "immediate_diversion_gain": str(gain),
            "restraint_continuation": str(restraint),
            "diversion_stay_continuation": str(stay),
            "successor_dividend_low": str(lo),
            "successor_dividend_high": str(hi),
        },
        "potential_successor_dividend_mean_given_diversion": str((1 - p) * lo + p * hi),
        "affine_gap": {"intercept": str(intercept), "overlap_slope": str(slope)},
        "sharp_overlap_interval": [str(lower), str(upper)],
        "sharp_gap_interval": [str(minimum), str(maximum)],
        "reachable_choices": [name for name, reachable in (
            ("strict_restraint", minimum < 0), ("tie", minimum <= 0 <= maximum),
            ("strict_diversion", maximum > 0),
        ) if reachable],
        "all_feasible_laws_tie": minimum == maximum == 0,
        "tie_witness": witness(root) if root is not None and lower <= root <= upper else None,
        "witnesses": {
            "lower_overlap": witness(lower),
            "independent": witness(p * q),
            "upper_overlap": witness(upper),
        },
    }


def report():
    return {
        "schema": "institutional-lab/removal-dividend-coupling/v1",
        "classification": "synthetic one-shot expected-private-payoff comparison",
        "scope": [
            "All probabilities refer to the diversion branch. The low/high successor dividend is a latent "
            "potential value even in the cells where removal does not occur; such rows do not pay a successor "
            "dividend to the former executive. No restraint removal by construction.",
            "The upfront diversion gain is kept in both diversion outcomes. Diversion-stay and restraint "
            "continuations are unchanged across retained-share cases; only the former executive's share "
            "after removal varies. Zero retention does not forfeit the upfront gain.",
            "The dividend and removal marginals do not identify their co-occurrence. Lawful removal is an "
            "actual status in the toy joint law, not a recorded attempt, eligibility, or authority. "
            "The mean among removed rows is distinct from the potential-value mean and is undefined at q=0.",
            "The four cells give feasible witnesses for both overlap endpoints and every interior overlap. "
            "Independence is one feasible completion, not implied by equal marginals. No real observations, "
            "estimated behavioral probabilities, institutional ranking, welfare claim, or new worlds.",
        ],
        "cases": {
            label: sensitivity("1/2", "1/2", share)
            for label, share in (
                ("retain_all_after_removal", 1), ("retain_half_after_removal", "1/2"),
                ("retain_none_after_removal", 0),
            )
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    output = json.dumps(report(), sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(output)


if __name__ == "__main__":
    main()
