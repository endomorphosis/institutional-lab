"""Synthetic audit of selection from an outcome-dependent implementation label."""

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
import json


class Confirmation(Enum):
    CONFIRMED = "aligned turnover and known free of deposition through year one"
    FAILED = "misaligned turnover or recorded deposition in year one"
    UNKNOWN = "insufficient observations to confirm implementation"
    NOT_ENACTED = "rule not enacted"


@dataclass(frozen=True)
class Turnover:
    enacted: bool
    aligned: bool | None
    deposed_by_year_one: bool | None

    def __post_init__(self):
        if type(self.enacted) is not bool:
            raise TypeError("enactment must be known")
        if any(x is not None and type(x) is not bool for x in
               (self.aligned, self.deposed_by_year_one)):
            raise TypeError("follow-up flags must be true, false, or unknown")


def provisional_status(t):
    if not isinstance(t, Turnover):
        raise TypeError("typed observations required")
    if not t.enacted:
        return Confirmation.NOT_ENACTED
    if t.aligned is False or t.deposed_by_year_one is True:
        return Confirmation.FAILED
    if t.aligned is True and t.deposed_by_year_one is False:
        return Confirmation.CONFIRMED
    return Confirmation.UNKNOWN


def describe(rows):
    """Describe the next successor only; never use confirmation to estimate causality."""
    rows = tuple(rows)
    groups = {"enacted": [], "not_enacted": [], **{status.value: [] for status in Confirmation}}
    for row in rows:
        state = provisional_status(row)
        groups["enacted" if row.enacted else "not_enacted"].append(row)
        groups[state.value].append(row)

    def bounds(g):
        n = len(g)
        observed = sum(r.deposed_by_year_one is True for r in g)
        missing = sum(r.deposed_by_year_one is None for r in g)
        return dict(n=n, observed_depositions=observed, unknown_outcomes=missing,
                    completion_bounds=(Fraction(observed, n), Fraction(observed+missing, n)) if n else None)

    return {label: bounds(group) for label, group in groups.items()}


def exact_fixture():
    # Identical marginal next-successor outcomes by ex ante group. No model fitted.
    rows = tuple(Turnover(enacted, aligned if enacted else None, event)
                 for enacted in (True, False)
                 for aligned, event in ((True, False), (True, False), (True, True), (False, False)))
    return {"scope": "synthetic audit of next-successor classification; not a historical estimate",
            "follow_up": describe(rows),
            "confirmation_reuses_outcome": "yes, a known first-year deposition precludes confirmation",
            "published_estimate_bias": None}


if __name__ == "__main__":
    print(json.dumps(exact_fixture(), indent=2, sort_keys=True, default=str))
