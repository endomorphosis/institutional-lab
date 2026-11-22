"""Explicit application persistence layered on the finite boundary ledger."""
from dataclasses import dataclass

from .boundary_mobility import OUTSIDE, Window, advance, quantity


@dataclass(frozen=True)
class Application:
    person: str
    destination: str
    last_window: int
    minimum_offer: int


@dataclass(frozen=True)
class Queue:
    completed_windows: int = 0
    pending: tuple[Application, ...] = ()


def advance_waitlist(world, capacities, queue, offers, *,
                     exits=(), submitted=(), moving_cost=1, reuse_vacancies=True):
    """Return next world, next queue, crossings and ordered queue decisions.

    Old capacity-blocked applications keep priority over new applications.
    Withdrawals and unaffordable attempts clear priority. Offers are scores,
    not liquid balances or transfers.
    """
    if (not quantity(queue.completed_windows) or set(offers) != set(capacities)
            or any(type(v) is not int for v in offers.values())):
        raise ValueError("Need an integer offer per jurisdiction and a valid queue clock")
    t = queue.completed_windows+1
    population = {p.id:p.site for p in world.people}
    pending = (*queue.pending, *submitted)
    ids = set()
    willing = []
    outcomes = {}
    for app in pending:
        if (type(app) is not Application or type(app.person) is not str or not app.person
                or type(app.destination) is not str or app.destination not in capacities
                or app.person in ids or population.get(app.person) != OUTSIDE
                or not quantity(app.last_window) or app.last_window < t
                or type(app.minimum_offer) is not int):
            raise ValueError("Invalid, duplicated or expired application")
        ids.add(app.person)
        if offers[app.destination] >= app.minimum_offer:
            willing.append((app.person,app.destination))
        else:
            outcomes[app.person] = "withdrawn_offer"
    new_world, moves = advance(world, capacities, Window(tuple(exits), tuple(willing)),
                               moving_cost=moving_cost, reuse_vacancies=reuse_vacancies)
    outcomes.update((m["id"],m["result"]) for m in moves if m["origin"] == OUTSIDE)
    still_pending = []
    for a in pending:
        if outcomes[a.person] == "capacity":
            if a.last_window > t:
                still_pending.append(a)
                outcomes[a.person] = "waiting"
            else:
                outcomes[a.person] = "deadline"
    return new_world, Queue(t,tuple(still_pending)), moves, outcomes
