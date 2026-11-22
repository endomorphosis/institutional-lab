"""Finite, opt-in person-level open boundary; no IRS or integrated-world coupling."""
from collections import Counter
from dataclasses import dataclass

from .open_endpoint_observer import OUTSIDE


@dataclass(frozen=True)
class Person:
    id: str
    site: str
    liquid: int


@dataclass(frozen=True)
class World:
    people: tuple[Person, ...]
    spending: int = 0


@dataclass(frozen=True)
class Window:
    exit_ids: tuple[str, ...] = ()
    applications: tuple[tuple[str, str], ...] = ()


def quantity(x):
    return type(x) is int and x >= 0


def advance(world, capacities, window, *, moving_cost=1, reuse_vacancies=True):
    """Execute requested exits, then honor explicit start-of-window application order.

    Each person can move at most once and rejected applications are not queued.
    Crossing costs are debited once to a separate cumulative spending account.
    """
    if (len(capacities) != 3 or OUTSIDE in capacities
            or any(type(s) is not str or not s or not quantity(n)
                   for s, n in capacities.items())
            or not quantity(moving_cost) or type(reuse_vacancies) is not bool
            or not quantity(world.spending)):
        raise ValueError("Invalid three-site capacity or accounting parameters")
    people = {}
    for p in world.people:
        if (type(p) is not Person or type(p.id) is not str or not p.id or p.id in people
                or type(p.site) is not str or (p.site != OUTSIDE and p.site not in capacities)
                or not quantity(p.liquid)):
            raise ValueError("Invalid placement, identity or holding")
        people[p.id] = p
    stock = Counter(p.site for p in people.values())
    if any(stock[s] > n for s,n in capacities.items()):
        raise ValueError("Starting stock exceeds capacity")
    exit_ids = tuple(window.exit_ids)
    applications = tuple(window.applications)
    ids = (*exit_ids, *(i for i,_ in applications))
    if (any(type(i) is not str or i not in people for i in ids) or len(ids) != len(set(ids))
            or any(people[i].site == OUTSIDE for i in exit_ids)
            or any(people[i].site != OUTSIDE or type(s) is not str or s not in capacities for i,s in applications)):
        raise ValueError("Mobility request must use a unique opening identity and valid route")

    booked = dict(people)
    vacancies = {s: n-stock[s] for s,n in capacities.items()}
    events = []
    spending = world.spending

    def move(i, dest, accepted):
        nonlocal spending
        p = booked[i]
        if accepted:
            booked[i] = Person(i, dest, p.liquid-moving_cost)
            spending += moving_cost
        events.append(dict(id=i, origin=p.site, destination=dest,
                           result=accepted or ("unaffordable" if p.liquid < moving_cost else "capacity"),
                           cost=moving_cost if accepted else 0))

    for i in exit_ids:
        p = booked[i]
        accepted = p.liquid >= moving_cost
        move(i, OUTSIDE, "exit" if accepted else None)
        if accepted and reuse_vacancies:
            vacancies[p.site] += 1
    for i,s in applications:
        accepted = booked[i].liquid >= moving_cost and vacancies[s] > 0
        move(i, s, "admitted" if accepted else None)
        if accepted:
            vacancies[s] -= 1

    finish = World(tuple(booked.values()), spending)
    final = Counter(p.site for p in finish.people)
    if (any(final[s] > cap for s,cap in capacities.items()) or set(booked) != set(people)
            or sum(p.liquid for p in finish.people)+spending
            != sum(p.liquid for p in world.people)+world.spending):
        raise ArithmeticError("Impossible capacity, identity or liquid ledger")
    delivered = [r for r in events if r["result"] in ("exit", "admitted")]
    for s in (*capacities,OUTSIDE):
        if final[s] != stock[s]+sum((r["destination"]==s)-(r["origin"]==s) for r in delivered):
            raise ArithmeticError("Opening stock plus crossed identities does not balance")
    return finish, events
