"""Exact reported count and amount summaries for already-paid invoices."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class PaidInvoices:
    """Amounts are in a common printed unit, e.g. thousands of pounds.

    No all-owed denominator, supplier IDs, bank settlement, or source validation.
    Empty timely/late groups have no average. Zero amount due to reporting
    precision is allowed for a nonempty group, never for the whole denominator.
    """
    paid_count: int
    timely_count: int
    paid_value: int
    timely_value: int

    def __post_init__(self):
        values = (self.paid_count, self.timely_count, self.paid_value, self.timely_value)
        if any(type(n) is not int for n in values):
            raise ValueError("use integers in common reported units")
        if not (self.paid_count > 0 and 0 <= self.timely_count <= self.paid_count
                and self.paid_value > 0 and 0 <= self.timely_value <= self.paid_value):
            raise ValueError("invalid paid-invoice aggregate")
        if self.timely_count == 0 and self.timely_value != 0:
            raise ValueError("empty timely group cannot have paid value")
        if self.timely_count == self.paid_count and self.timely_value != self.paid_value:
            raise ValueError("empty late group cannot have paid value")

    @property
    def count_share(self):
        return Fraction(self.timely_count, self.paid_count)

    @property
    def value_share(self):
        return Fraction(self.timely_value, self.paid_value)

    @property
    def weight_gap(self):
        return self.value_share - self.count_share

    @property
    def late_count(self):
        return self.paid_count - self.timely_count

    @property
    def late_value(self):
        return self.paid_value - self.timely_value

    @property
    def timely_mean(self):
        return Fraction(self.timely_value, self.timely_count) if self.timely_count else None

    @property
    def late_mean(self):
        return Fraction(self.late_value, self.late_count) if self.late_count else None

    @property
    def sign_certificate(self):
        return self.timely_value * self.late_count - self.late_value * self.timely_count
