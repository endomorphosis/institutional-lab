"""Accounting-only projection for household exit and return; never mutates the engine."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Member:
    pid: int
    site: int | None             # None is outside, not a government.
    age: int
    alive: bool
    food: int
    parents: tuple[int, ...] = ()
    episode: str | None = None   # Keeps distinct emigrant households separate outside.


@dataclass(frozen=True)
class Title:
    issuer: int
    slot: int
    fraction: str
    founder: int
    beneficiary: int | None
    anchor: int


@dataclass(frozen=True)
class Ledger:
    members: tuple[Member, ...]
    offices: tuple[int | None, ...]
    titles: tuple[Title, ...]
    bonds: tuple[tuple[int, int], ...]
    localized_accounts: tuple[tuple[str, int], ...]
    maturity: int
    fee: int
    sink: int = 0
    committed: tuple[str, ...] = ()


@dataclass(frozen=True)
class Crossing:
    event: str
    members: tuple[int, ...]    # Guardian first; dependent IDs ascending.
    origin: int | None
    destination: int | None
    charges: tuple[tuple[int, int], ...]


def project(world):
    """Freeze a native three-site snapshot, including globally keyed dead records."""
    if len(world.groups) != 3:
        raise ValueError('expected three native sites')
    state = Ledger(
        members=tuple(Member(p.pid, p.group, p.age, p.alive, p.food, tuple(p.parents))
                      for p in sorted(world.people.values(), key=lambda p: p.pid)),
        offices=tuple(world.executives),
        titles=tuple(Title(b.group, s.slot_id, str(s.fraction), s.founder,
                           s.beneficiary, s.succession_anchor)
                     for b in world.claim_books for s in b.slots),
        bonds=tuple(sorted(world.pairs)),
        localized_accounts=tuple(sorted((k, v) for k, v in world._accounts().items()
                                        if not k.startswith('person:') and k != 'sink:migration')),
        maturity=world.config.maturity,
        fee=world._movement_fee(),
        sink=world.outflows['migration'],
    )
    _registry(state)
    return state


def _nat(value):
    return type(value) is int and value >= 0


def _site(value):
    return type(value) is int and 0 <= value < 3


def _registry(state):
    by_pid = {m.pid: m for m in state.members}
    if (len(by_pid) != len(state.members) or len(state.offices) != 3
            or not all(_nat(x) for x in (state.sink, state.fee, state.maturity))
            or len(set(state.committed)) != len(state.committed)
            or any(not isinstance(k, str) or not k for k in state.committed)):
        raise ValueError('invalid ledger')
    for m in state.members:
        if (not all(_nat(x) for x in (m.pid, m.age, m.food))
                or type(m.alive) is not bool
                or (m.site is None and (not m.alive or m.episode not in state.committed))
                or (m.site is not None and (not _site(m.site) or m.episode is not None))
                or any(not _nat(pid) or pid not in by_pid or pid == m.pid for pid in m.parents)):
            raise ValueError('invalid member placement or identity')
    for site, pid in enumerate(state.offices):
        if pid is not None and (not _nat(pid) or pid not in by_pid
                               or not by_pid[pid].alive or by_pid[pid].site != site):
            raise ValueError('office must have a living local holder')
    if (any(not isinstance(key, str) or not _nat(n) for key, n in state.localized_accounts)
            or len(dict(state.localized_accounts)) != len(state.localized_accounts)
            or len({(s.issuer, s.slot) for s in state.titles}) != len(state.titles)
            or any(not _site(s.issuer) or not _nat(s.slot)
                   or any(not _nat(p) or p not in by_pid for p in (s.founder, s.anchor))
                   or (s.beneficiary is not None and
                       (not _nat(s.beneficiary) or s.beneficiary not in by_pid))
                   for s in state.titles)
            or any(len(edge) != 2 or any(not _nat(p) or p not in by_pid for p in edge)
                   for edge in state.bonds)):
        raise ValueError('invalid claim or bond reference')
    return by_pid


def quote(state, *, event, members, origin, destination):
    """Quote a specified route, without implying access, capacity or willingness."""
    people = _registry(state)
    if (not isinstance(event, str) or not event or event in state.committed
            or (origin is None and not _site(destination))
            or (destination is None and not _site(origin))
            or (origin is not None and destination is not None)
            or type(members) is not tuple or not members
            or any(not _nat(p) or p not in people for p in members)
            or len(set(members)) != len(members)):
        raise ValueError('invalid boundary crossing')
    guardian = people[members[0]]
    if guardian.site != origin or not guardian.alive or guardian.age < state.maturity:
        raise ValueError('crossing requires a living adult guardian at origin')
    if origin is None:
        # Outside is a location class, not co-residence among all emigrants.
        roster = [p for p in state.members if p.episode == guardian.episode]
        kids = [p.pid for p in roster if p.pid != guardian.pid]
        if any(people[p].age >= state.maturity for p in kids):
            raise ValueError('outside episode must contain only one adult')
    else:
        adults = {p.pid for p in state.members
                  if p.site == origin and p.alive and p.age >= state.maturity}
        kids = [p.pid for p in state.members
                if p.site == origin and p.alive and p.age < state.maturity
                and min(adults.intersection(p.parents), default=None) == guardian.pid]
    if members != (guardian.pid, *sorted(kids)):
        raise ValueError('require complete opening household')
    remaining = state.fee
    charges = []
    for pid in members:
        paid = min(max(0, people[pid].food - 2), remaining)
        if paid:
            charges.append((pid, paid))
            remaining -= paid
    if remaining or sum(people[p].food for p in members) - state.fee < 2 * len(members):
        raise ValueError('crossing cannot fund fee and arrival food reserve')
    return Crossing(event, members, origin, destination, tuple(charges))


def commit(state, opening, crossing, *, route_authorized):
    """Apply once to the caller's current ledger. Caller supplies route authorization.

    The immutable opening snapshot is a compare-and-swap precondition, not
    authenticity or synchronization across callers holding divergent copies.
    """
    if route_authorized is not True:
        raise ValueError('route requires a separate decision')
    if state != opening:
        raise ValueError('stale opening ledger')
    if type(crossing) is not Crossing:
        raise ValueError('expected a quoted crossing')
    backed = quote(state, event=crossing.event, members=crossing.members,
                   origin=crossing.origin, destination=crossing.destination)
    if (type(crossing.charges) is not tuple
            or any(type(row) is not tuple or len(row) != 2 or not all(_nat(v) for v in row)
                   for row in crossing.charges)
            or crossing.charges != backed.charges):
        raise ValueError('crossing does not match the quote')
    fees = dict(backed.charges)
    moving = set(crossing.members)
    result = replace(
        state,
        members=tuple(
            replace(p, site=crossing.destination, food=p.food - fees.get(p.pid, 0),
                    episode=crossing.event if crossing.destination is None else None)
            if p.pid in moving else p for p in state.members
        ),
        offices=tuple(None if pid in moving else pid for pid in state.offices),
        sink=state.sink + sum(fees.values()),
        committed=(*state.committed, crossing.event),
    )
    _registry(result)
    if (sum(m.food for m in result.members) + result.sink !=
            sum(m.food for m in state.members) + state.sink):
        raise ArithmeticError('food lost outside the movement sink')
    return result
