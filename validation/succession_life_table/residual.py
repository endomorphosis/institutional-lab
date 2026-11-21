"""Exact, off-engine accounting for an already modeled source of death."""
from dataclasses import dataclass
from fractions import Fraction
import json

from .benchmark import AGES, SURVIVORS, survival


class BaselineExceedsTarget(ValueError):
    """A nonnegative additional risk cannot repair this baseline."""


@dataclass(frozen=True)
class Budget:
    target: Fraction
    baseline: Fraction
    additional_conditional: Fraction | None

    @property
    def additional_unconditional(self):
        if self.additional_conditional is None:
            return Fraction(0)
        return (1 - self.baseline) * self.additional_conditional


def allocate(target: Fraction, baseline: Fraction) -> Budget:
    """Two ordered stages over one interval; both inputs refer to its entrants."""
    if type(target) is not Fraction or type(baseline) is not Fraction:
        raise TypeError("use exact Fraction probabilities")
    if not (0 <= target <= 1 and 0 <= baseline <= 1):
        raise ValueError("probabilities must be in [0, 1]")
    if baseline > target:
        raise BaselineExceedsTarget("baseline deaths alone exceed all-cause target")
    additional = None if baseline == 1 else (target - baseline) / (1 - baseline)
    return Budget(target, baseline, additional)


SCENARIOS = (Fraction(0), Fraction(1, 20), Fraction(1, 10))


def evaluate():
    results = {}
    for baseline in SCENARIOS:
        audits = []
        for period, strata in SURVIVORS.items():
            for sex, counts in strata.items():
                landmarks = dict(zip(AGES, counts, strict=True))
                chained = Fraction(1)
                failures = []
                for lo, hi in zip(AGES, AGES[1:]):
                    target = 1 - survival(landmarks, lo, hi)
                    try:
                        row = allocate(target, baseline)
                    except BaselineExceedsTarget:
                        failures.append(lo)
                        continue
                    recovery = 1 - row.baseline - row.additional_unconditional
                    assert recovery == 1 - target
                    chained *= recovery
                observed = survival(landmarks, AGES[0], AGES[-1])
                if not failures:
                    assert chained == observed
                audits.append(dict(
                    period=period, stratum=sex, incompatible_decade_start_ages=failures,
                    reconstructed_survival_20_to_90=None if failures else str(chained),
                    target_survival_20_to_90=str(observed)))
        results[str(baseline)] = dict(
            infeasible_intervals=sum(len(a["incompatible_decade_start_ages"]) for a in audits),
            feasible_stratum_periods=sum(not a["incompatible_decade_start_ages"] for a in audits),
            audits=audits)
    return dict(intervals_per_scenario=28,
                baseline_scope="synthetic constant entrant risk per decade, not fitted",
                results=results)


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2, sort_keys=True))
