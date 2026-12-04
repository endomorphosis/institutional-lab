"""Exact owner-payoff contrasts under common versus arm-specific exit matching."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json
import os
from pathlib import Path

from .stable_exit_portfolio import evaluate as value_stable_panel


def _matching_signature(panel):
    """Policy/receipts, shares, and signed origin losses are valuation inputs."""
    orders = tuple(sorted((r["id"], tuple(r["destinations"])) for r in panel["residents"]))
    capacities = tuple(sorted(panel["capacities"].items()))
    priorities = tuple(sorted((d, tuple(ranking)) for d, ranking in panel["priorities"].items()))
    if (len({r for r, _ in orders}) != len(orders) or
            any(type(n) is not int or n < 0 for _, n in capacities)):
        raise ValueError("invalid declared matching inputs")
    return orders, capacities, priorities


def _index(panel, signature):
    order_rows, capacity_rows, _ = signature
    orders, capacity = dict(order_rows), dict(capacity_rows)
    indexed = {}
    for r in panel["stable_routings"]:
        assignment = r["assignment"]
        if type(assignment) is not dict or any(
            i not in orders or d not in orders[i] for i, d in assignment.items()
        ):
            raise ValueError("invalid assignment in stable routing panel")
        if any(n > capacity[d] for d, n in Counter(assignment.values()).items()):
            raise ValueError("assignment exceeds declared destination capacity")
        key = tuple(sorted(assignment.items()))
        value = r["portfolio_extraction_advantage"]
        if type(value) not in (int, Q):
            raise ValueError("owner values must be exact rationals")
        if key in indexed:
            raise ValueError("duplicate stable route key")
        indexed[key] = Q(value)
    if not indexed:
        raise ValueError("each arm must supply a nonempty stable route set")
    return indexed


def _value_support(rows):
    margins = sorted({row["extract_minus_restrain"] for row in rows})
    lo, hi = margins[0], margins[-1]
    opposite = lo < 0 < hi
    return {
        "distinct_margins": margins,
        "extrema": [lo, hi],
        "has_opposite_strict_signs": opposite,
        "opposite_strict_sign_witnesses": {
            "negative": next(row for row in rows if row["extract_minus_restrain"] == lo),
            "positive": next(row for row in rows if row["extract_minus_restrain"] == hi),
        } if opposite else None,
        "admissible_pairs": rows,
    }


def compare_panels(restraint, extraction):
    """Contrast two outputs of the existing stable-exit portfolio valuation.

    These are comparisons of conditional routing sets, not inferred selectors.
    Values are taken from the supplied valuation; use `evaluate` to enumerate and
    value the validated stable routes instead of supplying a panel by hand.
    """
    signature = _matching_signature(restraint)
    if signature != _matching_signature(extraction):
        raise ValueError("shared interpretation requires identical declared matching inputs")
    r, e = _index(restraint, signature), _index(extraction, signature)
    if r.keys() != e.keys():
        raise ValueError("stable route keys differ across arms")
    keys = sorted(r)

    def comparison(ri, ei):
        a, b = keys[ri], keys[ei]
        return {"restraint_route": ri, "extraction_route": ei,
                "extract_minus_restrain": e[b]-r[a]}

    return {
        "routes": [
            {"route": i, "assignment": dict(k),
             "restraint_owner_value": r[k], "extraction_owner_value": e[k]}
            for i, k in enumerate(keys)
        ],
        "shared_deterministic_matching_input_only_selector": _value_support([
            comparison(i, i) for i in range(len(keys))
        ]),
        "unrestricted_arm_specific_stable_choices": _value_support([
            comparison(i, j) for i, j in product(range(len(keys)), repeat=2)
        ]),
    }


def evaluate(residents, capacities, priorities, shares, restraint_gain, restraint_receipts,
             extraction_gain, extraction_receipts):
    """Keep declared matching inputs fixed and value the two exact arms separately."""
    restraint = value_stable_panel(residents, capacities, priorities, restraint_gain, shares, restraint_receipts)
    extraction = value_stable_panel(residents, capacities, priorities, extraction_gain, shares, extraction_receipts)
    return {"restraint": restraint, "extraction": extraction,
            "comparison": compare_panels(restraint, extraction)}


def fixtures():
    residents = [
        {"id": "flexible", "loss": 4, "destinations": ["A", "B"]},
        {"id": "restricted", "loss": 7, "destinations": ["B", "A"]},
    ]
    capacities = {"A": 1, "B": 1}
    priorities = {"A": ["restricted", "flexible"], "B": ["flexible", "restricted"]}
    shares = {"A": Q(1, 2), "B": Q(0)}

    def receipts(f, r):
        return {"flexible": {"A": f, "B": 0}, "restricted": {"A": r, "B": 0}}

    return {
        "parallel_receipt_reduction": evaluate(residents, capacities, priorities, shares, 0,
                                               receipts(0, 8), 1, receipts(-4, 4)),
        "equal_receipts_across_arms_control": evaluate(residents, capacities, priorities, shares, 0,
                                                       receipts(0, 8), 1, receipts(0, 8)),
        "route_specific_receipt_response_control": evaluate(residents, capacities, priorities, shares, 0,
                                                            receipts(0, 8), 1, receipts(-4, 8)),
    }


def report():
    return {
        "schema": "institutional-lab/stable-exit-policy-coupling/v1",
        "cases": fixtures(),
        "design": [
            "For each arm, owner value equals pre-exit gain minus signed origin losses plus the owner's "
            "shares of destination receipts. Owner receipt values do not enter stated preferences or priorities.",
            "Each arm has the same declared eligibility, strict resident preferences, capacities, and "
            "strict destination priorities, as well as the same signed origin losses and owner shares in these fixtures.",
            "A single deterministic rule using only these matching inputs must make the same selection in both arms. "
            "We allow every diagonal pair without assuming which stable rule is used.",
            "Unrestricted arm-specific stable choices allow every ordered pair, including different routings. "
            "Policy-visible choice can produce such pairs if unconstrained, but need not do so. "
            "This is not an assumption of independent random draws, and no probabilities are assigned.",
            "Margins subtract restraint owner value from extraction owner value. Distinct lists are finite "
            "sets; the extrema do not imply every intermediate value is feasible.",
            "The receipt-response control is constructed, not discovered by fitting. These are static synthetic "
            "conditions, not observed owner incentives, causal effects, welfare, or a claim of actual matching selection.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    text = json.dumps(report(), indent=2, sort_keys=True, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
