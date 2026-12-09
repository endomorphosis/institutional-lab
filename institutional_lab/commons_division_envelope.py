"""Fixed-other-counts arithmetic; not a model of parliamentary tie procedure."""
from dataclasses import dataclass


@dataclass(frozen=True)
class MarginEnvelope:
    observed: int
    without_cohort: int
    replacement_low: int
    replacement_high: int

    @property
    def fixed_other_sign(self) -> bool:
        # A tie is not assigned to a side here.
        return (self.observed > 0 and self.replacement_low > 0 or
                self.observed < 0 and self.replacement_high < 0)


def margin_envelope(ayes: int, noes: int, cohort_ayes: int, cohort_noes: int) -> MarginEnvelope:
    """Hold others fixed; each tracked ordinary ballot can stay, switch, or be removed."""
    for x in (ayes,noes,cohort_ayes,cohort_noes):
        if type(x) is not int or x < 0:
            raise ValueError("vote counts must be nonnegative integers")
    if not (cohort_ayes <= ayes and cohort_noes <= noes):
        raise ValueError("tracked ballots are not a subset of the recorded totals")
    observed = ayes-noes
    preserved = (ayes-cohort_ayes)-(noes-cohort_noes)
    size = cohort_ayes+cohort_noes
    return MarginEnvelope(observed,preserved,preserved-size,preserved+size)
