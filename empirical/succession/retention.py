"""Conditional stay decision with a public forecast of one named future vacancy."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class RetentionOffer:
    probability: Fraction
    home: int
    outside: int
    office_increment: int

    def __post_init__(self):
        if not isinstance(self.probability, Fraction) or not 0 <= self.probability <= 1:
            raise ValueError("vacancy belief must be an exact probability")
        if any(type(x) is not int for x in (self.home, self.outside, self.office_increment)):
            raise ValueError("integer payoff units required")

    def payoff(self, nominated_if_vacancy):
        if type(nominated_if_vacancy) is not bool:
            raise ValueError("nomination must be an explicit conditional outcome")
        return self.home + (self.probability * self.office_increment if nominated_if_vacancy else 0)

    def stay(self, nominated_if_vacancy):
        """Exact payoff maximization; a tie stays."""
        return self.payoff(nominated_if_vacancy) >= self.outside
