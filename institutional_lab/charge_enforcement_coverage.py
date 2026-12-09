"""Exact conditional coverage for a recommendation-to-discipline audit."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Dispositions:
    discipline: int
    no_discipline: int
    unresolved: int

    def __post_init__(self):
        if any(type(n) is not int or n < 0
               for n in (self.discipline, self.no_discipline, self.unresolved)):
            raise ValueError("outcome counts must be nonnegative integers")
        if not self.total:
            raise ValueError("a nonempty denominator is required")

    @property
    def resolved(self):
        return self.discipline + self.no_discipline

    @property
    def total(self):
        return self.resolved + self.unresolved

    @property
    def resolved_share(self):
        return Fraction(self.discipline, self.resolved) if self.resolved else None

    @property
    def confirmed_share(self):
        return Fraction(self.discipline, self.total)

    @property
    def eventual_bounds(self):
        """Conditional on stable resolved labels and free binary completion."""
        return self.confirmed_share, Fraction(self.discipline + self.unresolved, self.total)


@dataclass(frozen=True)
class ChargeFrame:
    """Missing service records are a separate part of the selected frame."""
    served: Dispositions
    retained_unserved: Dispositions
    missing: int

    def __post_init__(self):
        if not isinstance(self.served, Dispositions) or not isinstance(self.retained_unserved, Dispositions):
            raise ValueError("explicit served and retained groups required")
        if type(self.missing) is not int or self.missing < 0:
            raise ValueError("missing records must be counted separately")

    @property
    def known_service(self):
        return self.served.total + self.retained_unserved.total

    @property
    def known_service_share(self):
        return Fraction(self.served.total, self.known_service)

    @property
    def service_bounds(self):
        total = self.known_service + self.missing
        return Fraction(self.served.total, total), Fraction(self.served.total + self.missing, total)

    @property
    def whole_frame(self):
        a, b = self.served, self.retained_unserved
        return Dispositions(a.discipline + b.discipline, a.no_discipline + b.no_discipline,
                            a.unresolved + b.unresolved + self.missing)

    @property
    def known_route_gap_bounds(self):
        """Served minus retained eventual rates on observed routes only.

        These groups may differ in case composition and observation time.
        No assumption is made about the service route of missing records.
        """
        a0, a1 = self.served.eventual_bounds
        b0, b1 = self.retained_unserved.eventual_bounds
        return a0 - b1, a1 - b0
