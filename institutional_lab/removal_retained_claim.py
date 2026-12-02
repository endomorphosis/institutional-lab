"""Exact synthetic comparison of removal risk and a retained dividend claim."""

from dataclasses import dataclass, fields
from fractions import Fraction
import json


def _exact(value, name):
    if type(value) not in (int, str, Fraction):
        raise ValueError(f"{name} must be an integer, rational string or Fraction")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be an exact rational") from exc


def _unit_interval(value, name):
    value = _exact(value, name)
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be in [0,1]")
    return value


def classify(gap):
    """Classify diversion minus restraint (not a transition probability)."""
    gap = _exact(gap, "gap")
    if gap < 0:
        return "strict_restraint"
    if gap > 0:
        return "strict_diversion"
    return "tie"


@dataclass(frozen=True)
class AffineGap:
    """Exact D-minus-C gap over feasible p_diversion in [0,1]."""

    at_zero: Fraction
    slope: Fraction

    def __post_init__(self):
        for name in ("at_zero", "slope"):
            object.__setattr__(self, name, _exact(getattr(self, name), name))

    @property
    def at_one(self):
        return self.at_zero + self.slope

    @property
    def range(self):
        return tuple(sorted((self.at_zero, self.at_one)))

    @property
    def algebraic_tie(self):
        return -self.at_zero / self.slope if self.slope else None

    @property
    def reachable_tie(self):
        root = self.algebraic_tie
        return root if root is not None and 0 <= root <= 1 else None

    @property
    def all_ties(self):
        return self.at_zero == self.slope == 0

    @property
    def reachable_choices(self):
        low, high = self.range
        return tuple(choice for choice, reachable in (
            ("strict_restraint", low < 0),
            ("tie", low <= 0 <= high),
            ("strict_diversion", high > 0),
        ) if reachable)


@dataclass(frozen=True)
class RemovalTerms:
    """Office return and private dividends use common payoff units.

    Share and office rules are the same under either action. The owner keeps
    the upfront gain from diversion even if subsequently replaced.
    """

    gain: Fraction
    office_return: Fraction
    restraint_stay_dividend: Fraction
    diversion_stay_dividend: Fraction
    restraint_successor_dividend: Fraction
    diversion_successor_dividend: Fraction
    stay_share: Fraction
    out_share: Fraction

    def __post_init__(self):
        for field in fields(self):
            name = field.name
            value = getattr(self, name)
            if name.endswith("_share"):
                value = _unit_interval(value, name)
            else:
                value = _exact(value, name)
                if value < 0:
                    raise ValueError(f"{name} must be nonnegative")
            object.__setattr__(self, name, value)

    def branch_payoffs(self, divert):
        """Return (incumbent stays, incumbent replaced) payoffs, including G."""
        if type(divert) is not bool:
            raise ValueError("divert must be boolean")
        stay_dividend, successor_dividend, gain = (
            (self.diversion_stay_dividend, self.diversion_successor_dividend, self.gain)
            if divert else
            (self.restraint_stay_dividend, self.restraint_successor_dividend, 0)
        )
        return (gain + self.office_return + self.stay_share * stay_dividend,
                gain + self.out_share * successor_dividend)

    def expected(self, divert, replacement_probability):
        p = _unit_interval(replacement_probability, "replacement probability")
        stay, replaced = self.branch_payoffs(divert)
        return (1 - p) * stay + p * replaced

    def gap(self, p_restraint, p_diversion):
        return self.expected(True, p_diversion) - self.expected(False, p_restraint)

    @property
    def p_restraint_slope(self):
        stay, replaced = self.branch_payoffs(False)
        return stay - replaced  # Restraint payoff is subtracted in the gap.

    def diversion_frontier(self, p_restraint):
        stay, replaced = self.branch_payoffs(True)
        return AffineGap(stay - self.expected(False, p_restraint), replaced - stay)


def _report_case(terms, p_restraint, probabilities):
    frontier = terms.diversion_frontier(p_restraint)
    c_stay, c_out = terms.branch_payoffs(False)
    d_stay, d_out = terms.branch_payoffs(True)
    return {
        "inputs": {field.name: str(getattr(terms, field.name)) for field in fields(terms)},
        "p_restraint": str(p_restraint),
        "branch_payoffs": {
            "restraint_stays": str(c_stay), "restraint_replaced": str(c_out),
            "diversion_stays": str(d_stay), "diversion_replaced": str(d_out),
        },
        "p_restraint_gap_slope": str(terms.p_restraint_slope),
        "p_diversion_frontier": {
            "gap_at_zero": str(frontier.at_zero), "gap_at_one": str(frontier.at_one),
            "gap_slope": str(frontier.slope),
            "gap_range": [str(x) for x in frontier.range],
            "algebraic_tie": None if frontier.algebraic_tie is None else str(frontier.algebraic_tie),
            "reachable_tie": None if frontier.reachable_tie is None else str(frontier.reachable_tie),
            "all_ties": frontier.all_ties,
            "reachable_choices": list(frontier.reachable_choices),
        },
        "rows": [
            {"p_diversion": str(p), "restraint_payoff": str(terms.expected(False, p_restraint)),
             "diversion_payoff": str(terms.expected(True, p)),
             "diversion_minus_restraint": str(terms.gap(p_restraint, p)),
             "choice": classify(terms.gap(p_restraint, p))}
            for p in probabilities
        ],
    }


def report():
    probabilities = (Fraction(0), Fraction(1, 4), Fraction(3, 4), Fraction(1))
    no_stake = RemovalTerms(3, 4, 12, 8, 12, 16, 0, 0)
    intact = RemovalTerms(3, 4, 12, 8, 12, 16, 1, 1)
    forfeited = RemovalTerms(3, 4, 12, 8, 12, 16, 1, 0)
    flat = RemovalTerms(3, 4, 12, 8, 12, 12, 1, 1)
    return {
        "classification": "synthetic exact one-shot payoff comparison",
        "scope": "Assumed choice-conditional replacement risks and personal receipts; no estimated rates, welfare or institutional ranking.",
        "cases": {
            "no_stake": _report_case(no_stake, 0, probabilities),
            "intact_stake": _report_case(intact, 0, probabilities),
            "forfeited_on_removal": _report_case(forfeited, 0, probabilities),
            "intact_zero_slope_control": _report_case(flat, 0, probabilities),
            "no_stake_false_removal_control": _report_case(no_stake, Fraction(1, 8), probabilities),
            "intact_false_removal_control": _report_case(intact, Fraction(1, 8), probabilities),
            "forfeiture_false_removal_control": _report_case(forfeited, Fraction(1, 8), probabilities),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
