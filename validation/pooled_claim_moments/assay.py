"""Compare split and pooled cash caps under identical pairwise shock laws."""
from fractions import Fraction
from itertools import combinations, product
import json


STATES = tuple(product((0, 1), repeat=4))
SITE_CLAIMANTS = ((0, 2), (1, 3))  # The site pairs need not be consecutive.
PAIRS = tuple(combinations(range(4), 2))


def unpaid(claims):
    """Two site caps of one, or a shared cap of two; one-unit binary claims."""
    a, b = (sum(claims[i] for i in site) for site in SITE_CLAIMANTS)
    return max(0, a - 1) + max(0, b - 1), max(0, a + b - 2)


def laws():
    return {
        "independent": {s: Fraction(1, 16) for s in STATES},
        "even_parity": {s: Fraction(sum(s) % 2 == 0, 8) for s in STATES},
        "odd_parity": {s: Fraction(sum(s) % 2 == 1, 8) for s in STATES},
    }


def summarize(law):
    if set(law) != set(STATES) or any(p < 0 for p in law.values()) or sum(law.values()) != 1:
        raise ValueError("invalid four-claim probability table")

    def expectation(metric):
        return sum((p * metric(s) for s, p in law.items()), Fraction(0))

    count_law = [expectation(lambda s: sum(s) == k) for k in range(5)]
    first = [expectation(lambda s: s[i]) for i in range(4)]
    joint = [expectation(lambda s: s[i] * s[j]) for i, j in PAIRS]
    local = expectation(lambda s: unpaid(s)[0])
    pooled = expectation(lambda s: unpaid(s)[1])
    return {
        "each_claim_probability": list(map(str, first)),
        "pair_joint_probability": {f"{i},{j}": str(p) for (i, j), p in zip(PAIRS, joint, strict=True)},
        "aggregate_claim_count_probability_0_to_4": list(map(str, count_law)),
        "expected_claims": str(expectation(sum)),
        "variance_of_claim_count": str(expectation(lambda s: sum(s)**2) - expectation(sum)**2),
        "expected_unpaid_separate": str(local),
        "expected_unpaid_pooled": str(pooled),
        "expected_unpaid_avoided_by_pooling": str(local - pooled),
        "probability_pooled_has_unpaid": str(expectation(lambda s: unpaid(s)[1] > 0)),
    }


def build():
    scored = {name: summarize(law) for name, law in laws().items()}
    if not all(r["each_claim_probability"] == ["1/2"] * 4
               and set(r["pair_joint_probability"].values()) == {"1/4"}
               and r["expected_claims"] == "2" and r["variance_of_claim_count"] == "1"
               for r in scored.values()):
        raise ArithmeticError("fixture laws do not share the required moments")
    return {
        "schema": "institutional-lab/pooled-claim-moments/v1",
        "scope": "synthetic one-period claim settlement; no regime calibration",
        "site_claimant_indices": SITE_CLAIMANTS,
        "per_site_balance": 1,
        "pooled_balance": 2,
        "laws": scored,
        "sharp_expected_pooled_unpaid_bounds_given_moments": ["1/4", "1/2"],
        "sharp_expected_pooling_gain_bounds_given_pair_laws": ["0", "1/4"],
    }


def render():
    return json.dumps(build(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(render(), end="")
