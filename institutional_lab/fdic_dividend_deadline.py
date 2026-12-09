"""Finite bridge ledger for stipulated clearance, not posted or promised cash."""

from collections.abc import Iterable
from dataclasses import dataclass


def _natural(value: int, name: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


@dataclass(frozen=True)
class Receipt:
    clear_day: int
    cents: int

    def __post_init__(self) -> None:
        _natural(self.clear_day, "clear_day")
        _natural(self.cents, "cents")


@dataclass(frozen=True)
class Funding:
    receipts_cents: int
    cash_cents: int
    gap_cents: int

    @property
    def funded(self) -> bool:
        return self.gap_cents == 0


def funding_at(
    opening_cents: int, due_cents: int, deadline: int, receipts: Iterable[Receipt]
) -> Funding:
    """Pre-expense balance with no other inflows/outflows; day cutoff is inclusive."""
    for name, value in (
        ("opening_cents", opening_cents),
        ("due_cents", due_cents),
        ("deadline", deadline),
    ):
        _natural(value, name)
    cleared = sum(row.cents for row in receipts if row.clear_day <= deadline)
    cash = opening_cents + cleared
    return Funding(cleared, cash, max(0, due_cents - cash))
