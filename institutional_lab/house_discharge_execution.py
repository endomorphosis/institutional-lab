"""One ordinary House Rule XV discharge path, not a parliamentary simulator."""
from dataclasses import dataclass

SIGNATURES_REQUIRED = 218
MATURITY_DAYS = 7


@dataclass(frozen=True)
class DischargeInputs:
    signatures: int
    calendar_entered: bool
    elapsed_legislative_days: int
    qualified_notice: bool
    designated: bool
    notice_offset: int
    discharge_pass: bool
    special_rule_pass: bool
    bill_pass: bool

    def outcome(self) -> str:
        """Earliest modeled blocker, or House passage (not enactment).

        The two counts use legislative days. Do not supply civil-day gaps.
        A maturity lower bound suffices when it is already at least seven.
        Notice and designation are inputs, not inferred from signatures.
        """
        for x in (self.signatures, self.elapsed_legislative_days, self.notice_offset):
            if type(x) is not int or x < 0:
                raise ValueError("nonnegative integer count required")
        for x in (self.calendar_entered, self.qualified_notice, self.designated,
                  self.discharge_pass, self.special_rule_pass, self.bill_pass):
            if type(x) is not bool:
                raise ValueError("explicit Boolean stage required")
        gates = (
            (self.signatures >= SIGNATURES_REQUIRED, "short_signatures"),
            (self.calendar_entered, "missing_calendar"),
            (self.elapsed_legislative_days >= MATURITY_DAYS, "immature_calendar"),
            (self.qualified_notice, "ineligible_notice"),
            (self.designated, "missing_designation"),
            (1 <= self.notice_offset <= 2, "outside_notice_window"),
            (self.discharge_pass, "discharge_failed"),
            (self.special_rule_pass, "special_rule_failed"),
            (self.bill_pass, "bill_failed"),
        )
        return next((blocker for met, blocker in gates if not met), "completed")
