"""Exact shared-stock accountability fixture; no agent-based world is run."""

from fractions import Fraction
import json

GAIN = 2
CLAIM = (6, 6)
STOCKS = (4, 6, 8, 10, 11, 12)
COMPLY = (Fraction(1, 4),) * 2
DIVERT = (Fraction(1, 2),) * 2


def joint_law(a, b, overlap):
    """Probability table in order neither, A only, B only, both."""
    if any(type(p) is not Fraction for p in (a, b, overlap)):
        raise ValueError("Use exact rational probabilities")
    law = (1 - a - b + overlap, a - overlap, b - overlap, overlap)
    if any(p < 0 for p in law):
        raise ValueError("Impossible overlap or margins")
    return law


def overlap_limits(a, b):
    if any(type(p) is not Fraction or not 0 <= p <= 1 for p in (a, b)):
        raise ValueError("Use exact probabilities in [0, 1]")
    return max(Fraction(0), a + b - 1), min(a, b)


def collections(stock, claims):
    a, b = claims
    if any(type(v) is not int or v < 0 for v in (a, b, stock)):
        raise ValueError("Use nonnegative integer stocks and claims")
    return 0, min(stock, a), min(stock, b), min(stock, a + b)


def calculate(stock, claims, gain, comply, divert):
    if type(gain) is not int or gain < 0:
        raise ValueError("Use nonnegative integer private gain")
    payments = collections(stock, claims)
    c_lo, c_hi = overlap_limits(*comply)
    d_lo, d_hi = overlap_limits(*divert)

    def case(c, d):
        laws = (joint_law(*comply, c), joint_law(*divert, d))
        paid = tuple(sum(p * amount for p, amount in zip(law, payments)) for law in laws)
        return {
            "outcome_probabilities": [list(map(str, law)) for law in laws],
            "expected_collection": list(map(str, paid)),
            "advantage_from_diversion": str(gain - (paid[1] - paid[0])),
        }

    # Co-occurrence reduces expected collection when two notices hit the same stock.
    # Thus the maximum advantage uses high diversion overlap and low compliance overlap.
    weakest = case(c_lo, d_hi)
    strongest = case(c_hi, d_lo)
    return {
        "collections_by_outcome": list(payments),
        "double_count_correction": payments[1] + payments[2] - payments[3],
        "most_deterrence": strongest,
        "least_deterrence": weakest,
        "independence_diagnostic": case(comply[0] * comply[1], divert[0] * divert[1]),
        "ignoring_joint_shortfall_advantage": str(
            gain - sum(amount * (d - c) for amount, d, c in zip(payments[1:3], divert, comply))
        ),
    }


# Each row is one equally likely latent world, not a time period.
# A tuple gives the joint indicators for notices A and B in that action.
MONOTONE_COUPLINGS = {
    "minimum_advantage": (((1, 0), (1, 0)), ((0, 0), (1, 0)),
                          ((0, 1), (0, 1)), ((0, 0), (0, 1))),
    "maximum_advantage": (((1, 0), (1, 1)), ((0, 1), (1, 1)),
                          ((0, 0), (0, 0)), ((0, 0), (0, 0))),
}


def paired_diagnostic(stock):
    payments = collections(stock, CLAIM)
    out = {}
    for label, coupling in MONOTONE_COUPLINGS.items():
        for row in coupling:
            if any(c > d for c, d in zip(*row)):
                raise ArithmeticError("Notice is not monotone across paired actions")
        marginals = tuple(tuple(Fraction(sum(row[a][s] for row in coupling), 4)
                                for s in (0, 1)) for a in (0, 1))
        if marginals != (COMPLY, DIVERT):
            raise ArithmeticError("Paired fixture does not reproduce margins")

        def owed(row):
            a, b = row
            return payments[a + 2 * b]

        paid = [Fraction(sum(owed(row[a]) for row in coupling), 4) for a in (0, 1)]
        out[label] = {
            "equally_likely_compliance_diversion_pairs": coupling,
            "expected_collection": list(map(str, paid)),
            "advantage_from_diversion": str(GAIN - (paid[1] - paid[0])),
        }
    return out


def report():
    return {
        "schema": "institutional-lab/shared-collection-stock/v1",
        "evidence": "exact stipulated fixture, not a regime or empirical estimate",
        "claim_demands": list(CLAIM),
        "compliance_marginals": list(map(str, COMPLY)),
        "diversion_marginals": list(map(str, DIVERT)),
        "private_gain_before_collections": GAIN,
        "outcome_order": ["neither", "A_only", "B_only", "both"],
        "action_order": ["comply", "divert"],
        "stocks": {k: {**calculate(k, CLAIM, GAIN, COMPLY, DIVERT),
                       "notice_monotone_paired": paired_diagnostic(k)} for k in STOCKS},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
