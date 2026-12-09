"""Route-labelled House passage and fixed-denominator suspension arithmetic."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AgendaOutcome:
    """Recorded predicates, not facts imputed from missing records.

    Bill passage under the alternate path is a separate input. If several
    routes are available this does not model priority or substitute preferences.
    """
    calendar_entered: bool
    discharge_adopted: bool
    special_order_adopted: bool
    direct_bill_passed: bool
    alternate_bill_passed: bool

    def completions(self) -> tuple[bool, bool]:
        inputs = (self.calendar_entered, self.discharge_adopted, self.special_order_adopted,
                  self.direct_bill_passed, self.alternate_bill_passed)
        if any(type(x) is not bool for x in inputs):
            raise ValueError("route stages must be explicit Booleans")
        return all(inputs[:4]), self.alternate_bill_passed

    def same_bill_passed(self) -> bool:
        return any(self.completions())


def suspension_required_yeas(cast: int) -> int:
    """Ceiling of two-thirds of counted Yea/Nay votes, holding that count fixed."""
    if type(cast) is not int or cast <= 0:
        raise ValueError("cast denominator must be a positive integer")
    return (2 * cast + 2) // 3
