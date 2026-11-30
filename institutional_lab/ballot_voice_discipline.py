"""Exact synthetic recall and officeholder incentives with ballot adjudication."""
from fractions import Fraction
from math import comb
import re

from .bilateral_policy_competition import _exact

SCHEMA = "institutional-lab/ballot-voice-discipline/v1"
MAX_STRATA = 12
MAX_STRATUM_SUBMISSIONS = 64
MAX_ELECTORATE = 1000000


def _count(value, limit):
    if type(value) is not int or not 0 <= value <= limit:
        raise ValueError(f"ballot counts require integers in [0,{limit}]")
    return value


def _parse(arm):
    if type(arm) is not dict or set(arm) != {"ordinary_remove", "ordinary_retain", "provisional"}:
        raise ValueError("arm requires ordinary_remove, ordinary_retain, and provisional")
    ordinary = tuple(_count(arm[k], MAX_ELECTORATE) for k in ("ordinary_remove", "ordinary_retain"))
    raw = arm["provisional"]
    if type(raw) is not dict or not 1 <= len(raw) <= MAX_STRATA:
        raise ValueError("requires 1..12 disjoint provisional strata")
    groups = {}
    for key, vals in raw.items():
        if type(key) is not str or not re.fullmatch("[a-zA-Z0-9_-]{1,40}", key):
            raise ValueError("bounded ASCII stratum identifier required")
        if type(vals) not in (tuple, list) or len(vals) != 3:
            raise ValueError("each stratum needs submitted, remove-support, counted")
        n, s, c = (_count(v, MAX_STRATUM_SUBMISSIONS) for v in vals)
        if s > n or c > n:
            raise ValueError("stratum support and counted margins cannot exceed submissions")
        groups[key] = (n, s, c)
    return ordinary, dict(sorted(groups.items()))


def _ways(n, s, c):
    """Exact number of uniformly chosen counted subsets at each overlap."""
    lo, hi = max(0, s+c-n), min(s, c)
    return {k: comb(s, k)*comb(n-s, c-k) for k in range(lo, hi+1)}


def _independent(groups):
    weights = {0: 1}
    for n, s, c in groups:
        updated = {}
        choices = _ways(n, s, c)
        for i, a in weights.items():
            for j, b in choices.items():
                updated[i+j] = updated.get(i+j, 0) + a*b
        weights = updated
    return weights


def _evaluate(ordinary, groups, electorate, quorum):
    support, retain = ordinary
    groups = list(groups.values())
    n, s, c = (sum(col) for col in zip(*groups))
    if support+retain+n > electorate:
        raise ValueError("ordinary ballots plus provisional submissions exceed eligible electorate")
    counted = support+retain+c
    required = counted//2+1-support
    quorum_met = counted >= quorum

    def result(weights):
        lower, upper = min(weights), max(weights)
        majority = lambda k: quorum_met and k >= required
        return dict(provisional_remove_votes=[lower, upper],
                    counted_remove_margin=[2*(support+z)-counted for z in (lower, upper)],
                    removal_possible=majority(upper), removal_guaranteed=majority(lower),
                    uniform_counted_subset_removal_probability=Fraction(
                        sum(w for k, w in weights.items() if majority(k)), sum(weights.values())))
    return dict(counted_ballots=counted, quorum_met=quorum_met,
                minimum_provisional_remove_votes_required_before_quorum=max(0, required),
                provisional_margins=[n, s, c], ordinary_votes=[support, retain],
                stratified=result(_independent(groups)), pooled=result(_ways(n, s, c)))


def _encode(item):
    if type(item) is Fraction:
        return str(item)
    if type(item) is dict:
        return {k: _encode(v) for k, v in item.items()}
    if type(item) is list:
        return [_encode(v) for v in item]
    return item


def evaluate(compliance, diversion, *, eligible_electorate, counted_quorum,
             private_diversion_gain, office_value_lost_on_removal):
    """Compare actions under fixed ballot opportunities but different support.

    Each arm maps a stratum ID to (provisional ballots submitted, submitted
    votes favoring removal, provisional ballots counted in this contest).
    The arm can alter support but not counts submitted, counted, or ordinary
    turnout. No coupling of unobserved ballot selection across counterfactuals
    is assumed. The uniform-subset null is separate from unrestricted bounds.
    """
    electorate = _count(eligible_electorate, MAX_ELECTORATE)
    quorum = _count(counted_quorum, electorate)
    gain = _exact(private_diversion_gain, "private diversion gain")
    lost = _exact(office_value_lost_on_removal, "office value lost on removal")
    if min(gain, lost) < 0:
        raise ValueError("payoff magnitudes must be nonnegative")
    arms = {name: _parse(arm) for name, arm in (("compliance", compliance), ("diversion", diversion))}
    (r0, g0), (r1, g1) = arms.values()
    if sum(r0) != sum(r1) or {k: v[::2] for k, v in g0.items()} != {k: v[::2] for k, v in g1.items()}:
        raise ValueError("arms must match ordinary turnout and each stratum's submissions and counted slots")
    outputs = {name: _evaluate(v, g, electorate, quorum) for name, (v, g) in arms.items()}
    incentives = {}
    for scope in ("stratified", "pooled"):
        c, d = (outputs[name][scope] for name in ("compliance", "diversion"))
        # Favourable extreme for diversion has the lowest differential sanction.
        diff_lo = int(d["removal_guaranteed"]) - int(c["removal_possible"])
        diff_hi = int(d["removal_possible"]) - int(c["removal_guaranteed"])
        uniform_diff = (d["uniform_counted_subset_removal_probability"]
                        - c["uniform_counted_subset_removal_probability"])
        lo, hi = gain - lost*diff_hi, gain - lost*diff_lo
        incentives[scope] = dict(removal_probability_difference_bounds=[diff_lo, diff_hi],
                                 diversion_gain_bounds=[lo, hi],
                                 strict_deterrence_for_all_assignments=hi < 0,
                                 strict_diversion_incentive_for_all_assignments=lo > 0,
                                 uniform_subset_removal_probability_difference=uniform_diff,
                                 uniform_subset_diversion_gain=gain-lost*uniform_diff)
    return _encode(dict(schema=SCHEMA, eligible_electorate=electorate,
                        counted_quorum=quorum, private_diversion_gain=gain,
                        office_value_lost_on_removal=lost, arms=outputs, incentives=incentives,
                        inputs={k: dict(ordinary_remove=v[0], ordinary_retain=v[1],
                                        provisional={j: list(x) for j, x in g.items()})
                                for k, (v, g) in arms.items()},
                        empirical_data_used=False, whole_society_validated=False))
