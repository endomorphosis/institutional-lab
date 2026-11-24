"""Exact two-channel enforcement comparison with action-dependent overlap."""

from fractions import Fraction as F
from itertools import product
from typing import Iterable

PATTERNS = ("00", "01", "10", "11")
OR = (False, True, True, True)
AND = (False, False, False, True)
FIRST = (False, False, True, True)
SECOND = (False, True, False, True)
RULES = tuple(product((False, True), repeat=4))


def overlap_bounds(first: F, second: F) -> tuple[F, F]:
    if not (0 <= first <= 1 and 0 <= second <= 1):
        raise ValueError("invalid marginal probability")
    return max(F(0), first + second - 1), min(first, second)


def distribution(first: F, second: F, both: F) -> tuple[F, ...]:
    lo, hi = overlap_bounds(first, second)
    if not lo <= both <= hi:
        raise ValueError("both-flags probability incompatible with marginals")
    return 1 - first - second + both, second - both, first - both, both


def gaps(misconduct: tuple[F, ...], compliance: tuple[F, ...]) -> tuple[F, ...]:
    return tuple(m - c for m, c in zip(misconduct, compliance, strict=True))


def charge_probability(law: tuple[F, ...], rule: Iterable[bool]) -> F:
    return sum((w for w, charge in zip(law, rule, strict=True) if charge), F(0))


def optimum(misconduct: tuple[F, ...], compliance: tuple[F, ...]) -> tuple[bool, ...]:
    """Known-law best response among committed deterministic charge rules."""
    return tuple(d > 0 for d in gaps(misconduct, compliance))


def metrics(misconduct: tuple[F, ...], compliance: tuple[F, ...],
            rule: tuple[bool, ...], gain: F, penalty: F) -> dict:
    p_bad = charge_probability(misconduct, rule)
    p_good = charge_probability(compliance, rule)
    delta = p_bad - p_good
    deviation = gain - penalty * delta
    return {
        "charge_patterns": [name for name, charge in zip(PATTERNS, rule, strict=True) if charge],
        "charge_if_misconduct": str(p_bad),
        "charge_if_compliance": str(p_good),
        "charge_gap": str(delta),
        "deviation_margin": str(deviation),
        "choice": "misconduct" if deviation > 0 else "compliance" if deviation < 0 else "tie",
    }


def named_case(m: tuple[F, ...], c: tuple[F, ...], gain: F, penalty: F) -> dict:
    return {
        "pattern_mass_misconduct": list(map(str, m)),
        "pattern_mass_compliance": list(map(str, c)),
        "rules": {name: metrics(m, c, rule, gain, penalty) for name, rule in (
            ("either", OR), ("both", AND), ("first", FIRST), ("second", SECOND),
            ("optimal_known_law", optimum(m, c)),
        )},
    }


def report() -> dict:
    t1, t2, f1, f2 = (F(v, 10) for v in (7, 6, 1, 2))
    m_lo, m_hi = overlap_bounds(t1, t2)
    c_lo, c_hi = overlap_bounds(f1, f2)
    gain, penalty = F(5), F(10)
    laws = {
        "nested_misconduct_disjoint_false_alarms": (m_hi, c_lo),
        "least_overlap_misconduct_nested_false_alarms": (m_lo, c_hi),
        "conditional_independence": (t1*t2, f1*f2),
        "second_is_garbling_of_first": (F(14, 25), F(2, 25)),
    }
    # Each fixed rule is linear in the two overlap parameters; its minimum is at a corner.
    corner_gaps = [
        gaps(distribution(t1, t2, m), distribution(f1, f2, c))
        for m, c in product((m_lo, m_hi), (c_lo, c_hi))
    ]
    guarantees = [(min(charge_probability(d, rule) for d in corner_gaps), rule) for rule in RULES]
    robust = max(v for v, _ in guarantees)
    d_lo, d_hi = m_lo - c_hi, m_hi - c_lo
    sum_gaps = t1 + t2 - f1 - f2
    return {
        "kind": "synthetic_exact_assay",
        "pattern_order": list(PATTERNS),
        "gain": str(gain),
        "penalty": str(penalty),
        "misconduct_marginals": [str(t1), str(t2)],
        "compliance_marginals": [str(f1), str(f2)],
        "sharp_overlap_bounds": {"misconduct": [str(m_lo), str(m_hi)], "compliance": [str(c_lo), str(c_hi)]},
        "sharp_charge_gap_bounds": {
            "both": [str(d_lo), str(d_hi)],
            "either": [str(sum_gaps - d_hi), str(sum_gaps - d_lo)],
        },
        "robust_fixed_rule_gap": str(robust),
        "robust_fixed_rules": [
            [p for p, decision in zip(PATTERNS, rule, strict=True) if decision]
            for v, rule in guarantees if v == robust
        ],
        "cases": {name: named_case(distribution(t1, t2, m), distribution(f1, f2, c), gain, penalty)
                  for name, (m, c) in laws.items()},
    }


if __name__ == "__main__":
    import json

    print(json.dumps(report(), indent=2, sort_keys=True))
