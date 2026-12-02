"""Exact one-period sensitivity for interim escrow versus a stay pending review."""

from dataclasses import dataclass
from fractions import Fraction
import json


@dataclass(frozen=True)
class Screening:
    """Unconditional per-action flag and final collection probabilities."""

    flag: Fraction
    collect: Fraction

    def __post_init__(self) -> None:
        if not all(isinstance(p, (int, Fraction)) and not isinstance(p, bool)
                   for p in (self.flag, self.collect)):
            raise TypeError("screening probabilities must be exact rationals")
        if not 0 <= self.collect <= self.flag <= 1:
            raise ValueError("require 0 <= collect <= flag <= 1")


@dataclass(frozen=True)
class Fixture:
    liquidity: int
    obligation: int
    penalty: int
    gain: int
    fee_per_unit: Fraction
    restraint: Screening
    extraction: Screening

    def __post_init__(self) -> None:
        if not all(type(amount) is int and amount >= 0 for amount in
                   (self.liquidity, self.obligation, self.penalty, self.gain)):
            raise ValueError("monetary inputs must be nonnegative integers")
        if self.obligation > self.liquidity:
            raise ValueError("baseline obligation must already be funded")
        if (not isinstance(self.fee_per_unit, (int, Fraction))
                or isinstance(self.fee_per_unit, bool)):
            raise TypeError("fee rate must be an exact rational")
        if self.fee_per_unit < 0:
            raise ValueError("fee rate must be nonnegative")


@dataclass(frozen=True)
class Outcome:
    flagged_shortfall: int
    expected_collection: Fraction
    expected_escrow_fee: Fraction


def arm(fixture: Fixture, *, extract: bool) -> Outcome:
    """Early hold changes financing, not the terminal penalty distribution."""
    screen = fixture.extraction if extract else fixture.restraint
    immediate_gain = fixture.gain if extract else 0
    shortfall = max(0, fixture.obligation + fixture.penalty
                    - fixture.liquidity - immediate_gain)
    return Outcome(shortfall, Fraction(screen.collect) * fixture.penalty,
                   Fraction(screen.flag) * shortfall * fixture.fee_per_unit)


def comparison(fixture: Fixture) -> tuple[Fraction, Fraction]:
    """Net extraction advantage under a stay and under escrow, respectively."""
    restraint, extraction = arm(fixture, extract=False), arm(fixture, extract=True)
    stay = fixture.gain - extraction.expected_collection + restraint.expected_collection
    return stay, stay - extraction.expected_escrow_fee + restraint.expected_escrow_fee


def _choice(advantage: Fraction) -> str:
    if advantage == 0:
        return "tie"
    return "extract" if advantage > 0 else "restrain"


def report() -> dict:
    """Describe matched fixtures without fitting new empirical parameters."""
    scenarios = {}
    for gain in (9, 11):
        for flag in (Fraction(1, 10), Fraction(1, 2)):
            for liquidity in (20, 40):
                fixture = Fixture(liquidity, 20, 20, gain, Fraction(1),
                                  Screening(flag, Fraction(0)),
                                  Screening(Fraction(3, 5), Fraction(1, 2)))
                stay, escrow = comparison(fixture)
                arms = {}
                for name, extract in (("restraint", False), ("extraction", True)):
                    result = arm(fixture, extract=extract)
                    arms[name] = {
                        "flagged_shortfall": result.flagged_shortfall,
                        "expected_collection_both_policies": str(result.expected_collection),
                        "expected_escrow_fee": str(result.expected_escrow_fee),
                    }
                scenarios[f"gain_{gain}_restraint_flag_{flag}_cash_{liquidity}"] = {
                    "arms": arms,
                    "extraction_advantage": {"stay": str(stay), "escrow": str(escrow)},
                    "strict_choice_or_tie": {"stay": _choice(stay), "escrow": _choice(escrow)},
                }
    return {
        "scope": "synthetic risk-neutral comparison; no regime or empirical estimate",
        "design": {"obligation": 20, "penalty": 20, "fee_per_unit": "1",
                   "extraction_flag": "3/5", "extraction_collect": "1/2",
                   "restraint_collect": "0", "discount": "1"},
        "scenarios": scenarios,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
