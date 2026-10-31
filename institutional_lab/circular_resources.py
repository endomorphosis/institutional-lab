"""Exact, single-material circular-resource transactions (synthetic technology).

Electricity is delivered at this boundary: no generating capital is hidden here.
Industrial chemical-potential differences are unmodelled; all used electricity is
booked once as rejected heat. Mine/refine/build/recycle/collection are declared manual primitive recipes,
funded by actual adult labor and energy, with finite per-site process ceilings;
they do not imply an untracked industrial-plant stock. Harvest equipment,
by contrast, is material-bearing and finite-throughput. Food is authorized by the
population adapter; this kernel never creates food or an exogenous labor supply.
"""
from copy import deepcopy
from dataclasses import dataclass, field, fields
from fractions import Fraction
from types import MappingProxyType
from typing import Mapping


OPS = ('mine', 'refine', 'build', 'retire', 'recycle', 'operate')
STOCKS = ('virgin', 'extracted', 'refined', 'scrap', 'dispersed', 'inaccessible')


def exact(value, name='quantity'):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError(name + ' must be an integer or Fraction (not float)')
    value = Fraction(value)
    if value < 0:
        raise ValueError(name + ' must be nonnegative')
    return value


@dataclass(frozen=True)
class Recipe:
    energy: Fraction = Fraction(1)
    labor: Fraction = Fraction(1)
    food: Fraction = Fraction(0)
    capacity: Fraction = Fraction(1)

    def __post_init__(self):
        for f in fields(self):
            object.__setattr__(self, f.name, exact(getattr(self, f.name), f.name))


@dataclass(frozen=True)
class ResourceTechnology:
    delivered_energy: Fraction = Fraction(8)
    storage_capacity: Fraction = Fraction(0)
    refine_yield: Fraction = Fraction(1)
    recycle_yield: Fraction = Fraction(1)
    collection_yield: Fraction = Fraction(1)
    loss_to_inaccessible: Fraction = Fraction(1)
    equipment_mass: Fraction = Fraction(1)
    lifetime: int = 4
    service_per_equipment: int = 1
    recipes: Mapping[str, Recipe] = field(default_factory=lambda: {
        op: Recipe(labor=0 if op == 'operate' else 1,
                   capacity=100 if op == 'operate' else 1) for op in OPS})

    def __post_init__(self):
        for name in ('delivered_energy', 'storage_capacity', 'refine_yield',
                     'recycle_yield', 'collection_yield', 'loss_to_inaccessible',
                     'equipment_mass'):
            object.__setattr__(self, name, exact(getattr(self, name), name))
        for name in ('refine_yield', 'recycle_yield', 'collection_yield', 'loss_to_inaccessible'):
            if getattr(self, name) > 1:
                raise ValueError(name + ' must be in [0,1]')
        if not self.equipment_mass:
            raise ValueError('equipment_mass must be positive')
        for name in ('lifetime', 'service_per_equipment'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise ValueError(name + ' must be a positive integer')
        recipes = dict(self.recipes)
        if set(recipes) != set(OPS) or any(not isinstance(r, Recipe) for r in recipes.values()):
            raise ValueError('recipes must declare exactly ' + ', '.join(OPS))
        object.__setattr__(self, 'recipes', MappingProxyType(recipes))


@dataclass(frozen=True)
class Equipment:
    id: int
    owner: int | None = None
    mass: Fraction = Fraction(1)
    built: int = 0
    expires: int = 4

    def __post_init__(self):
        if type(self.id) is not int or self.id < 0:
            raise ValueError('equipment id must be nonnegative integer')
        if self.owner is not None and (type(self.owner) is not int or self.owner < 0):
            raise ValueError('owner must be a person id or None')
        object.__setattr__(self, 'mass', exact(self.mass, 'equipment mass'))
        if not self.mass or type(self.built) is not int or type(self.expires) is not int or self.expires <= self.built:
            raise ValueError('equipment needs positive mass and calendar lifetime')


@dataclass
class ResourceState:
    virgin: Fraction = Fraction(0)
    extracted: Fraction = Fraction(0)
    refined: Fraction = Fraction(0)
    scrap: Fraction = Fraction(0)
    dispersed: Fraction = Fraction(0)
    inaccessible: Fraction = Fraction(0)
    equipment: list[Equipment] = field(default_factory=list)
    storage: Fraction = Fraction(0)
    tick: int = 0
    available_energy: Fraction = field(default=Fraction(0), init=False)
    cumulative_delivered: Fraction = field(default=Fraction(0), init=False)
    cumulative_used: Fraction = field(default=Fraction(0), init=False)
    cumulative_spill: Fraction = field(default=Fraction(0), init=False)
    heat_rejected: Fraction = field(default=Fraction(0), init=False)
    tick_open: bool = field(default=False, init=False)
    plan_committed: bool = field(default=False, init=False)
    next_equipment_id: int = field(default=0, init=False)
    initial_mass: Fraction = field(init=False)
    initial_energy: Fraction = field(init=False)

    def __post_init__(self):
        for name in STOCKS + ('storage',):
            setattr(self, name, exact(getattr(self, name), name))
        self.equipment = list(self.equipment)
        self.initial_mass = sum(getattr(self, name) for name in STOCKS) + sum(e.mass for e in self.equipment)
        self.initial_energy = self.storage
        self.next_equipment_id = max((e.id for e in self.equipment), default=-1) + 1
        check_ledgers(self)

    def report(self):
        return report_state(self)

    def check(self):
        return check_ledgers(self)


@dataclass(frozen=True)
class ResourceOrder:
    operation: str
    quantity: Fraction = Fraction(1)
    equipment_id: int | None = None
    owner: int | None = None

    def __post_init__(self):
        object.__setattr__(self, 'quantity', exact(self.quantity))
        if self.owner is not None and (type(self.owner) is not int or self.owner < 0):
            raise ValueError('owner must be a person id or None')


@dataclass(frozen=True)
class ResourcePlan:
    orders: tuple[ResourceOrder, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, 'orders', tuple(self.orders))
        if any(not isinstance(o, ResourceOrder) for o in self.orders):
            raise ValueError('orders must be ResourceOrder objects')


@dataclass(frozen=True)
class ResourceTransition:
    accepted: bool
    reason: str
    energy: Fraction = Fraction(0)
    labor: Fraction = Fraction(0)
    food: Fraction = Fraction(0)
    service: dict[int, int] = field(default_factory=dict)
    resulting_state: ResourceState | None = None


def check_ledgers(state):
    for name in STOCKS + ('storage', 'available_energy', 'cumulative_delivered',
                         'cumulative_used', 'cumulative_spill', 'heat_rejected'):
        exact(getattr(state, name), name)
    if any(not isinstance(e, Equipment) for e in state.equipment):
        raise RuntimeError('invalid equipment')
    if len({e.id for e in state.equipment}) != len(state.equipment):
        raise RuntimeError('duplicate equipment id')
    mass = sum(getattr(state, name) for name in STOCKS) + sum(e.mass for e in state.equipment)
    if mass != state.initial_mass:
        raise RuntimeError('industrial material ledger imbalance')
    if state.initial_energy + state.cumulative_delivered != state.storage + state.available_energy + state.cumulative_used + state.cumulative_spill:
        raise RuntimeError('delivered electricity ledger imbalance')
    if state.heat_rejected != state.cumulative_used:
        raise RuntimeError('industrial heat ledger imbalance')
    return True


def begin_tick(state, technology, tick):
    """Open one phase. Storage is lossless, finite, and discharged before service.

    Equipment service is available iff built < tick <= expires. Uncollected
    expired equipment retains its full embodied mass but produces no service.
    """
    check_ledgers(state)
    if state.storage > technology.storage_capacity:
        raise ValueError('initial storage exceeds declared capacity')
    if any(e.mass != technology.equipment_mass for e in state.equipment):
        raise ValueError('equipment mass differs from declared machine recipe')
    if state.tick_open or type(tick) is not int or tick <= state.tick:
        raise ValueError('ticks must advance and previous tick must be closed')
    state.tick = tick
    state.available_energy = state.storage + technology.delivered_energy
    state.storage = Fraction(0)
    state.cumulative_delivered += technology.delivered_energy
    state.tick_open = True
    state.plan_committed = False
    check_ledgers(state)


def end_tick(state, technology):
    if not state.tick_open:
        raise ValueError('no open tick')
    state.storage = min(state.available_energy, technology.storage_capacity)
    state.cumulative_spill += state.available_energy - state.storage
    state.available_energy = Fraction(0)
    state.tick_open = False
    check_ledgers(state)


def quote_plan(state, plan, technology, available_labor, funded_food):
    """Pure all-or-nothing quote; all material reservations use the phase snapshot.

    One accepted plan per tick prevents same-tick repeated recycling and bypass of
    capacity ceilings. Rejected plans can be corrected without consuming inputs.
    No recipe supports repair: finite calendar life cannot be reset for free.
    """
    check_ledgers(state)
    available_labor = exact(available_labor, 'available_labor')
    funded_food = exact(funded_food, 'funded_food')
    if not state.tick_open:
        return ResourceTransition(False, 'tick_not_open')
    if state.plan_committed:
        return ResourceTransition(False, 'phase_already_committed')
    costs = dict(energy=Fraction(0), labor=Fraction(0), food=Fraction(0))
    amounts = dict.fromkeys(OPS, Fraction(0))
    reserves = dict.fromkeys(STOCKS, Fraction(0))
    outputs = dict.fromkeys(STOCKS, Fraction(0))
    equipment = {e.id: e for e in state.equipment}
    retired = set()
    service = {}
    builds = []

    def rejected(reason):
        return ResourceTransition(False, reason, **costs)

    def loss(amount):
        outputs['inaccessible'] += amount * technology.loss_to_inaccessible
        outputs['dispersed'] += amount * (1 - technology.loss_to_inaccessible)

    # Canonical processing makes successful outcomes independent of input order.
    orders = sorted(plan.orders, key=lambda o: (o.operation, -1 if o.equipment_id is None else o.equipment_id,
                                                -1 if o.owner is None else o.owner, o.quantity))
    for order in orders:
        op, q = order.operation, order.quantity
        if op not in OPS:
            return rejected('unsupported_operation:' + op)
        if not q:
            continue
        recipe = technology.recipes[op]
        amounts[op] += q
        if amounts[op] > recipe.capacity:
            return rejected('capacity:' + op)
        for name in costs:
            costs[name] += q * getattr(recipe, name)
        if op in ('build', 'retire', 'operate') and q.denominator != 1:
            return rejected('integer_units_required:' + op)
        if op == 'mine':
            reserves['virgin'] += q
            outputs['extracted'] += q
        elif op == 'refine':
            reserves['extracted'] += q
            outputs['refined'] += q * technology.refine_yield
            loss(q * (1 - technology.refine_yield))
        elif op == 'recycle':
            reserves['scrap'] += q
            outputs['refined'] += q * technology.recycle_yield
            loss(q * (1 - technology.recycle_yield))
        elif op == 'build':
            reserves['refined'] += q * technology.equipment_mass
            builds.extend([order.owner] * int(q))
        elif op == 'retire':
            e = equipment.get(order.equipment_id)
            if q != 1 or e is None or e.id in retired:
                return rejected('invalid_retirement')
            retired.add(e.id)
            outputs['scrap'] += e.mass * technology.collection_yield
            loss(e.mass * (1 - technology.collection_yield))
        elif op == 'operate':
            e = equipment.get(order.equipment_id)
            if e is None or not e.built < state.tick <= e.expires:
                return rejected('equipment_unavailable')
            service[e.id] = service.get(e.id, 0) + int(q)
            if service[e.id] > technology.service_per_equipment:
                return rejected('equipment_service_capacity')
    # Last-use service precedes collection in this phase; operating and then
    # retiring an item is allowed. Its outputs still cannot fund other orders.
    for op, q in amounts.items():
        if q > technology.recipes[op].capacity:
            return rejected('capacity:' + op)
    for name, q in reserves.items():
        if q > getattr(state, name):
            return rejected('stock:' + name)
    if costs['energy'] > state.available_energy:
        return rejected('energy')
    if costs['labor'] > available_labor:
        return rejected('labor')
    if costs['food'] > funded_food:
        return rejected('food')
    after = deepcopy(state)
    for name in STOCKS:
        setattr(after, name, getattr(after, name) - reserves[name] + outputs[name])
    after.equipment = [e for e in after.equipment if e.id not in retired]
    for owner in builds:
        after.equipment.append(Equipment(after.next_equipment_id, owner, technology.equipment_mass,
                                         state.tick, state.tick + technology.lifetime))
        after.next_equipment_id += 1
    after.available_energy -= costs['energy']
    after.cumulative_used += costs['energy']
    after.heat_rejected += costs['energy']
    after.plan_committed = True
    check_ledgers(after)
    return ResourceTransition(True, 'accepted', service=service, resulting_state=after, **costs)


def commit_plan(state, plan, technology, available_labor, funded_food):
    transition = quote_plan(state, plan, technology, available_labor, funded_food)
    if transition.accepted:
        state.__dict__.clear()
        state.__dict__.update(deepcopy(transition.resulting_state.__dict__))
        check_ledgers(state)
    return transition


def report_state(state):
    """Exact JSON-safe values; rational strings are never rounded or floored."""
    check_ledgers(state)
    return dict(schema='institutional-lab/circular-resource-state/v1', tick=state.tick,
        stocks={name: str(getattr(state, name)) for name in STOCKS},
        equipment=[dict(id=e.id, owner=e.owner, mass=str(e.mass), built=e.built,
                        expires=e.expires, serviceable=e.built < state.tick <= e.expires)
                   for e in state.equipment],
        material=dict(initial=str(state.initial_mass), embodied=str(sum((e.mass for e in state.equipment), Fraction(0))), balance='0'),
        energy={name: str(getattr(state, name)) for name in ('initial_energy', 'storage', 'available_energy',
                    'cumulative_delivered', 'cumulative_used', 'cumulative_spill', 'heat_rejected')},
        tick_open=state.tick_open, plan_committed=state.plan_committed)
