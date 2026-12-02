"""Exact three-destination payoff envelope under incomplete ownership linkage."""
from fractions import Fraction
from itertools import permutations
import json


def _fraction(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("use an int, fraction string, or Fraction")
    return Fraction(value)


def envelope(receipts, stakes, base, fixed=None):
    """Return feasible margins; fixed maps destination indices to known stakes.

    The feasible allocations are mutually exclusive hypotheses about the same
    underlying portfolio, not choices the incumbent can make after extraction.
    """
    receipts = tuple(map(_fraction, receipts))
    stakes = tuple(map(_fraction, stakes))
    base = _fraction(base)
    fixed = {} if fixed is None else {k: _fraction(v) for k, v in fixed.items()}
    if len(receipts) != 3 or len(stakes) != 3:
        raise ValueError("exactly three destinations required")
    if any(not 0 <= s <= 1 for s in stakes):
        raise ValueError("each stake must be in [0, 1]")
    if any(type(k) is not int or not 0 <= k < 3 for k in fixed):
        raise ValueError("unknown destination")
    outcomes = []
    for assignment in sorted(set(permutations(stakes))):
        if any(assignment[k] != s for k, s in fixed.items()):
            continue
        margin = base + sum(s * r for s, r in zip(assignment, receipts))
        outcomes.append((assignment, margin))
    if not outcomes:
        raise ValueError("disclosures inconsistent with stake multiset")
    return outcomes


def _summarize(outcomes):
    margins = [margin for _, margin in outcomes]
    return {
        "min": str(min(margins)),
        "max": str(max(margins)),
        "attained_margins": [str(x) for x in sorted(set(margins))],
        "alignments_by_sign": {
            "restraint": sum(x < 0 for x in margins),
            "tie": sum(x == 0 for x in margins),
            "extraction": sum(x > 0 for x in margins),
        },
        "alignments": [
            {"stakes_by_destination": list(map(str, assignment)), "margin": str(margin)}
            for assignment, margin in outcomes
        ],
    }


def report():
    ids = ("A", "B", "C")
    r = (-6, 2, 10)
    shares = (0, Fraction(1, 4), Fraction(1, 2))
    base = -1
    o = envelope(r, shares, base)
    return {
        "classification": "synthetic static payoff replay",
        "destination_order": ids,
        "signed_receipt_deltas": r,
        "disclosed_stake_multiset": list(map(str, shares)),
        "local_extraction_advantage": base,
        "unlinked": _summarize(o),
        "known_half_stake_at": {k: _summarize(envelope(r, shares, base, {i: shares[2]}))
                                for i, k in enumerate(ids)},
        "mean_if_alignments_equiprobable": str(sum(x for _, x in o) / len(o)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
