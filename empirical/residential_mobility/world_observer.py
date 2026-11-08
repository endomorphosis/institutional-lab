"""Opt-in observations of actual integrated-world rosters with explicit metadata.

This records a caller's calendar/geography assumptions, never supplies them or
changes simulation behavior. Abstract model ages are intentionally not read.
"""
from dataclasses import dataclass
from datetime import date
from .observe import Residence, Resident, Snapshot, _validate_history
from institutional_lab.integrated_society import IntegratedSocietyWorld


@dataclass(frozen=True)
class Placement:
    society: int
    residence: Residence

    def __post_init__(self):
        if type(self.society) is not int or not 0 <= self.society < 3:
            raise ValueError('society must be 0, 1 or 2')
        if not isinstance(self.residence, Residence):
            raise ValueError('Residence required')


class WorldObserver:
    """Record snapshots, requiring complete, contemporaneous living placements.

    One observer belongs to one world. Failed captures leave history unchanged.
    Only household coverage is claimed: this engine has no group-quarters model.
    Calendar dates and birth dates are scenario assumptions, not fitted facts.
    """
    def __init__(self, world, *, namespace):
        if not isinstance(world, IntegratedSocietyWorld):
            raise ValueError('IntegratedSocietyWorld required')
        if not isinstance(namespace, str) or not namespace.strip():
            raise ValueError('nonempty replicate namespace required')
        self._world = world
        self._namespace = namespace
        self._history = []

    @property
    def captures(self):
        return tuple(self._history)

    def capture(self, observed_on, *, birth_dates, placements):
        world = self._world
        if world._integrated_in_step:
            raise ValueError('capture only between completed ticks')
        if not world._observation_step_complete:
            raise ValueError('current tick has no successful final audit')
        if type(observed_on) is not date:
            raise ValueError('explicit calendar date required')
        if self._history:
            tick, previous = self._history[-1]
            if world.tick <= tick or observed_on <= previous.observed_on:
                raise ValueError('tick and calendar date must both advance')
        living = {pid: p for pid, p in world.people.items() if p.alive}
        for mapping in (birth_dates, placements):
            if not isinstance(mapping, dict) or any(type(k) is not int for k in mapping):
                raise ValueError('integer person-keyed metadata dictionaries required')
            if set(mapping) != set(living):
                raise ValueError('metadata must cover exactly current living people')
        records = []
        for pid, person in sorted(living.items()):
            placement = placements[pid]
            if not isinstance(placement, Placement) or placement.society != person.society:
                raise ValueError('placement must match current society after migration')
            # Unknown birthday/geography remains unresolved in the downstream observer.
            records.append(Resident(f'{self._namespace}:{pid}', birth_dates[pid],
                                    placement.residence))
        snapshot = Snapshot(observed_on, tuple(records), coverage='households_only')
        _validate_history([s for _, s in self._history] + [snapshot])
        self._history.append((world.tick, snapshot))
        return snapshot
