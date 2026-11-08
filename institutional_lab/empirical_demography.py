"""Opt-in deterministic expected-cohort period projection, not a society ABM.

No legacy age, genome, pairing, food, cash or starvation mechanisms are invoked.
Rates are empirical marginals; their reproduction does not validate causes.
"""
from dataclasses import dataclass, field
from pathlib import Path
import csv
from copy import deepcopy
import hashlib
import json
import math

SEXES = ('male', 'female')
PROFILE_SCHEMA = 'institutional-lab/demography-profile/v1'
NEWBORN_SEX_BASIS = '2024 NCHS rounded ratio: 1045 male births per 1000 female births; approximation, not exact counts'


def _payload_hash(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def _contained_file(root, filename):
    if not isinstance(filename, str) or not filename or Path(filename).is_absolute() or '..' in Path(filename).parts:
        raise ValueError('unsafe manifest filename')
    path = (root/filename).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('manifest file escapes data directory')
    return path


def _finite(value, name, lower=0., upper=math.inf):
    try:
        valid = (not isinstance(value, bool) and isinstance(value, (int, float))
                 and math.isfinite(value) and lower <= value <= upper)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError('invalid ' + name)


@dataclass(frozen=True)
class DemographyProfile:
    population: dict
    annual_qx: dict
    terminal_ex: dict
    fertility_per_female_year: tuple
    fertility_age_starts: tuple = tuple(range(10, 50, 5))
    year: int = 2024
    provenance: dict = field(default_factory=dict)
    fertility_parameters: dict | None = None
    _verification: dict = field(default_factory=lambda: {
        "source_status": "supplied_unverified", "payload_integrity": "not_serialized",
        "authenticity": "not established"}, init=False, repr=False, compare=False)
    _validated_payload_sha256: str = field(default='', init=False, repr=False, compare=False)

    def __post_init__(self):
        # frozen=True only protects attribute assignment, not nested containers.
        # Detach caller inputs, then detect direct nested edits at use/export.
        for name in ('population', 'annual_qx', 'terminal_ex', 'fertility_per_female_year',
                     'fertility_age_starts', 'provenance', 'fertility_parameters'):
            object.__setattr__(self, name, deepcopy(getattr(self, name)))
        if not isinstance(self.provenance, dict): raise ValueError('provenance must be an object')
        if self.provenance.get('source_manifest'):
            object.__setattr__(self, '_verification', dict(source_status='source_asserted_not_reverified',
                payload_integrity='not_serialized', authenticity='not established'))
        if type(self.year) is not int or not 1900 <= self.year <= 2200:
            raise ValueError('invalid profile year')
        if set(self.population) != set(SEXES) or set(self.annual_qx) != set(SEXES) or set(self.terminal_ex) != set(SEXES):
            raise ValueError('male/female source denominator categories required')
        for sex in SEXES:
            if len(self.population[sex]) != 101 or len(self.annual_qx[sex]) != 101:
                raise ValueError('complete ages 0..99 and 100+ required')
            for n in self.population[sex]: _finite(n, 'population')
            for q in self.annual_qx[sex][:-1]: _finite(q, 'closed annual qx', upper=1-1e-15)
            _finite(self.annual_qx[sex][-1], 'terminal qx', upper=1.)
            if self.annual_qx[sex][-1] != 1: raise ValueError('terminal open-interval qx must equal one')
            _finite(self.terminal_ex[sex], 'terminal remaining life', lower=1e-12)
        if tuple(self.fertility_age_starts) != tuple(range(10,50,5)) or len(self.fertility_per_female_year) != 8:
            raise ValueError('eight specified fertility reporting bins required')
        for rate in self.fertility_per_female_year: _finite(rate, 'birth count intensity')
        if self.fertility_parameters is not None:
            from .demographic_calibration import validate_parameters
            validate_parameters(self.fertility_parameters)
        try:
            seal = _payload_hash(self._payload())
        except (TypeError, ValueError) as exc:
            raise ValueError('profile payload must contain finite JSON-compatible values') from exc
        object.__setattr__(self, '_validated_payload_sha256', seal)

    def _payload(self):
        return deepcopy(dict(schema=PROFILE_SCHEMA, population=self.population, annual_qx=self.annual_qx,
                    terminal_ex=self.terminal_ex, fertility_per_female_year=list(self.fertility_per_female_year),
                    fertility_age_starts=list(self.fertility_age_starts), year=self.year, provenance=self.provenance, fertility_parameters=self.fertility_parameters))

    def _validate_unchanged(self):
        try:
            unchanged = _payload_hash(self._payload()) == self._validated_payload_sha256
        except (TypeError, ValueError):
            unchanged = False
        if not unchanged:
            raise ValueError('profile modified after validation; use dataclasses.replace to create a validated profile')

    def to_dict(self):
        self._validate_unchanged()
        result = self._payload()
        result["payload_sha256"] = _payload_hash(result)
        return result


@dataclass(frozen=True)
class DemographyConfig:
    start_date: str = '2024-07-01'
    steps_per_year: int = 12
    tail_policy: str = 'exponential_e100'
    newborn_female_fraction: float = 1000/2045
    newborn_sex_basis: str = NEWBORN_SEX_BASIS

    def __post_init__(self):
        if type(self.steps_per_year) is not int or self.steps_per_year not in (12,24,48,96):
            raise ValueError('steps_per_year must be 12, 24, 48 or 96')
        if self.tail_policy != 'exponential_e100': raise ValueError('explicit exponential_e100 tail policy required')
        _finite(self.newborn_female_fraction, 'newborn female fraction', upper=1.)
        if self.newborn_female_fraction != 1000/2045 and self.newborn_sex_basis == NEWBORN_SEX_BASIS:
            raise ValueError('custom newborn sex fraction requires explicit override basis')
        if not isinstance(self.newborn_sex_basis, str) or not self.newborn_sex_basis.strip():
            raise ValueError('newborn sex split basis required')
        from datetime import date
        try: date.fromisoformat(self.start_date)
        except (ValueError, TypeError): raise ValueError('invalid start_date') from None



def _validate_migration_metadata(allocation_basis, provenance):
    if not isinstance(allocation_basis, str) or not allocation_basis.strip():
        raise ValueError('explicit migration allocation basis required')
    if not isinstance(provenance, dict) or any(
        not isinstance(provenance.get(key), str) or not provenance[key].strip()
        for key in ('source', 'reference_period')):
        raise ValueError('migration provenance requires source and reference_period strings')
    window_keys = ('observation_start_date', 'observation_end_date')
    if any(key in provenance for key in window_keys):
        from datetime import date
        try:
            start, end = (date.fromisoformat(provenance[key]) for key in window_keys)
        except (KeyError, TypeError, ValueError):
            raise ValueError('migration observation window requires both valid ISO dates') from None
        if any(provenance[key] != value.isoformat() for key, value in zip(window_keys, (start, end))):
            raise ValueError('migration observation dates must use YYYY-MM-DD format')
        if end <= start: raise ValueError('migration observation window must be increasing')


@dataclass(frozen=True)
class NetInternationalMigration:
    """Explicit signed net flow, not gross arrivals or a behavioral propensity.

    ``annual_persons`` is persons/year, held fixed throughout the scenario.
    Both source-sex arrays must contain all 101 age bins (0..99, 100+), even
    zero-weight strata. Weights are supplied allocation assumptions: they are
    never inferred from the population or silently normalized. Provenance must
    identify the source and its reference period; runtime does not verify it.
    """
    annual_persons: float
    age_sex_weights: dict
    allocation_basis: str
    provenance: dict
    _validated_payload_sha256: str = field(default='', init=False, repr=False, compare=False)

    def __post_init__(self):
        _finite(self.annual_persons, 'annual net international migration persons', lower=-math.inf)
        for name in ('age_sex_weights', 'provenance'):
            object.__setattr__(self, name, deepcopy(getattr(self, name)))
        if not isinstance(self.age_sex_weights, dict) or set(self.age_sex_weights) != set(SEXES):
            raise ValueError('migration requires both male/female source-sex allocation arrays')
        for sex in SEXES:
            weights = self.age_sex_weights[sex]
            if not isinstance(weights, (list, tuple)) or len(weights) != 101:
                raise ValueError('migration requires complete ages 0..99 and 100+ for each source sex')
            for weight in weights: _finite(weight, 'migration allocation weight', upper=1.)
        weight_sum = math.fsum(w for sex in SEXES for w in self.age_sex_weights[sex])
        if not math.isclose(weight_sum, 1., rel_tol=0., abs_tol=1e-12):
            raise ValueError('migration allocation weights must sum to one; no automatic normalization')
        _validate_migration_metadata(self.allocation_basis, self.provenance)
        try:
            seal = _payload_hash(self._payload())
        except (TypeError, ValueError) as exc:
            raise ValueError('migration payload must contain finite JSON-compatible values') from exc
        object.__setattr__(self, '_validated_payload_sha256', seal)

    def _payload(self):
        return deepcopy(dict(schema='institutional-lab/net-international-migration/v1',
            annual_persons=self.annual_persons, units='persons/year',
            age_sex_weights=self.age_sex_weights, allocation_basis=self.allocation_basis,
            provenance=self.provenance))

    def _validate_unchanged(self):
        try:
            unchanged = _payload_hash(self._payload()) == self._validated_payload_sha256
        except (TypeError, ValueError):
            unchanged = False
        if not unchanged:
            raise ValueError('migration modified after validation; use dataclasses.replace for new inputs')

    def to_dict(self):
        self._validate_unchanged()
        result = self._payload()
        result['payload_sha256'] = self._validated_payload_sha256
        return result


@dataclass(frozen=True)
class GrossInternationalMigration:
    """Explicit annual incoming/outgoing persons by age/source sex, not rates."""
    annual_incoming: dict
    annual_outgoing: dict
    allocation_basis: str
    provenance: dict
    _validated_payload_sha256: str = field(default='', init=False, repr=False, compare=False)

    def __post_init__(self):
        for name in ('annual_incoming', 'annual_outgoing', 'provenance'):
            object.__setattr__(self, name, deepcopy(getattr(self, name)))
        for values in (self.annual_incoming, self.annual_outgoing):
            if not isinstance(values, dict) or set(values) != set(SEXES):
                raise ValueError('gross migration requires male/female arrays')
            for sex in SEXES:
                if not isinstance(values[sex], (list, tuple)) or len(values[sex]) != 101:
                    raise ValueError('gross migration requires ages 0..99 and 100+')
                for amount in values[sex]: _finite(amount, 'gross annual persons')
            _gross_sum(v for sex in SEXES for v in values[sex])
        _validate_migration_metadata(self.allocation_basis, self.provenance)
        try:
            seal = _payload_hash(self._payload())
        except (TypeError, ValueError) as exc:
            raise ValueError('gross migration payload must be finite JSON-compatible values') from exc
        object.__setattr__(self, '_validated_payload_sha256', seal)

    def _payload(self):
        return deepcopy(dict(schema='institutional-lab/gross-international-migration/v1',
            annual_incoming=self.annual_incoming, annual_outgoing=self.annual_outgoing,
            units='persons/year', allocation_basis=self.allocation_basis, provenance=self.provenance))

    def _validate_unchanged(self):
        try:
            unchanged = _payload_hash(self._payload()) == self._validated_payload_sha256
        except (TypeError, ValueError):
            unchanged = False
        if not unchanged: raise ValueError('gross migration modified after validation')

    def to_dict(self):
        self._validate_unchanged()
        result = self._payload()
        result['payload_sha256'] = self._validated_payload_sha256
        return result


@dataclass(frozen=True)
class GrossMigrationSchedule:
    """Explicit monthly sequence of annualized gross migration scenarios."""
    start_date: str
    flows: tuple
    _validated_payload_sha256: str = field(default='', init=False, repr=False, compare=False)

    def __post_init__(self):
        from datetime import date
        try:
            parsed = date.fromisoformat(self.start_date)
        except (TypeError, ValueError):
            raise ValueError('schedule start_date requires YYYY-MM-DD') from None
        if self.start_date != parsed.isoformat():
            raise ValueError('schedule start_date requires YYYY-MM-DD')
        if not isinstance(self.flows, (list, tuple)) or len(self.flows) > 1200:
            raise ValueError('schedule requires at most 1200 ordered monthly flows')
        for flow in self.flows:
            if not isinstance(flow, GrossInternationalMigration):
                raise ValueError('schedule entries must be GrossInternationalMigration')
            flow._validate_unchanged()
        object.__setattr__(self, 'flows', tuple(deepcopy(self.flows)))
        # Reject cumulative overflow before any model state is advanced.
        for name in ('annual_incoming', 'annual_outgoing'):
            _gross_sum(v/12 for flow in self.flows for sex in SEXES for v in getattr(flow, name)[sex])
        object.__setattr__(self, '_validated_payload_sha256', _payload_hash(self._payload()))

    def _payload(self):
        return dict(schema='institutional-lab/gross-migration-schedule/v1',
                    start_date=self.start_date, flows=[flow.to_dict() for flow in self.flows],
                    units='annualized persons/year; each flow applies for one equal 1/12-year month')

    def _validate_unchanged(self):
        try:
            unchanged = _payload_hash(self._payload()) == self._validated_payload_sha256
        except (TypeError, ValueError):
            unchanged = False
        if not unchanged:
            raise ValueError('gross migration schedule modified after validation')

    def to_dict(self):
        self._validate_unchanged()
        result = self._payload()
        result['payload_sha256'] = self._validated_payload_sha256
        return result


def _gross_sum(values):
    try:
        value = math.fsum(values)
    except OverflowError as exc:
        raise ValueError('gross migration mass overflow') from exc
    _finite(value, 'gross migration mass')
    return value


def _apply_gross_migration_half_step(masses, migration, k, incoming_ledger, outgoing_ledger, step, phase):
    """Preflight every cell and ledger before committing a boundary update.

    Departures use the pre-boundary resident stock; incoming mass at the same
    boundary cannot finance them. Removal preserves actual within-age shares.
    """
    migration._validate_unchanged()
    proposed = deepcopy(masses)
    ins, outs = deepcopy(incoming_ledger), deepcopy(outgoing_ledger)
    incoming, outgoing = [], []
    for sex in SEXES:
        for age in range(101):
            inc = migration.annual_incoming[sex][age]/(2*k)
            out = migration.annual_outgoing[sex][age]/(2*k)
            if inc == 0. and out == 0.: continue
            lo, hi = (age*k, (age+1)*k) if age < 100 else (100*k, 100*k+1)
            available = _gross_sum(masses[sex][lo:hi])
            if out > available:
                raise ValueError(f'infeasible gross departure at substep {step+1} {phase}: {sex} age {age}')
            fraction = (available-out)/available if out else 1.
            for i in range(lo, hi):
                proposed[sex][i] = masses[sex][i]*fraction + inc/(hi-lo)
                _finite(proposed[sex][i], 'post-gross-migration cell')
            ins[sex][age] = _gross_sum((ins[sex][age], inc))
            outs[sex][age] = _gross_sum((outs[sex][age], out))
            incoming.append(inc)
            outgoing.append(out)
    # Also guard cross-cell overflow and cumulative ledger overflow atomically.
    for values in (proposed, ins, outs):
        _gross_sum(v for sex in SEXES for v in values[sex])
    totals = _gross_sum(incoming), _gross_sum(outgoing)
    for sex in SEXES:
        masses[sex][:] = proposed[sex]
        incoming_ledger[sex][:] = ins[sex]
        outgoing_ledger[sex][:] = outs[sex]
    return totals


def _apply_migration_half_step(masses, migration, k, applied_age_sex, step, phase):
    """Apply the supplied net flow at one boundary, rejecting infeasible exits.

    Arrivals use equal subannual midpoint masses inside each single-year bin.
    Exits remove proportional shares of the *actual* within-bin stock, not an
    invented uniform cohort. All bin feasibility checks precede mutation.
    The 100+ category retains the existing memoryless-tail approximation.
    """
    half_flow = migration.annual_persons / (2*k)
    allocations = []
    for sex in SEXES:
        for age, weight in enumerate(migration.age_sex_weights[sex]):
            amount = half_flow*weight
            if amount == 0.: continue
            lo, hi = (age*k, (age+1)*k) if age < 100 else (100*k, 100*k+1)
            available = math.fsum(masses[sex][lo:hi])
            if amount < 0. and -amount > available:
                raise ValueError(f'infeasible negative net migration at substep {step+1} {phase}: '
                    f'{sex} age {age}, requested {-amount} persons, available {available}')
            if amount > 0.: _finite(available+amount, 'post-migration population')
            allocations.append((sex, age, lo, hi, amount, available))
    for sex, age, lo, hi, amount, available in allocations:
        if amount > 0.:
            increment = amount/(hi-lo)
            for i in range(lo, hi): masses[sex][i] += increment
        else:
            # Feasibility was checked; never clip a deficit or redistribute it
            # into another age/source-sex stratum to make the run succeed.
            remaining_fraction = (available+amount)/available
            for i in range(lo, hi): masses[sex][i] *= remaining_fraction
        applied_age_sex[sex][age] += amount
    return math.fsum(item[4] for item in allocations)


def load_profile(path, year=2024):
    """Read an explicit data directory or serialized (possibly fitted) profile.

    Directory mode verifies manifest byte hashes before reading normalized tables.
    No download or inference of initial counts from life-table radix occurs.
    """
    path = Path(path)
    if path.is_file():
        data = json.loads(path.read_text())
        if not isinstance(data, dict): raise ValueError('profile JSON must be an object')
        seal = data.pop('payload_sha256', None)
        if seal is not None and seal != _payload_hash(data): raise ValueError('profile payload checksum mismatch')
        if data.pop('schema', None) != PROFILE_SCHEMA: raise ValueError('unknown profile schema')
        allowed = {'population','annual_qx','terminal_ex','fertility_per_female_year','fertility_age_starts','year','provenance','fertility_parameters'}
        if set(data)-allowed: raise ValueError('unknown profile fields')
        profile = DemographyProfile(**data)
        object.__setattr__(profile, '_verification', dict(
            source_status='source_asserted_not_reverified' if profile.provenance.get('source_manifest') else 'supplied_unverified',
            payload_integrity='checksum_verified' if seal is not None else 'unsealed',
            authenticity='not established; payload checksum is not source authentication'))
        return profile
    manifest = json.loads(_contained_file(path,'source_manifest.json').read_text())
    normalized_names = [item['filename'] for item in manifest['normalized']]
    if len(set(normalized_names)) != len(normalized_names) or not {'population_age_sex.csv','mortality_age_sex.csv','fertility_rates.csv'} <= set(normalized_names):
        raise ValueError('required normalized tables must be uniquely manifest-covered')
    for item in manifest['sources'] + manifest['normalized']:
        raw = _contained_file(path,item['filename']).read_bytes()
        if len(raw) != item['bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise ValueError('source hash mismatch: ' + item['filename'])
    def rows(name):
        with _contained_file(path,name).open(newline='') as f:
            return [r for r in csv.DictReader(f) if int(r['year']) == year]
    pop, mortality, fertility = rows('population_age_sex.csv'), rows('mortality_age_sex.csv'), rows('fertility_rates.csv')
    population, qx, ex = {}, {}, {}
    for sex in SEXES:
        p = sorted((r for r in pop if r['sex']==sex), key=lambda r:int(r['age_start']))
        m = sorted((r for r in mortality if r['sex']==sex), key=lambda r:int(r['age_start']))
        for records in (p,m):
            if [int(r['age_start']) for r in records] != list(range(101)):
                raise ValueError('missing or duplicate population/mortality ages')
            if any(int(r['age_end']) != int(r['age_start'])+1 or r['open_ended']!='False' for r in records[:-1]) or records[-1]['age_end'] or records[-1]['open_ended']!='True':
                raise ValueError('invalid exclusive population/mortality intervals')
        population[sex] = tuple(float(r['population']) for r in p)
        qx[sex] = tuple(float(r['qx']) for r in m)
        ex[sex] = float(m[-1]['ex'])
    fertility.sort(key=lambda r:int(r['age_start']))
    if [int(r['age_start']) for r in fertility] != list(range(10,50,5)) or any(int(r['age_end'])!=int(r['age_start'])+4 for r in fertility):
        raise ValueError('invalid inclusive fertility reporting bins')
    profile = DemographyProfile(population, qx, ex, tuple(float(r['births_per_1000_females'])/1000 for r in fertility),
                             year=year, provenance=dict(source_manifest=manifest, population_reference_date=f'{year}-07-01',
                             rate_status='observed aggregate period rates, not fitted mechanisms'))
    object.__setattr__(profile, '_verification', dict(source_status='original_bytes_verified_against_manifest',
        payload_integrity='not_serialized', authenticity='manifest provenance asserted; hashes check consistency, not authenticity'))
    return profile


def annual_q_to_hazard(q):
    _finite(q, 'closed annual death probability', upper=1-1e-15)
    return -math.log1p(-q)


def survival_and_exposure(n, hazard, years):
    """Exact constant-force survivors and person-years for starting mass n."""
    for value,name in ((n,'mass'),(hazard,'hazard'),(years,'years')): _finite(value,name)
    loss_fraction = -math.expm1(-hazard*years)
    return n*(1-loss_fraction), n*years if hazard == 0 else n*loss_fraction/hazard


def project_months(profile, months=12, config=None, *, migration=None, gross_migration=None, gross_migration_schedule=None):
    """Project expected counts, with no stochastic or sampling-uncertainty claim.

    Uniform subannual initial age masses; births at each substep midpoint.
    The 45+ numerator is assigned to its 45..49 denominator reporting bin as
    a declared aggregate proxy, never claimed to be an individual mother hazard.
    Optional net international migration is a constant signed persons/year
    forcing, split half before and half after each demographic substep. Only
    mass actually present receives fertility/mortality exposure. Migration
    source periods need not match the profile; application is a scenario, not
    a matched-period demographic reconstruction or immigration calibration.
    """
    if not isinstance(profile, DemographyProfile): raise ValueError('DemographyProfile required')
    profile._validate_unchanged()
    config = config or DemographyConfig(start_date=f'{profile.year}-07-01')
    if not isinstance(config, DemographyConfig): raise ValueError('DemographyConfig required')
    if config.start_date != f'{profile.year}-07-01':
        raise ValueError('initial counts require July 1 reference date in profile year')
    if type(months) is not int or not 0 <= months <= 1200: raise ValueError('months must be integer in [0,1200]')
    if sum(value is not None for value in (migration, gross_migration, gross_migration_schedule)) > 1:
        raise ValueError('net, fixed gross and scheduled gross migration inputs are mutually exclusive')
    if gross_migration_schedule is not None:
        if not isinstance(gross_migration_schedule, GrossMigrationSchedule):
            raise ValueError('GrossMigrationSchedule required')
        gross_migration_schedule._validate_unchanged()
        if gross_migration_schedule.start_date != config.start_date:
            raise ValueError('schedule start_date must match projection start')
        if len(gross_migration_schedule.flows) != months:
            raise ValueError('schedule must contain exactly one flow for every projection month')
    has_gross = gross_migration is not None or gross_migration_schedule is not None
    if gross_migration is not None:
        if not isinstance(gross_migration, GrossInternationalMigration):
            raise ValueError('GrossInternationalMigration required')
        gross_migration._validate_unchanged()
        for values in (gross_migration.annual_incoming, gross_migration.annual_outgoing):
            _finite(_gross_sum(v for sex in SEXES for v in values[sex])*(months/12), 'scenario gross migration')
    if migration is not None:
        if not isinstance(migration, NetInternationalMigration):
            raise ValueError('NetInternationalMigration required')
        migration._validate_unchanged()
        _finite(migration.annual_persons*(months/12), 'scenario net migration', lower=-math.inf)
    k = config.steps_per_year
    dt = 1/k
    # Bin i represents [i/k,(i+1)/k), plus an open, memoryless 100+ bin.
    masses = {s:[n/k for n in profile.population[s][:-1] for _ in range(k)]+[profile.population[s][-1]] for s in SEXES}
    initial = sum(sum(v) for v in masses.values())
    _finite(initial, 'total population')
    hazards = {s:[annual_q_to_hazard(q) for q in profile.annual_qx[s][:-1]]+[1/profile.terminal_ex[s]] for s in SEXES}
    exposures = {s:[0.]*101 for s in SEXES}
    deaths_age = {s:[0.]*101 for s in SEXES}
    births_bin = [0.]*8
    total_births = total_deaths = 0.
    total_migration = 0.
    migration_age_sex = {s:[0.]*101 for s in SEXES}
    incoming_age_sex = {s:[0.]*101 for s in SEXES}
    outgoing_age_sex = {s:[0.]*101 for s in SEXES}
    total_incoming = total_outgoing = 0.
    history = []
    for step in range(months*k//12):
        active_gross = (gross_migration_schedule.flows[step//(k//12)]
                        if gross_migration_schedule is not None else gross_migration)
        if migration is not None and migration.annual_persons != 0.:
            total_migration += _apply_migration_half_step(masses, migration, k, migration_age_sex, step, 'start')
        if active_gross is not None:
            inc, out = _apply_gross_migration_half_step(masses, active_gross, k, incoming_age_sex, outgoing_age_sex, step, 'start')
            total_incoming = _gross_sum(v for sex in SEXES for v in incoming_age_sex[sex])
            total_outgoing = _gross_sum(v for sex in SEXES for v in outgoing_age_sex[sex])
        next_mass = {s:[0.]*(100*k+1) for s in SEXES}
        step_births = step_deaths = 0.
        for sex in SEXES:
            for i,n in enumerate(masses[sex]):
                age = min(i//k,100)
                # Midpoint quadrature of the assumed uniform initial ages:
                # the oldest subcohort crosses its birthday halfway through
                # this step. Split hazards AND fertility/exposure at that time.
                segments = [(age,dt)]
                if age < 100 and i % k == k-1:
                    segments = [(age,dt/2),(age+1,dt/2)]
                survivors = n
                elapsed = 0.
                for segment_age, duration in segments:
                    before = survivors
                    survivors, exposure = survival_and_exposure(before, hazards[sex][segment_age], duration)
                    deaths = before-survivors
                    exposures[sex][segment_age] += exposure
                    deaths_age[sex][segment_age] += deaths
                    step_deaths += deaths
                    if sex == 'female' and 10 <= segment_age < 50:
                        b = (segment_age-10)//5
                        intensity = profile.fertility_per_female_year[b]
                        if profile.fertility_parameters is not None and 15 <= segment_age < 45:
                            from .demographic_calibration import fertility_rate
                            age_midpoint = (i+.5)/k + elapsed + duration/2
                            intensity = fertility_rate(age_midpoint, profile.fertility_parameters)
                        births = exposure*intensity
                        births_bin[b] += births
                        step_births += births
                    elapsed += duration
                next_mass[sex][min(i+1,100*k)] += survivors
        for sex, fraction in (('female',config.newborn_female_fraction),('male',1-config.newborn_female_fraction)):
            newborns = step_births*fraction
            survivors, exposure = survival_and_exposure(newborns,hazards[sex][0],dt/2)
            next_mass[sex][0] += survivors
            exposures[sex][0] += exposure
            deaths = newborns-survivors
            deaths_age[sex][0] += deaths
            step_deaths += deaths
        masses = next_mass
        if migration is not None and migration.annual_persons != 0.:
            total_migration += _apply_migration_half_step(masses, migration, k, migration_age_sex, step, 'end')
        if active_gross is not None:
            inc, out = _apply_gross_migration_half_step(masses, active_gross, k, incoming_age_sex, outgoing_age_sex, step, 'end')
            total_incoming = _gross_sum(v for sex in SEXES for v in incoming_age_sex[sex])
            total_outgoing = _gross_sum(v for sex in SEXES for v in outgoing_age_sex[sex])
        total_births += step_births
        total_deaths += step_deaths
        if (step+1) % (k//12) == 0:
            population = sum(sum(v) for v in masses.values())
            if migration is not None or has_gross: _finite(population, 'post-migration total population')
            history.append(dict(month=(step+1)*12//k,population=population,births_cumulative=total_births,
                                deaths_cumulative=total_deaths,stock_balance_residual=population-initial-total_births+total_deaths))
            if migration is not None:
                history[-1]['net_migration_cumulative'] = total_migration
                history[-1]['stock_balance_residual'] -= total_migration
            if has_gross:
                history[-1].update(incoming_migration_cumulative=total_incoming,
                    outgoing_migration_cumulative=total_outgoing,
                    net_migration_cumulative=total_incoming-total_outgoing,
                    incoming_migration_age_sex=deepcopy(incoming_age_sex),
                    outgoing_migration_age_sex=deepcopy(outgoing_age_sex),
                    net_migration_age_sex={s:[a-b for a,b in zip(incoming_age_sex[s], outgoing_age_sex[s])] for s in SEXES})
                history[-1]['stock_balance_residual'] -= total_incoming-total_outgoing
                if gross_migration_schedule is not None:
                    history[-1]['gross_migration_schedule_month'] = (step+1)*12//k
                    history[-1]['gross_migration_inputs'] = active_gross.to_dict()
    final = {s:[sum(masses[s][a*k:(a+1)*k]) for a in range(100)]+[masses[s][-1]] for s in SEXES}
    final_total = sum(sum(v) for v in final.values())
    fit_metadata = profile.provenance.get('fertility_calibration')
    fit_claim = (profile.fertility_parameters is not None and isinstance(fit_metadata, dict)
                 and type(fit_metadata.get('train_year')) is int
                 and all(isinstance(fit_metadata.get(key), str) and fit_metadata[key].strip()
                         for key in ('artifact', 'artifact_sha256', 'objective', 'observation_operator')))
    supplied_coefficients = (['continuous-age fertility coefficients supplied without an estimation provenance claim']
                            if profile.fertility_parameters is not None and not fit_claim else [])
    report = dict(schema='institutional-lab/empirical-demography-projection/v1',
        start_date=config.start_date, months=months, steps_per_year=k, initial_population=initial,
        final_population=final_total, births=total_births, deaths=total_deaths,
        stock_balance_residual=final_total-initial-total_births+total_deaths,
        population_age_sex=final, person_years_age_sex=exposures, deaths_age_sex=deaths_age,
        births_by_reporting_age_bin={f'{a}-{a+4}':births_bin[b] for b,a in enumerate(profile.fertility_age_starts)},
        monthly_history=history, provenance=deepcopy(profile.provenance),
        verification=deepcopy(profile._verification),
        applied_fertility_parameters=deepcopy(profile.fertility_parameters),
        evidence=dict(observed=['source-declared Census agency population estimates by age/source sex (not exact census enumeration)', 'source-declared derived period life-table qx and e100 (not observed cohort survival)', 'source-declared vital-statistics live-birth rates using estimated female population denominators']
                if profile._verification['source_status']=='original_bytes_verified_against_manifest' else [],
            supplied=(['population counts, mortality and fertility inputs; source assertions not independently reverified']
                if profile._verification['source_status']!='original_bytes_verified_against_manifest' else []) + supplied_coefficients,
            estimated=['provenance-asserted fitted continuous-age fertility parameters; estimation not independently verified at runtime'] if fit_claim else [],
            calculated=['deterministic expected cohort projection; fractional counts, no Monte Carlo uncertainty'],
            assumed=['closed population: no immigration/emigration', 'fixed period rates throughout projection',
                     'months are equal one-twelfth-year intervals, not unequal Gregorian month lengths',
                     'uniform initial within-year ages approximated by equal-mass subannual midpoint cohorts',
                     'constant force within closed age intervals, including age zero',
                     '100+ exponential tail with mean e100; terminal qx=1 is NOT annual mortality',
                     'midpoint births within substeps and subannual age-bin approximation',
                     '45+ births assigned to 45-49 exposure reporting bin as aggregate proxy; no individual mother age attribution',
                     'fertility outside reporting denominators 10-49 not separately modeled',config.newborn_sex_basis]),
        limits=['Empirically anchored demographic component, not a validated human society ABM',
                'Birth count intensity, not conception, delivery or per-pair probability',
                'Source sex categories are denominators, not gender, partnership or individual gestational capacity',
                'No mating, child marriage, genome, ethnicity, food, starvation, cash or institutional causal channels',
                'Matching input rates is implementation fidelity, not independent predictive validation'])
    if migration is not None:
        requested = migration.annual_persons*(months/12)
        from datetime import date
        start = date.fromisoformat(config.start_date)
        end_index = start.year*12+start.month-1+months
        projection_end = date(end_index//12, end_index % 12+1, 1).isoformat()
        observation_interval = None
        temporal_status = 'source_observation_window_unspecified'
        if 'observation_start_date' in migration.provenance:
            observation_interval = dict(start_date=migration.provenance['observation_start_date'],
                end_date=migration.provenance['observation_end_date'])
            temporal_status = ('historical_migration_rate_reused_outside_observed_window'
                if config.start_date < observation_interval['start_date'] or projection_end > observation_interval['end_date']
                else 'projection_within_supplied_migration_observation_window_not_independent_validation')
        report.update(net_migration=total_migration, net_migration_age_sex=migration_age_sex,
            stock_balance_residual=report['stock_balance_residual']-total_migration,
            stock_balance=dict(identity='initial + births - deaths + net_migration = final',
                initial=initial, births=total_births, deaths=total_deaths,
                net_migration=total_migration, final=final_total),
            migration=dict(inputs=migration.to_dict(), requested_net_migration=requested,
                applied_net_migration=total_migration,
                applied_minus_requested=total_migration-requested,
                supplied_weight_sum=math.fsum(w for s in SEXES for w in migration.age_sex_weights[s]),
                source_status='supplied_source_assertion_not_independently_reverified',
                source_observation_interval=observation_interval,
                projection_interval=dict(start_date=config.start_date, end_date=projection_end),
                temporal_status=temporal_status,
                allocation_status='supplied_age_source_sex_allocation_assumption_not_empirically_verified',
                timing='half the substep net flow at start, half at end; fixed annual persons/year',
                within_age_arrival_allocation='uniform subannual midpoint masses; 100+ open tail',
                within_age_departure_allocation='proportional to actual within-bin stock; infeasible exits raise, never clip',
                exposure='actual resident mass only; start-half receives full step exposure, end-half receives none in that step',
                census_residual='not included in net migration; no residual balancing adjustment applied'))
        report['evidence']['assumed'][0] = 'open population with supplied fixed net international migration scenario forcing'
        report['evidence']['assumed'] += [
            'supplied migration age/source-sex allocation and within-age timing, not an empirically calibrated migration profile',
            'migration source reference period may differ from applied population and mortality/fertility periods']
        report['evidence']['supplied'] += ['signed annual net international migration persons and explicit age/source-sex allocation with source assertions']
        report['limits'] += [
            'Net international migration is not gross foreign arrivals, emigration propensity, or domestic moves; no behavioral mechanism identified',
            'A single signed total and nonnegative allocation cannot represent mixed-sign age/source-sex net flows',
            'Census residual component is separate and is not added to net migration or used to force population agreement',
            'Migration allocation is supplied scenario forcing, not a claim of matched-period projection or empirical age-profile identification']
    if has_gross:
        if gross_migration_schedule is not None:
            requested_incoming = _gross_sum(v/12 for flow in gross_migration_schedule.flows for sex in SEXES for v in flow.annual_incoming[sex])
            requested_outgoing = _gross_sum(v/12 for flow in gross_migration_schedule.flows for sex in SEXES for v in flow.annual_outgoing[sex])
        else:
            requested_incoming = _gross_sum(v for sex in SEXES for v in gross_migration.annual_incoming[sex])*(months/12)
            requested_outgoing = _gross_sum(v for sex in SEXES for v in gross_migration.annual_outgoing[sex])*(months/12)
        report.update(incoming_migration=total_incoming, outgoing_migration=total_outgoing,
            net_migration=total_incoming-total_outgoing,
            incoming_migration_age_sex=incoming_age_sex, outgoing_migration_age_sex=outgoing_age_sex,
            net_migration_age_sex={s:[a-b for a,b in zip(incoming_age_sex[s], outgoing_age_sex[s])] for s in SEXES},
            stock_balance_residual=report['stock_balance_residual']-total_incoming+total_outgoing,
            stock_balance=dict(identity='initial + births - deaths + incoming - outgoing = final',
                initial=initial, births=total_births, deaths=total_deaths, incoming=total_incoming,
                outgoing=total_outgoing, final=final_total),
            gross_migration=dict(inputs=(gross_migration_schedule.to_dict() if gross_migration_schedule is not None else gross_migration.to_dict()),
                source_status='supplied_scenario_assertion_not_independently_verified',
                timing='annual persons / (2 * steps_per_year) at each start/end boundary; departures before arrivals',
                requested_incoming=requested_incoming,
                requested_outgoing=requested_outgoing,
                incoming_applied_minus_requested=total_incoming-requested_incoming,
                outgoing_applied_minus_requested=total_outgoing-requested_outgoing,
                incoming_allocation='uniform within single-year age; 100+ memoryless tail',
                outgoing_allocation='proportional to actual within-age stock; all-cell feasibility preflight',
                exposure='start-half resident mass receives exposure; end-half arrivals receive none in that substep'))
        report['evidence']['assumed'][0] = 'open population with explicit gross international migration scenario forcing'
        report['evidence']['supplied'] += ['separate nonnegative annual incoming/outgoing persons by age/source sex and provenance assertions']
        report['limits'] += ['Gross flows and their allocation are explicit scenario assumptions, not inferred from Census net migration or ACS',
            'No observed gross migration calibration, migration propensity, political motive or causal mechanism is identified',
            'Fixed gross annual flows may be applied outside their source reference period; no matched-period reconstruction claimed']
    if gross_migration_schedule is not None:
        report['limits'] = [
            'Per-month supplied annualized gross flows may be applied outside their source reference periods; no matched-period reconstruction claimed'
            if item.startswith('Fixed gross annual flows may') else item for item in report['limits']]
        report['gross_migration']['schedule_status'] = 'explicit annualized monthly scenario sequence; no repeat, truncation or interpolation'
        report['evidence']['assumed'] += ['scheduled migration months are equal 1/12-year intervals, not Gregorian day lengths']
        report['limits'] += ['Monthly gross migration schedules are explicit assumptions, not an observed time-varying calibration']
    return report
