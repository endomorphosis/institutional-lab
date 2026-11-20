"""Exact two-world witness for counterfactual exit nonidentification."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json

from .observe import Month, observe

RESTRAINT = 'restraint'
EXTRACTION = 'extraction'
ORIGIN = 'origin-dwelling'
DESTINATION = 'destination-dwelling'
ROUTINE = 'routine'
CANDIDATE = 'candidate'
BASELINE_AGES = {('synthetic', ROUTINE): 36, ('synthetic', CANDIDATE): 36}


@dataclass(frozen=True)
class World:
    """Only this December extraction-branch slot differs between worlds."""
    extraction_slot: bool

    def __post_init__(self):
        if type(self.extraction_slot) is not bool:
            raise ValueError('extraction slot must be Boolean')


def leaves(world, policy):
    if policy not in (RESTRAINT, EXTRACTION):
        raise ValueError('unknown policy')
    return policy == EXTRACTION and world.extraction_slot


def history(world, policy):
    """All person-month rows, with synthetic codes derived from each change."""
    candidate_leaves = leaves(world, policy)
    rows = []
    for person in (ROUTINE, CANDIDATE):
        previous = None
        for month in range(1, 13):
            away = 2 <= month < 7 if person == ROUTINE else candidate_leaves and month == 12
            residence = DESTINATION if away else ORIGIN
            mover = None if previous is None else 1 if previous == residence else 3
            rows.append(Month('synthetic', person, month, residence, mover))
            previous = residence
    return rows


def observed(world):
    """Restraint is experimentally assigned, not selected by the owner."""
    return dict(policy=RESTRAINT, rows=[asdict(r) for r in history(world, RESTRAINT)])


def payoff(world, *, baseline, gain, contribution):
    """Singleton specialization of SignedExitLoss.extractReturn, in integer PV units."""
    if any(type(x) is not int for x in (baseline, gain, contribution)) or gain <= 0:
        raise ValueError('integer payoff units and positive extraction gain required')
    departure = leaves(world, EXTRACTION)
    loss = contribution if departure else 0
    extraction = baseline + gain - loss
    return dict(incremental_departures=int(departure), signed_loss=loss,
                extraction_return=extraction, restraint_return=baseline,
                net_extraction_incentive=extraction-baseline,
                weak_restraint=extraction<=baseline, strict_restraint=extraction<baseline)


def evaluate():
    facts = dict(baseline=10, gain=3, contribution=5)
    closed, open_ = World(False), World(True)
    a, b = observed(closed), observed(open_)
    if a != b:
        raise AssertionError('observations differ')
    def fixture(world, policy):
        return observe(history(world, policy), baseline_ages=BASELINE_AGES,
                       reference_year=2022, clock_basis='calendar_month')
    sa, sb = fixture(closed, RESTRAINT), fixture(open_, RESTRAINT)
    if sa != sb:
        raise AssertionError('synthetic observer outputs differ')
    return dict(
        scope='synthetic identification counterexample, not fitted evidence',
        common_payoff_inputs=facts,
        common_observation=a,
        canonical_observation_sha256=sha256(json.dumps(a, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        common_synthetic_observer=sa,
        worlds={name: dict(extraction_slot=w.extraction_slot, **payoff(w, **facts),
                           counterfactual_candidate_december=asdict(history(w, EXTRACTION)[-1]),
                           counterfactual_synthetic_observer=fixture(w, EXTRACTION))
                for name, w in [('closed',closed),('open',open_)]}
    )


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
