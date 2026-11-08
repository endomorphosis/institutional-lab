"""Calendar endpoint observations from modeled person rosters, not move events.

No geography, dates, residents, or calibration parameters are inferred. The
integrated engine's abstract sites/ticks are deliberately not mapped here.
"""
from dataclasses import dataclass
from datetime import date

from .evaluate import CONTRACT, CATS
from .ingest import AGES

DOMESTIC = 'us_50_states_dc'
ABROAD = ('foreign_country', 'puerto_rico', 'us_island_area')
COVERAGES = ('households_only', 'household_and_group_quarters')
AGE_STARTS = (1, 5, 18, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75)


@dataclass(frozen=True)
class Residence:
    """Stable dwelling identity is separate from household membership/site IDs.

    County identifiers are interpreted within state. None means unobserved,
    never an invented domestic location. Abroad follows ACS's broad definition.
    """
    region: str | None
    dwelling: str | None = None
    county: str | None = None
    state: str | None = None

    def __post_init__(self):
        if self.region not in (None, DOMESTIC, *ABROAD):
            raise ValueError('unsupported residence region')
        for value in (self.dwelling, self.county, self.state):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError('geography identifiers must be nonempty strings or None')
        if self.region != DOMESTIC and (self.county is not None or self.state is not None):
            raise ValueError('county/state belong only to domestic geography')


@dataclass(frozen=True)
class Resident:
    person: str
    birth_date: date | None
    residence: Residence
    alive: bool = True
    housing: str = 'household'

    def __post_init__(self):
        if not isinstance(self.person, str) or not self.person.strip():
            raise ValueError('nonempty person identifier required')
        if self.birth_date is not None and type(self.birth_date) is not date:
            raise ValueError('birth_date must be a date or None, not abstract age ticks')
        if not isinstance(self.residence, Residence) or type(self.alive) is not bool:
            raise ValueError('Residence and boolean alive required')
        if self.housing not in ('household', 'group_quarters'):
            raise ValueError('unsupported housing population')


@dataclass(frozen=True)
class Snapshot:
    observed_on: date
    residents: tuple[Resident, ...]
    coverage: str = 'households_only'

    def __post_init__(self):
        if type(self.observed_on) is not date or self.coverage not in COVERAGES:
            raise ValueError('calendar date and supported coverage required')
        if not isinstance(self.residents, tuple) or any(not isinstance(p, Resident) for p in self.residents):
            raise ValueError('residents must be a tuple of Resident records')
        if len({p.person for p in self.residents}) != len(self.residents):
            raise ValueError('duplicate person in snapshot')
        for p in self.residents:
            if p.birth_date is not None and p.birth_date > self.observed_on:
                raise ValueError('birth date after snapshot')
            if self.coverage == 'households_only' and p.housing == 'group_quarters':
                raise ValueError('group quarters contradict household-only coverage')


def year_before(day):
    """Calendar anniversary; February 29 uses February 28 in the prior year."""
    try:
        return day.replace(year=day.year - 1)
    except ValueError:
        return day.replace(year=day.year - 1, day=28)


def age_bin(birth, observed):
    age = observed.year - birth.year - ((observed.month, observed.day) < (birth.month, birth.day))
    return next((AGES[i] for i in range(len(AGES)-1, -1, -1) if age >= AGE_STARTS[i]), None)


def classify(previous, current):
    """Return category or None when an endpoint cannot identify the category."""
    if current.region != DOMESTIC or previous.region is None:
        return None
    if previous.region in ABROAD:
        return 'from_abroad'
    if previous.dwelling is None or current.dwelling is None:
        return None
    if previous.dwelling == current.dwelling:
        return 'same_house'
    if previous.state is None or current.state is None:
        return None
    if previous.state != current.state:
        return 'different_state'
    if previous.county is None or current.county is None:
        return None
    return 'within_county' if previous.county == current.county else 'different_county_same_state'


def _validate_history(snapshots):
    """Global identifiers retain meaning across waves, not only within pairs."""
    by_date, people, dwellings = {}, {}, {}
    for snap in sorted(snapshots, key=lambda s: s.observed_on):
        roster = {p.person: p for p in snap.residents}
        if snap.observed_on in by_date and by_date[snap.observed_on] != (snap.coverage, roster):
            raise ValueError('conflicting snapshots at the same date')
        by_date[snap.observed_on] = (snap.coverage, roster)
        for p in snap.residents:
            old = people.get(p.person)
            if old is not None:
                if old.birth_date != p.birth_date:
                    raise ValueError('birth date changed across snapshots')
                if p.alive and not old.alive:
                    raise ValueError('dead resident reappeared alive')
            people[p.person] = p
            r = p.residence
            if r.dwelling is None:
                continue
            known = dwellings.setdefault(r.dwelling, [None, None, None])
            for i, value in enumerate((r.region, r.state, r.county)):
                if value is not None:
                    if known[i] is not None and known[i] != value:
                        raise ValueError('inconsistent stable dwelling geography')
                    known[i] = value


def observe_year_apart(previous, current):
    """Count current living residents age 1+, joining their prior endpoints.

    Missing history/geography is counted as unresolved, not as a nonmove.
    Deaths and emigrants are outside the current-resident denominator. New
    arrivals require a prior record (which can be abroad); infants are excluded.
    """
    if not isinstance(previous, Snapshot) or not isinstance(current, Snapshot):
        raise ValueError('two Snapshot records required')
    if previous.observed_on != year_before(current.observed_on):
        raise ValueError('snapshots must be exactly one calendar year apart')
    if previous.coverage != current.coverage:
        raise ValueError('snapshot coverage must agree')
    _validate_history((previous, current))
    prior = {p.person: p for p in previous.residents}
    counts = {age: {cat: 0 for cat in CATS} for age in AGES}
    unresolved = dict(unknown_current_region=0, unknown_age=0, missing_prior_residence=0, unknown_endpoint=0)
    excluded = dict(dead=0, outside_domestic_universe=0, under_one=0)
    for p in current.residents:
        old = prior.get(p.person)
        if not p.alive:
            excluded['dead'] += 1
        elif p.residence.region in ABROAD:
            excluded['outside_domestic_universe'] += 1
        elif p.residence.region is None:
            unresolved['unknown_current_region'] += 1
        elif p.birth_date is None:
            unresolved['unknown_age'] += 1
        elif (age := age_bin(p.birth_date, current.observed_on)) is None:
            excluded['under_one'] += 1
        elif old is None:
            unresolved['missing_prior_residence'] += 1
        elif (category := classify(old.residence, p.residence)) is None:
            unresolved['unknown_endpoint'] += 1
        else:
            counts[age][category] += 1
    return dict(observed_on=current.observed_on.isoformat(), coverage=current.coverage,
                counts=counts, unresolved=unresolved, excluded=excluded,
                counted_person_observations=sum(sum(row.values()) for row in counts.values()),
                interpretation='Modeled annual endpoint composition; not calibrated behavior or causal evidence')


def aggregate_observations(snapshot_pairs, *, benchmark_use):
    """Produce diagnostics and, only when eligible, an evaluator payload.

    Requires one observation in each month of one calendar year for the ACS
    distributed-time export. That is an explicit synthetic sampling convention,
    not a reproduction of ACS survey design or proof of representativeness.
    The same person can appear in multiple waves: counts are person-observations.
    """
    if benchmark_use not in ('not_used_for_tuning_declared', 'used_for_tuning', 'unknown'):
        raise ValueError('Declare benchmark_use explicitly')
    snapshot_pairs = list(snapshot_pairs)
    waves = [observe_year_apart(a, b) for a, b in snapshot_pairs]
    _validate_history([s for pair in snapshot_pairs for s in pair])
    if not waves:
        raise ValueError('at least one snapshot pair required')
    dates = [date.fromisoformat(w['observed_on']) for w in waves]
    if len(dates) != len(set(dates)):
        raise ValueError('duplicate observation date')
    counts = {age: {cat: sum(w['counts'][age][cat] for w in waves) for cat in CATS} for age in AGES}
    reasons = []
    if any(w['coverage'] != 'household_and_group_quarters' for w in waves):
        reasons.append('household-only coverage does not match ACS')
    if len(waves) != 12 or len({d.year for d in dates}) != 1 or {d.month for d in dates} != set(range(1, 13)):
        reasons.append('require one observation in each month of one calendar year')
    if any(sum(w['unresolved'].values()) for w in waves):
        reasons.append('unresolved resident endpoints or ages')
    if any(not sum(row.values()) for row in counts.values()):
        reasons.append('every ACS age bin must have a positive observed count')
    payload = None if reasons else dict(observation_contract=dict(CONTRACT), benchmark_use=benchmark_use, counts=counts)
    return dict(waves=waves, counts=counts, evaluator_payload=payload, export_blockers=reasons,
                sampling='One synthetic cross-section per month; repeated persons are not independent observations',
                coverage_status='caller_declared_not_independently_verified',
                scientific_validity_established=False)
