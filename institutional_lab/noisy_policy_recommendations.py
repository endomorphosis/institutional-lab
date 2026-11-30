"""Exact obedience under private, possibly informative hints about rival policy."""
from fractions import Fraction

from .bilateral_policy_competition import _exact
from .empirical_exit_game import _hash, _jsonable
from .policy_correlated_equilibria import (
    PROFILES, _bounded, _dot, _normalize_payoffs, _obedience_constraints,
    _probability_constraints, _vertices,
)

SCHEMA = "institutional-lab/noisy-policy-recommendations/v1"


def solve_noisy_policy_recommendations(payoffs, *, hint_accuracy):
    """Return the convex hull of recommendation-following distributions.

    Each ruler observes its recommended action and a private R/X hint about the
    other ruler's recommendation. Conditional on the recommended profile, the
    hint is correct with the specified ruler-specific probability. Test a flip
    separately after every own recommendation and hint. Zero-probability
    observations constrain nothing. The obedience set can be empty.
    """
    values = _normalize_payoffs(payoffs)
    if type(hint_accuracy) not in (tuple, list) or len(hint_accuracy) != 2:
        raise ValueError("two exact hint accuracies required")
    accuracy = tuple(_exact(x, "hint accuracy") for x in hint_accuracy)
    if any(not Fraction(1, 2) <= a <= 1 for a in accuracy):
        raise ValueError("hint accuracies must be in [1/2, 1]")

    constraints = _probability_constraints()
    for (i, recommendation, gains) in _obedience_constraints(values):
        for hint in ("R", "X"):
            likelihoods = [accuracy[i] if p[1-i] == hint else 1-accuracy[i]
                           for p in PROFILES]
            constraints.append((
                f"owner_{i}_obey_{recommendation}_hint_{hint}",
                tuple(_bounded(g*l) for g, l in zip(gains, likelihoods)),
            ))
    vertices = _vertices(constraints)
    return _jsonable(dict(
        schema=SCHEMA, payoffs=values, payoff_sha256=_hash(values),
        hint_accuracy=accuracy, profile_order=PROFILES,
        constraints={name: dict(zip(PROFILES, coeffs)) for name, coeffs in constraints},
        vertices=[dict(profile_probabilities=dict(zip(PROFILES, point)),
                       observation_weighted_obedience_slacks={
                           name: _dot(coeffs, point) for name, coeffs in constraints[4:]})
                  for point in vertices],
        representation="Convex hull of the listed vertices, with nonnegative probabilities summing to one.",
        obedience_feasible=bool(vertices),
        empirical_data_used=False, whole_society_validated=False,
    ))
