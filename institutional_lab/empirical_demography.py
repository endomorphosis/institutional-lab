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
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not lower <= value <= upper:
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


def project_months(profile, months=12, config=None):
    """Project expected counts, with no stochastic or sampling-uncertainty claim.

    Uniform subannual initial age masses; births at each substep midpoint.
    The 45+ numerator is assigned to its 45..49 denominator reporting bin as
    a declared aggregate proxy, never claimed to be an individual mother hazard.
    """
    if not isinstance(profile, DemographyProfile): raise ValueError('DemographyProfile required')
    profile._validate_unchanged()
    config = config or DemographyConfig(start_date=f'{profile.year}-07-01')
    if not isinstance(config, DemographyConfig): raise ValueError('DemographyConfig required')
    if config.start_date != f'{profile.year}-07-01':
        raise ValueError('initial counts require July 1 reference date in profile year')
    if type(months) is not int or not 0 <= months <= 1200: raise ValueError('months must be integer in [0,1200]')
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
    history = []
    for step in range(months*k//12):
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
        total_births += step_births
        total_deaths += step_deaths
        if (step+1) % (k//12) == 0:
            population = sum(sum(v) for v in masses.values())
            history.append(dict(month=(step+1)*12//k,population=population,births_cumulative=total_births,
                                deaths_cumulative=total_deaths,stock_balance_residual=population-initial-total_births+total_deaths))
    final = {s:[sum(masses[s][a*k:(a+1)*k]) for a in range(100)]+[masses[s][-1]] for s in SEXES}
    final_total = sum(sum(v) for v in final.values())
    fit_metadata = profile.provenance.get('fertility_calibration')
    fit_claim = (profile.fertility_parameters is not None and isinstance(fit_metadata, dict)
                 and type(fit_metadata.get('train_year')) is int
                 and all(isinstance(fit_metadata.get(key), str) and fit_metadata[key].strip()
                         for key in ('artifact', 'artifact_sha256', 'objective', 'observation_operator')))
    supplied_coefficients = (['continuous-age fertility coefficients supplied without an estimation provenance claim']
                            if profile.fertility_parameters is not None and not fit_claim else [])
    return dict(schema='institutional-lab/empirical-demography-projection/v1',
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
