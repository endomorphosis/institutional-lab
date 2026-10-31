"""Small explicit constitutional mechanisms, not faithful full regime models.

Utilities are caller-supplied reports. No incentive compatibility, authentic
ballots or resistance to arbitrary Python callers is claimed. Execute through
ExecutiveAuthority to enforce this model's command and jurisdiction boundaries.
"""
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Mapping, Sequence
from .kernel import Order, World, natural

RULES = frozenset({"shareholder", "resident_vote", "technocratic", "voluntary"})


@dataclass(frozen=True)
class Policy:
    identifier: str
    orders: tuple[Order, ...] = ()

    def __post_init__(self):
        if not isinstance(self.identifier, str) or not self.identifier:
            raise ValueError("policy identifier must be nonempty")
        if not isinstance(self.orders, tuple) or any(not isinstance(x, Order) for x in self.orders):
            raise ValueError("orders must be an immutable tuple of Orders")


@dataclass(frozen=True)
class Constituent:
    identifier: str
    resident: bool = True
    shares: int = 0

    def __post_init__(self):
        if not isinstance(self.identifier, str) or not self.identifier:
            raise ValueError("constituent identifier must be nonempty")
        if type(self.resident) is not bool:
            raise ValueError("resident must be bool")
        natural(self.shares, "shares")


@dataclass(frozen=True)
class Decision:
    selected_policy: str
    ballots: dict[str, str]
    tally: dict[str, int]
    dissenters: tuple[str, ...]
    rule: str


def _members(rule, constituents):
    return sorted((c for c in constituents if c.shares > 0) if rule == "shareholder"
                  else (c for c in constituents if c.resident), key=lambda c: c.identifier)


def decide(rule: str, policies: Sequence[Policy], constituents: Sequence[Constituent],
           utilities: Mapping[str, Mapping[str, int]], *,
           objective: Mapping[str, int] | None = None, default_policy: str) -> Decision:
    """Weighted plurality, resident plurality, declared objective or unanimity.

    Ties use lexicographically smallest policy ID, independent of input order.
    Empty electorates choose the explicit default (technocracy uses objective).
    Technocratic ballots are recorded but do not determine its objective choice.
    Voluntary means unanimous first choice among residents, NOT general anarchy.
    """
    if rule not in RULES:
        raise ValueError("unknown governance rule")
    if not policies or any(not isinstance(p, Policy) for p in policies):
        raise ValueError("nonempty Policy menu required")
    names = sorted(p.identifier for p in policies)
    if len(set(names)) != len(names) or default_policy not in names:
        raise ValueError("unique policy IDs and an explicit menu default required")
    if any(not isinstance(c, Constituent) for c in constituents):
        raise ValueError("constituents must be Constituent records")
    ids = [c.identifier for c in constituents]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate constituent")
    members = _members(rule, constituents)
    ballots = {}
    tally = {name: 0 for name in names}
    for c in members:
        if c.identifier not in utilities or any(type(utilities[c.identifier].get(n)) is not int for n in names):
            raise ValueError("each enfranchised constituent needs integer utilities for every policy")
        choice = min(names, key=lambda n: (-utilities[c.identifier][n], n))
        ballots[c.identifier] = choice
        tally[choice] += c.shares if rule == "shareholder" else 1
    if rule == "technocratic":
        if objective is None or any(type(objective.get(n)) is not int for n in names):
            raise ValueError("technocratic rule requires an explicit integer objective for every policy")
        selected = min(names, key=lambda n: (-objective[n], n))
    elif not members:
        selected = default_policy
    elif rule == "voluntary":
        selected = next(iter(ballots.values())) if len(set(ballots.values())) == 1 else default_policy
    else:
        selected = min(names, key=lambda n: (-tally[n], n))
    return Decision(selected, ballots, tally,
                    tuple(pid for pid, choice in ballots.items()
                          if utilities[pid][choice] > utilities[pid][selected]), rule)


def _signature(decision):
    return (decision.selected_policy, tuple(sorted(decision.ballots.items())),
            tuple(sorted(decision.tally.items())), decision.dissenters, decision.rule)


@dataclass
class ExecutiveAuthority:
    """Perfect-command abstraction with observable removal, not coup simulation.

    `constituents` are the registered franchise, filtered by the supplied actual
    Population's living records. Technocratic replacement petitioners are resident
    constituents; objective scores are declared inputs, not proven competence.
    A full enforcement-cost, ownership-trading or coalition model is absent.
    """
    rule: str
    controller: str
    sites: tuple[str, ...]
    constituents: tuple[Constituent, ...]
    default_policy: str
    governance_labor: int = 1
    _pending: tuple | None = field(default=None, init=False, repr=False)

    def __post_init__(self):
        if self.rule not in RULES or not self.controller or not self.default_policy:
            raise ValueError("valid rule, controller and default required")
        if not isinstance(self.sites, tuple) or not self.sites or len(set(self.sites)) != len(self.sites):
            raise ValueError("distinct nonempty jurisdiction sites required")
        if any(not isinstance(s, str) or not s for s in self.sites):
            raise ValueError("site IDs must be nonempty strings")
        if not isinstance(self.constituents, tuple) or any(not isinstance(c, Constituent) for c in self.constituents):
            raise ValueError("immutable constituent records required")
        if len({c.identifier for c in self.constituents}) != len(self.constituents):
            raise ValueError("duplicate constituent")
        natural(self.governance_labor, "governance_labor")

    def _constitution(self):
        return (self.rule, self.controller, self.sites, self.constituents,
                self.default_policy, self.governance_labor)

    def _living(self, population):
        return {pid for pid, person in population.individuals.items() if person.alive}

    def _electorate(self, population):
        live = self._living(population)
        return tuple(c for c in self.constituents if c.identifier in live)

    def _controller_check(self, actor, population):
        if actor != self.controller or actor not in self._living(population):
            raise PermissionError("only the living incumbent may submit or execute")

    def submit(self, actor, population, policies, utilities, *, world: World, objective=None):
        self._controller_check(actor, population)
        if not isinstance(world, World):
            raise TypeError("submission requires its physical World")
        if any(site not in world.sites or world.control.get(site) != self.controller
               for site in self.sites):
            raise PermissionError("registered physical control differs from incumbent")
        for policy in policies:
            if any(o.site not in self.sites for o in policy.orders):
                raise PermissionError("policy orders exceed jurisdiction")
        result = decide(self.rule, policies, self._electorate(population), utilities,
                        objective=objective, default_policy=self.default_policy)
        orders = next(p.orders for p in policies if p.identifier == result.selected_policy)
        # Identity plus immutable snapshot detects edited/forged decision objects.
        self._pending = (result, _signature(result), orders, self.controller,
                         frozenset(self._living(population)), self._constitution(),
                         world, world.state())
        return result

    def approved_orders(self, actor, population, world: World, decision: Decision):
        """Validate and return reserved orders without committing or consuming approval.

        Whole-world orchestrators must work on copies, commit all physics once,
        then acknowledge every decision. Never acknowledge a rejected batch.
        """
        self._controller_check(actor, population)
        if (self._pending is None or decision is not self._pending[0]
                or _signature(decision) != self._pending[1]
                or self.controller != self._pending[3]
                or frozenset(self._living(population)) != self._pending[4]
                or self._constitution() != self._pending[5]
                or world is not self._pending[6]
                or world.state() != self._pending[7]):
            raise PermissionError("unapproved, altered or stale decision")
        if any(world.control.get(site) != self.controller for site in self.sites):
            raise PermissionError("registered physical control differs from incumbent")
        return tuple(self._pending[2]) + tuple(Order(s, "governance", self.governance_labor,
                                                       actor=actor) for s in self.sites)

    def acknowledge(self, decision):
        """Consume an approval only after its surrounding transaction succeeds."""
        if (self._pending is None or decision is not self._pending[0]
                or _signature(decision) != self._pending[1]):
            raise PermissionError("unknown or altered approval")
        self._pending = None

    def execute(self, actor, population, world: World, decision: Decision, consumption=None):
        orders = self.approved_orders(actor, population, world, decision)
        if consumption is not None and any(site not in self.sites for site in consumption):
            raise PermissionError("consumption exceeds jurisdiction")
        result = world.step(list(orders), consumption)
        self.acknowledge(decision)
        return result

    def replace_executive(self, petitioner, population, world: World, candidate_ids,
                          utilities, *, objective=None, default_candidate=None):
        electorate = self._electorate(population)
        if petitioner not in {c.identifier for c in _members(self.rule, electorate)}:
            raise PermissionError("petitioner lacks the applicable franchise")
        live = self._living(population)
        candidates = tuple(candidate_ids)
        if not candidates or len(set(candidates)) != len(candidates) or any(c not in live for c in candidates):
            raise ValueError("distinct living eligible candidate IDs required")
        default = self.controller if self.controller in candidates else default_candidate
        if default not in candidates:
            raise ValueError("vacancy requires an explicit eligible default candidate")
        decision = decide(self.rule, tuple(Policy(c) for c in candidates), electorate,
                          utilities, objective=objective, default_policy=default)
        successor = decision.selected_policy
        work = deepcopy(world)
        before = deepcopy(work.sites)
        for site in self.sites:
            if site not in work.sites:
                raise ValueError("unknown jurisdiction site")
            # An incumbent's death does not prevent the modeled franchise acting.
            if work.control.get(site) != self.controller:
                raise PermissionError("registered control differs from incumbent")
            work.change_control(site, work.ownership.get(site, "unassigned"), successor)
        if work.sites != before:
            raise RuntimeError("succession changed physical inventories")
        world.__dict__.update(work.__dict__)
        self.controller = successor
        self._pending = None
        return decision
