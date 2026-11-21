"""Observe phase-specific mortality and child handovers without changing choices."""

from dataclasses import dataclass

from .observer import ExitEvidence
from .vacancy_policy import ChildPriorityWorld


@dataclass(frozen=True)
class MealDeath:
    tick: int
    group: int
    person: int
    age_limit_reached: bool
    starvation_threshold_reached: bool

    @property
    def conditions(self):
        return tuple(name for name, flagged in (
            ("maximum_age", self.age_limit_reached),
            ("starvation", self.starvation_threshold_reached)) if flagged)


@dataclass(frozen=True)
class Handover:
    opening: int
    group: int
    former: int
    successor: int | None
    end: str
    meal_death: MealDeath | None
    direct_child: bool | None
    eligible_children: tuple


class ObservedHandoverWorld(ChildPriorityWorld):
    """Extends the opt-in vacancy policy, not the default or integrated engines."""

    def _apply_executive_transitions(self, upcoming_tick):
        if upcoming_tick == 0:
            self._meal_deaths = {}
            self._handovers = []
        super()._apply_executive_transitions(upcoming_tick)
        if upcoming_tick == 0:
            return
        # Selection receipts are append-only; stop as soon as we leave this opening.
        current = {}
        for row in reversed(self._vacancy_selection):
            if row.opening != upcoming_tick:
                break
            current[row.group] = row
        for opening in self._executive_openings[-3:]:
            evidence = opening.exit_evidence()
            if evidence is None:
                continue
            child = (None if opening.current is None else
                     opening.previous in self.people[opening.current].parents)
            meal_death = (self._meal_deaths.get((opening.group, opening.previous))
                          if evidence is ExitEvidence.DEATH else None)
            self._handovers.append(Handover(opening.effective_tick, opening.group,
                                            opening.previous, opening.current, evidence.name,
                                            meal_death, child, current[opening.group].eligible_children))

    def _after_mortality(self):
        # The real post-care snapshot contains those alive immediately before
        # this meal/mortality loop; do not infer phase or cause from death alone.
        for group, pid in enumerate(self.executives):
            if pid in self._postcare and not self.people[pid].alive:
                person = self.people[pid]
                self._meal_deaths[group, pid] = MealDeath(
                    self.tick, group, pid, person.age >= self.config.maximum_age, person.hunger >= 3)
        super()._after_mortality()

    def handovers(self):
        return tuple(self._handovers)
