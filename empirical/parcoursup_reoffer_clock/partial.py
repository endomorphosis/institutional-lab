"""Exact partial linkage bounds with a verified release denominator and window."""

from fractions import Fraction
from functools import lru_cache
import json

from .benchmark import MAX_BATCH


def partial_bounds(releases, offers, limit, *, observed_through, verified_census,
                   link_count=None, pinned=(), outside_offers=()):
    """Bound the share of all releases with a timely first linked offer.

    The caller certifies all releases in the cohort and all candidate offer
    dispatches in the queue through observed_through. Labeled events with
    identical timestamps are distinct. A None witness entry is unlinked
    through the cutoff, not known to be unreoffered forever. link_count,
    if supplied, is an independently verified (min, max) through the cutoff,
    not a bound just on timely links or one inferred from the two margins.
    """
    if type(verified_census) is not bool:
        raise ValueError("verified_census must be Boolean")
    a, b = tuple(releases), tuple(offers)
    if any(type(x) is not int or x < 0 for x in (*a, *b, limit, observed_through)):
        raise ValueError("times and window must be nonnegative integer ticks")
    if max(len(a), len(b)) > MAX_BATCH:
        raise ValueError("batch exceeds exact matching limit")
    if any(t > observed_through for t in (*a, *b)):
        raise ValueError("record exceeds the observation cutoff")
    outside = tuple(outside_offers)
    if any(type(j) is not int or not 0 <= j < len(b) for j in outside):
        raise ValueError("invalid outside offer index")
    blocked = set(outside)
    if len(blocked) != len(outside):
        raise ValueError("outside offer indices must be unique")
    fixed, reserved = {}, set()
    for i, j in pinned:
        if type(i) is not int or type(j) is not int or not (0 <= i < len(a) and 0 <= j < len(b)):
            raise ValueError("invalid pinned index")
        if i in fixed or j in reserved or j in blocked:
            raise ValueError("pinned links must be unique, one-to-one and not outside")
        fixed[i] = j
        reserved.add(j)
    capacity = min(len(a), len(b))
    lo, hi = (0, capacity) if link_count is None else link_count
    if type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi <= capacity:
        raise ValueError("invalid linked-count interval")
    if not verified_census:
        return {"status": "unverified_census"}
    if not a:
        return {"status": "empty_release_cohort"}
    if any(t + limit > observed_through for t in a):
        return {"status": "incomplete_deadline_followup"}

    @lru_cache(maxsize=None)
    def suffix(i, used):
        if i == len(a):
            return {(0, 0): (1, ())}
        options = (fixed[i],) if i in fixed else (
            None, *(j for j in range(len(b)) if j not in reserved and j not in blocked)
        )
        result = {}
        for j in options:
            if j is not None and (used & (1 << j) or b[j] < a[i]):
                continue
            mask = used if j is None else used | (1 << j)
            add = int(j is not None)
            timely = int(j is not None and b[j] <= a[i] + limit)
            for (linked, early), (ways, witness) in suffix(i + 1, mask).items():
                key = (linked + add, early + timely)
                old_ways, old_witness = result.get(key, (0, (j, *witness)))
                result[key] = (old_ways + ways, old_witness)
        return result

    admissible = [(k, t, ways, witness) for (k, t), (ways, witness) in suffix(0, 0).items()
                  if lo <= k <= hi]
    if not admissible:
        return {"status": "inconsistent_link_evidence"}
    support = sorted({t for _, t, _, _ in admissible})
    low, high = support[0], support[-1]
    return {
        "status": "conditional_bounds",
        "releases": len(a),
        "admissible_matchings": sum(ways for _, _, ways, _ in admissible),
        "joint_count_support": [{"linked": k, "timely": t, "matchings": ways}
                                for k, t, ways, _ in sorted(admissible)],
        "timely_count_bounds": [low, high],
        "timely_share_bounds": [str(Fraction(t, len(a))) for t in (low, high)],
        "endpoint_assignments": {name: list(next(w for _, t, _, w in admissible if t == end))
                                 for name, end in (("lower", low), ("upper", high))},
    }


def independent_cohort_contrast(earlier, later):
    """Sharp fraction range for independent feasible histories, not paired data."""
    if any(row["status"] != "conditional_bounds" for row in (earlier, later)):
        return {"status": "unavailable"}
    a, b = map(Fraction, earlier["timely_share_bounds"])
    c, d = map(Fraction, later["timely_share_bounds"])
    return {"status": "conditional_independent_cohort_bounds",
            "earlier_minus_later": [str(a - d), str(b - c)]}


def synthetic_witness():
    def case(offers=(2, 3), cutoff=3, **kwargs):
        return partial_bounds((0, 1), offers, 2, observed_through=cutoff,
                              verified_census=True, **kwargs)

    later, earlier = case(), case((1, 2))
    later_closed = case(link_count=(2, 2))
    earlier_closed = case((1, 2), link_count=(2, 2))
    return {
        "scope": "synthetic_verified_coverage_only_not_parcoursup_data",
        "release_ticks": [0, 1], "later_offer_ticks": [2, 3], "earlier_offer_ticks": [1, 2],
        "inclusive_limit": 2, "observed_through": 3,
        "later_open": later, "earlier_open": earlier,
        "later_closed": later_closed, "earlier_closed": earlier_closed,
        "one_link_minimum": case(link_count=(1, 2)),
        "pinned_early": case(pinned=((0, 0),)),
        "pinned_early_and_other_outside": case(pinned=((0, 0),), outside_offers=(1,)),
        "incomplete_followup": case((2,), cutoff=2),
        "open_contrast": independent_cohort_contrast(earlier, later),
        "closed_contrast": independent_cohort_contrast(earlier_closed, later_closed),
    }


if __name__ == "__main__":
    print(json.dumps(synthetic_witness(), indent=2, sort_keys=True))
