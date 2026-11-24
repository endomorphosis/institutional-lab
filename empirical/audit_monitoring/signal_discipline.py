"""Exact reference assay for action-independent audits and committed cash penalties."""

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product


@dataclass(frozen=True)
class Rule:
    penalize_flag: bool
    penalize_clean: bool

    def __post_init__(self) -> None:
        if type(self.penalize_flag) is not bool or type(self.penalize_clean) is not bool:
            raise TypeError("the deployed decision on each signal must be Boolean")


RULES = tuple(Rule(*actions) for actions in product((False, True), repeat=2))


@dataclass(frozen=True)
class Assessment:
    penalty_if_compliant: Q
    penalty_if_harmful: Q
    deviation_margin: Q

    @property
    def strictly_deters(self) -> bool:
        return self.deviation_margin < 0


@dataclass(frozen=True)
class AuditGame:
    coverage: Q
    flag_if_harmful: Q
    flag_if_compliant: Q
    penalty: Q
    gain_after_exit: Q

    def __post_init__(self) -> None:
        for name in ("coverage", "flag_if_harmful", "flag_if_compliant", "penalty", "gain_after_exit"):
            value = getattr(self, name)
            if type(value) not in (Q, int):
                raise TypeError("use integers or fractions for exact payoffs")
            object.__setattr__(self, name, Q(value))
        if not all(0 <= p <= 1 for p in (self.coverage, self.flag_if_harmful, self.flag_if_compliant)):
            raise ValueError("coverage and conditional flag rates must be probabilities")
        if self.penalty < 0:
            raise ValueError("penalty cannot be negative")

    def assess(self, rule: Rule) -> Assessment:
        def expected(flag_rate: Q) -> Q:
            charge_given_audit = (
                flag_rate * rule.penalize_flag + (1 - flag_rate) * rule.penalize_clean
            )
            return self.coverage * self.penalty * charge_given_audit

        compliant = expected(self.flag_if_compliant)
        harmful = expected(self.flag_if_harmful)
        return Assessment(compliant, harmful, self.gain_after_exit - (harmful - compliant))

    def least_deviation_margin(self) -> Q:
        """Exact unconstrained minimum over both deterministic decisions."""
        return self.gain_after_exit - (
            self.coverage * self.penalty * abs(self.flag_if_harmful - self.flag_if_compliant)
        )


if __name__ == "__main__":
    for a, t, f in [(5, 8, 1), (5, 8, 5), (10, 8, 8), (5, 1, 8), (5, 8, 4)]:
        game = AuditGame(Q(a, 10), Q(t, 10), Q(f, 10), 10, 2)
        print(a, t, f, "flag-only margin:", game.assess(Rule(True, False)).deviation_margin,
              "best possible margin:", game.least_deviation_margin())
