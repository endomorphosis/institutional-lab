"""Opt-in oldest-adult-child priority after death, not a regime model."""

from dataclasses import dataclass

from .observer import ObservedExecutiveWorld


@dataclass(frozen=True)
class Selection:
    group: int
    opening: int
    incumbent: int | None
    eligible: tuple
    eligible_children: tuple
    chosen: int | None
    used_child_priority: bool


class ChildPriorityWorld(ObservedExecutiveWorld):
    """Only change the selector after death; eligibility/authority stay unchanged."""

    def _child_priority_enabled(self):
        return True

    def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
        person = self.people.get(previous)
        children = tuple(pid for pid in candidates if previous in self.people[pid].parents
                         ) if previous is not None else ()
        applies = (self._child_priority_enabled() and person is not None and
                   not person.alive and bool(children))
        selected = (min(children, key=lambda pid: (-self.people[pid].age, pid)) if applies else
                    super()._select_executive_replacement(group, previous, candidates, upcoming_tick))
        if not hasattr(self, "_vacancy_selection"):
            self._vacancy_selection = []
        self._vacancy_selection.append(
            Selection(group, upcoming_tick, previous, candidates, children, selected, applies))
        return selected

    def vacancy_selections(self):
        return tuple(self._vacancy_selection)
