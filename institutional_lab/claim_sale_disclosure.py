"""Exact prices and seller incentives around a precommitted claim transfer."""

from dataclasses import dataclass
from fractions import Fraction
import json


def probability(value):
    if not isinstance(value, (Fraction, int)) or isinstance(value, bool):
        raise TypeError("probability or share must be an exact rational")
    if not 0 <= value <= 1:
        raise ValueError("probability or share must be in [0,1]")
    return Fraction(value)


@dataclass(frozen=True)
class Market:
    restraint_dividend: int
    extraction_dividend: int
    private_gain: int
    sold: Fraction
    revealed: Fraction

    def __post_init__(self):
        if not all(type(v) is int and v >= 0 for v in (
                self.restraint_dividend, self.extraction_dividend, self.private_gain)):
            raise ValueError("amounts must be nonnegative integers")
        if self.extraction_dividend > self.restraint_dividend:
            raise ValueError("extraction dividend cannot exceed restraint dividend")
        for name in ("sold", "revealed"):
            object.__setattr__(self, name, probability(getattr(self, name)))

    def evaluate(self, extraction_belief):
        """Compare hidden deviations holding the public pricing rule fixed."""
        p = probability(extraction_belief)
        h, l = self.restraint_dividend, self.extraction_dividend
        pool = (1 - p) * h + p * l if self.revealed < 1 and self.sold else None
        seller = {}
        buyer = {}
        for action, dividend, gain in (("restrain", h, 0), ("extract", l, self.private_gain)):
            # Quotes are per unit of claim. No quote is needed for a zero-mass
            # sale branch, and the buyer finances only the transferred share.
            sale = self.sold * self.revealed * dividend
            if pool is not None:
                sale += self.sold * (1 - self.revealed) * pool
            holder_dividend = (1 - self.sold) * dividend
            seller[action] = gain + holder_dividend + sale
            buyer[action] = self.sold * dividend - sale
        return {
            "silent_quote_per_unit": pool,
            "seller_total": seller,
            "buyer_net": buyer,
            "buyer_expected_net": p * buyer["extract"] + (1 - p) * buyer["restrain"],
            "extraction_advantage": seller["extract"] - seller["restrain"],
        }

    def equilibrium_belief_interval(self):
        """Market-consistent action mixing; no exogenous tie selection."""
        gap = self.evaluate(Fraction(1, 2))["extraction_advantage"]
        if gap > 0:
            return (1, 1)
        if gap < 0:
            return (0, 0)
        return (0, 1)


def _serialized(value):
    if isinstance(value, dict):
        return {key: _serialized(v) for key, v in value.items()}
    if isinstance(value, Fraction):
        return str(value)
    return value


def report():
    joint = {}
    for sold, reveal in (
            (0, 0), (Fraction(3, 4), 0), (Fraction(3, 4), Fraction(3, 7)),
            (Fraction(3, 4), 1), (1, 0), (1, Fraction(4, 7)), (1, 1)):
        fixture = Market(12, 5, 4, sold, reveal)
        low, high = fixture.equilibrium_belief_interval()
        priors = (low,) if low == high else (low, Fraction(1, 2), high)
        joint[f"sale_{sold}_reveal_{reveal}"] = {
            "extraction_belief_interval": [low, high],
            "equilibrium_examples": {str(p): fixture.evaluate(p) for p in priors},
        }
    return _serialized({
        "schema": "institutional-lab/claim-sale-disclosure/v1",
        "scope": "synthetic single decision with committed sale and one subsequent dividend",
        "fixture": {"restraint_dividend": 12, "extraction_dividend": 5, "private_gain": 4},
        "comparisons": joint,
    })


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
