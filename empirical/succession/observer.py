"""Passive observer of effective executives in the neutral mechanism engine only."""

from dataclasses import dataclass
from enum import Enum

from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld

from .deposition import RecordedEnd, Reign


class ExitEvidence(Enum):
    FUNDED_REMOVAL = "named, present, living incumbent lost control on due removal"
    DEATH = "incumbent already dead at opening; cause not inferred"
    DEPARTURE = "incumbent already outside jurisdiction at opening; motive not inferred"
    UNCLASSIFIED = "control ended but none of the supported reasons was established"
    RIGHT_CENSORED = "follow-up stopped without an observed end"


@dataclass(frozen=True)
class Opening:
    effective_tick: int
    group: int
    previous: int | None
    current: int | None
    previous_alive: bool | None
    previous_group: int | None
    due_target: int | None

    @property
    def boundary(self):
        # Preserve opening vs settlement ordering; these are phase indices,
        # not physical elapsed time. Tick zero is the initialization boundary.
        return 0 if self.effective_tick == 0 else 2 * self.effective_tick - 1

    def exit_evidence(self):
        if self.previous is None or self.previous == self.current:
            return None
        if self.previous_alive is False:
            return ExitEvidence.DEATH
        if (self.previous_alive is True and self.previous_group is not None and
                self.previous_group != self.group):
            return ExitEvidence.DEPARTURE
        if (self.previous_alive is True and self.previous_group == self.group and
                self.previous == self.due_target):
            return ExitEvidence.FUNDED_REMOVAL
        return ExitEvidence.UNCLASSIFIED


@dataclass(frozen=True)
class ControlSpell:
    group: int
    executive: int
    opened: int
    stopped: int
    evidence: ExitEvidence

    def candidate(self):
        """Bridge only to the explicitly named *simulated* removal outcome."""
        if self.stopped == self.opened:
            return None  # retains ledger record, but zero exposure cannot form a Reign
        if self.evidence is ExitEvidence.UNCLASSIFIED:
            raise ValueError("unsupported terminal evidence; do not silently censor or classify")
        return Reign(self.stopped - self.opened, {
            ExitEvidence.FUNDED_REMOVAL: RecordedEnd.DEPOSITION,
            ExitEvidence.DEATH: RecordedEnd.NON_DEPOSITION,
            ExitEvidence.DEPARTURE: RecordedEnd.NON_DEPOSITION,
            ExitEvidence.RIGHT_CENSORED: RecordedEnd.RIGHT_CENSORED,
        }[self.evidence])


class ObservedExecutiveWorld(InstitutionalMechanismWorld):
    """Opt-in; records facts before the original method overwrites the incumbent."""

    def _apply_executive_transitions(self, upcoming_tick):
        before = []
        for gi, previous in enumerate(self.executives):
            person = self.people.get(previous)
            pending = self.pending_removals.get(gi)
            due_target = (pending["pid"] if pending and
                          pending["effective_tick"] <= upcoming_tick else None)
            before.append((previous, person.alive if person else None,
                           person.group if person else None, due_target))
        super()._apply_executive_transitions(upcoming_tick)
        if upcoming_tick == 0:
            self._executive_openings = []
        self._executive_openings.extend(
            Opening(upcoming_tick, gi, previous, self.executives[gi], alive, home, due)
            for gi, (previous, alive, home, due) in enumerate(before)
        )

    def executive_openings(self):
        return tuple(self._executive_openings)

    def executive_control_spells(self):
        return control_spells(self.executive_openings(), completed_steps=self.tick)


def control_spells(openings, *, completed_steps):
    """Require every opening for the three sites, including no-op/empty openings."""
    if type(completed_steps) is not int or completed_steps < 0:
        raise ValueError("completed_steps must be a nonnegative integer")
    openings = tuple(openings)
    expected = [(tick, gi) for tick in range(completed_steps + 1) for gi in range(3)]
    if (not all(isinstance(row, Opening) for row in openings) or
            [(row.effective_tick, row.group) for row in openings] != expected):
        raise ValueError("complete ordered opening grid through last executed step required")
    active = [None] * 3
    records = []
    for row in openings:
        gi = row.group
        previous = active[gi]
        if row.previous != (None if previous is None else previous[0]):
            raise ValueError("control continuity mismatch")
        if row.previous == row.current:
            continue
        if previous is not None:
            records.append(ControlSpell(gi, *previous, row.boundary, row.exit_evidence()))
        active[gi] = None if row.current is None else (row.current, row.boundary)
    records.extend(ControlSpell(gi, *state, 2 * completed_steps, ExitEvidence.RIGHT_CENSORED)
                   for gi, state in enumerate(active) if state is not None)
    return tuple(records)
