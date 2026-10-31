"""Uncalibrated, reduced demographic and institutional inheritance models.

One tick is an abstract life-course interval, NOT a human year/month. Genotype
bits are neutral inherited markers, never ancestry/competence or political traits.
Allocation inputs must come from the physical engine's food/time accounting:
this subsystem validates a supplied budget but cannot prove it was consumed there.
It creates individuals, never food, minerals, energy, housing, or labor capacity.
Full kin selection, strategic mating, migration and evolutionary stability remain
unimplemented. Template names are parameter examples, not faithful regime models.
"""
from copy import deepcopy
from dataclasses import dataclass, field, replace
from random import Random
from typing import Mapping


def _nat(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


from .institutions import InstitutionalGenome


# Deliberately no efficiency, fertility or welfare bonuses attached to labels.
TEMPLATES = {
    "monarchic": InstitutionalGenome(authority="single executive", succession="designated heir", allocation="contract"),
    "democratic": InstitutionalGenome(authority="elected executive", succession="resident vote", allocation="resident vote"),
    "technocratic": InstitutionalGenome(authority="delegated executive", succession="competence procedure", allocation="rule"),
    "anarchic": InstitutionalGenome(authority="distributed", succession="voluntary replacement", allocation="contract"),
}


@dataclass
class InstitutionLineage:
    lineage_id: str
    genome: InstitutionalGenome
    parent_lineage: str | None = None
    persistence_ticks: int = 0
    replications: int = 0

    def replicate(self, new_id: str, seed: int, mutation_probability: float = 0.0):
        """Cultural/institutional replication, independent of biological markers."""
        if not 0 <= mutation_probability <= 1:
            raise ValueError("mutation_probability must be in [0,1]")
        if not new_id or new_id == self.lineage_id:
            raise ValueError("new lineage needs a distinct nonempty id")
        rng = Random(seed)
        genome = self.genome
        if rng.random() < mutation_probability:
            genome = replace(genome, exit_cost=genome.exit_cost + 1)
        self.replications += 1
        return InstitutionLineage(new_id, genome, self.lineage_id)

    def advance(self):
        self.persistence_ticks += 1


def succession(world, site: str, owner: str, selected_controller: str,
               eligible: tuple[str, ...]):
    """Perfect-command variant: selection is honored, assets are not reset.

    Selection procedure, coalition support and eligibility are supplied externally.
    This does not implement or validate the politics of any template.
    """
    if selected_controller not in eligible:
        raise ValueError("controller is not eligible")
    before = deepcopy(world.sites)
    world.change_control(site, owner, selected_controller)
    if world.sites != before:
        raise RuntimeError("succession changed physical inventories")


@dataclass(frozen=True)
class DemographyConfig:
    maturity: int = 18
    gestation: int = 3
    maximum_age: int = 80
    conception_probability: float = 0.25
    marker_mutation_probability: float = 0.01
    max_health: int = 3

    def __post_init__(self):
        for name in ("maturity", "gestation", "maximum_age", "max_health"):
            _nat(getattr(self, name), name)
            if getattr(self, name) == 0:
                raise ValueError(f"{name} must be positive")
        if self.maximum_age <= self.maturity:
            raise ValueError("maximum_age must exceed maturity")
        for name in ("conception_probability", "marker_mutation_probability"):
            if not 0 <= getattr(self, name) <= 1:
                raise ValueError(f"{name} must be in [0,1]")


@dataclass
class Individual:
    identifier: str
    age: int
    genotype: tuple[int, ...]
    learned_strategy: str = "unassigned"
    parents: tuple[str, ...] = ()
    health: int = 3
    alive: bool = True
    gestation_remaining: int = 0
    gestation_partner: str | None = None
    last_nutrition: int = 0
    last_care: int = 0
    economic_return: int = 0
    offspring_born: int = 0
    offspring_matured: int = 0

    def validate(self):
        if not isinstance(self.identifier, str) or not self.identifier:
            raise ValueError("individual id must be nonempty")
        for name in ("age", "health", "gestation_remaining", "last_nutrition", "last_care",
                     "offspring_born", "offspring_matured"):
            _nat(getattr(self, name), name)
        if type(self.economic_return) is not int:
            raise ValueError("economic return must use integer accounting units")
        if type(self.alive) is not bool:
            raise ValueError("alive must be boolean")
        if (not isinstance(self.parents, tuple) or len(self.parents) > 2 or
                any(not isinstance(x, str) or not x for x in self.parents) or
                len(set(self.parents)) != len(self.parents) or self.identifier in self.parents):
            raise ValueError("parents must be distinct nonempty ids, excluding self")
        if (not isinstance(self.genotype, tuple) or not self.genotype or
                any(type(x) is not int or x not in (0, 1) for x in self.genotype)):
            raise ValueError("genotype must be a nonempty tuple of binary neutral markers")


@dataclass(frozen=True)
class Allocation:
    food: int = 0
    care: int = 0
    economic_return: int = 0

    def __post_init__(self):
        _nat(self.food, "food")
        _nat(self.care, "care")
        if type(self.economic_return) is not int:
            raise ValueError("economic return must use integer accounting units")


@dataclass
class Population:
    individuals: dict[str, Individual]
    seed: int = 0
    config: DemographyConfig = field(default_factory=DemographyConfig)
    tick: int = 0
    births: int = 0
    deaths: int = 0
    _rng: Random = field(init=False, repr=False)

    def __post_init__(self):
        self._rng = Random(self.seed)
        for name in ("tick", "births", "deaths"):
            _nat(getattr(self, name), name)
        lengths = set()
        for key, person in self.individuals.items():
            person.validate()
            if key != person.identifier:
                raise ValueError("individual key/id mismatch")
            if person.health > self.config.max_health:
                raise ValueError("health exceeds maximum")
            if person.alive and (person.age >= self.config.maximum_age or person.health == 0):
                raise ValueError("live individual must have positive health and age below maximum")
            if person.gestation_remaining > self.config.gestation:
                raise ValueError("remaining gestation exceeds configured duration")
            if person.gestation_remaining and (not person.alive or person.age < self.config.maturity):
                raise ValueError("active gestator must be a live adult")
            lengths.add(len(person.genotype))
        if len(lengths) > 1:
            raise ValueError("all marker vectors must have equal length")
        for person in self.individuals.values():
            if person.gestation_remaining and (person.gestation_partner not in self.individuals or
                                               person.gestation_partner == person.identifier):
                raise ValueError("gestation requires a distinct known partner")
            if person.gestation_remaining and self.individuals[person.gestation_partner].age < self.config.maturity:
                raise ValueError("gestation partner must have reached maturity")
            if not person.gestation_remaining and person.gestation_partner is not None:
                raise ValueError("partner without active gestation")

    def step(self, allocations: Mapping[str, Allocation], food_budget: int,
             care_budget: int, conception_requests: tuple[tuple[str, str], ...] = ()):
        """Atomic tick. Only explicitly requested adult pairs attempt conception.

        First tuple member gestates; this is a role, not a sex or identity model.
        Each survivor needs 1 food unit; dependents also need 1 care unit.
        Inadequate provision reduces health by 1, adequate provision restores 1.
        Birth happens only after the configured delay and a surviving gestator.
        """
        _nat(food_budget, "food_budget")
        _nat(care_budget, "care_budget")
        if any(k not in self.individuals or not self.individuals[k].alive for k in allocations):
            raise ValueError("allocation targets unknown/dead person")
        if any(not isinstance(a, Allocation) for a in allocations.values()):
            raise ValueError("allocations must be Allocation records")
        if sum(a.food for a in allocations.values()) > food_budget:
            raise ValueError("food budget exceeded")
        if sum(a.care for a in allocations.values()) > care_budget:
            raise ValueError("care budget exceeded")
        seen = set()
        for a, b in conception_requests:
            if a == b or a not in self.individuals or b not in self.individuals or a in seen:
                raise ValueError("invalid or duplicate conception request")
            seen.add(a)
        work = deepcopy(self)
        result = work._advance(allocations, conception_requests)
        self.__dict__.update(work.__dict__)
        return result

    def _advance(self, allocations, requests):
        cfg = self.config
        newborns = []
        for pid in sorted(self.individuals):
            p = self.individuals[pid]
            if not p.alive:
                continue
            a = allocations.get(pid, Allocation())
            p.last_nutrition, p.last_care = a.food, a.care
            p.economic_return += a.economic_return
            supported = a.food >= 1 and (p.age >= cfg.maturity or a.care >= 1)
            p.health = min(cfg.max_health, p.health + 1) if supported else p.health - 1
            p.age += 1
            if p.health <= 0 or p.age >= cfg.maximum_age:
                p.alive = False
                p.health = max(p.health, 0)
                p.gestation_remaining, p.gestation_partner = 0, None
                self.deaths += 1
                continue
            if p.age == cfg.maturity:
                for parent in p.parents:
                    if parent in self.individuals:
                        self.individuals[parent].offspring_matured += 1
            if p.gestation_remaining:
                p.gestation_remaining -= 1
                if not p.gestation_remaining:
                    partner = self.individuals[p.gestation_partner]
                    markers = tuple(self._rng.choice((x, y)) ^
                                    (self._rng.random() < cfg.marker_mutation_probability)
                                    for x, y in zip(p.genotype, partner.genotype))
                    child_id = f"child:{self.seed}:{self.births}"
                    while child_id in self.individuals or any(n.identifier == child_id for n in newborns):
                        child_id += ":new"
                    newborns.append(Individual(child_id, 0, markers, "unassigned",
                                               (p.identifier, partner.identifier), cfg.max_health))
                    p.offspring_born += 1
                    partner.offspring_born += 1
                    p.gestation_partner = None
                    self.births += 1
        # Conception only after this tick's nutrition, and no implicit requests.
        for aid, bid in requests:
            a, b = self.individuals[aid], self.individuals[bid]
            if (a.alive and b.alive and a.age >= cfg.maturity and b.age >= cfg.maturity
                    and a.health == cfg.max_health and b.health == cfg.max_health
                    and a.last_nutrition >= 1 and b.last_nutrition >= 1
                    and not a.gestation_remaining
                    and self._rng.random() < cfg.conception_probability):
                a.gestation_remaining, a.gestation_partner = cfg.gestation, bid
        for p in newborns:
            self.individuals[p.identifier] = p
        self.tick += 1
        return self.metrics()

    def metrics(self):
        return {
            "tick": self.tick, "births": self.births, "deaths": self.deaths,
            "living": sum(p.alive for p in self.individuals.values()),
            "individuals": {pid: {
                "economic_return": p.economic_return,
                "offspring_born": p.offspring_born,
                "offspring_surviving": sum(c.alive and pid in c.parents for c in self.individuals.values()),
                "offspring_matured": p.offspring_matured,
            } for pid, p in self.individuals.items()},
        }
