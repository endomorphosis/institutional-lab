"""Integer accounting kernel. No money, rights, or regime names create resources."""
from dataclasses import asdict, dataclass, field
from copy import deepcopy
from typing import Mapping


class AccountingError(AssertionError):
    """Invariant failure, enforced even under python -O."""


class Infeasible(ValueError):
    """A proposed batch exceeds a physical constraint; state stays unchanged."""


def natural(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


@dataclass
class Stock:
    ore: int = 100
    material: int = 0
    plants: int = 0
    solar: int = 10
    scrap: int = 0
    waste: int = 0
    biomass: int = 50
    food: int = 0
    capacity: int = 100
    labor: int = 100
    mining_energy: int = 1
    solar_opportunity: int = 20

    def validate(self):
        for k, v in asdict(self).items():
            natural(v, k)
        if not self.capacity or not self.mining_energy:
            raise ValueError("capacity and mining_energy must be positive")
        if self.biomass > self.capacity:
            raise ValueError("biomass exceeds carrying capacity")

    def minerals(self):
        return self.ore + self.material + 2 * (self.plants + self.solar) + self.scrap + self.waste


@dataclass(frozen=True)
class Order:
    site: str
    activity: str
    units: int
    actor: str = "operator"
    beneficiary: str = "owner"
    entitlement: str = "institution-selected allocation"


@dataclass
class World:
    sites: dict[str, Stock]
    ownership: dict[str, str] = field(default_factory=dict)
    control: dict[str, str] = field(default_factory=dict)
    tick: int = 0
    growth: int = 0
    biological_outflows: int = 0
    events: list[dict] = field(default_factory=list)
    # Reserved in-transit assets remain inside the accounting boundary but are
    # unavailable to production until a mobility transaction delivers them.
    transit_food: int = 0
    transit_material: int = 0
    initial_minerals: int = field(init=False)
    initial_biology: int = field(init=False)

    def __post_init__(self):
        if not self.sites:
            raise ValueError("world must have sites")
        for name, s in self.sites.items():
            if not isinstance(name, str) or not name:
                raise ValueError("site names must be nonempty strings")
            s.validate()
        natural(self.transit_food, "transit_food")
        natural(self.transit_material, "transit_material")
        self.initial_minerals = sum(s.minerals() for s in self.sites.values()) + self.transit_material
        self.initial_biology = sum(s.biomass + s.food for s in self.sites.values()) + self.transit_food

    def state(self):
        return asdict(self)

    def check(self):
        natural(self.transit_food, "transit_food")
        natural(self.transit_material, "transit_material")
        for s in self.sites.values():
            s.validate()
        if sum(s.minerals() for s in self.sites.values()) + self.transit_material != self.initial_minerals:
            raise AccountingError("mineral conservation")
        if sum(s.biomass + s.food for s in self.sites.values()) + self.transit_food + self.biological_outflows != self.initial_biology + self.growth:
            raise AccountingError("biological balance")
        return {"mineral_conservation": True, "biological_balance": True, "nonnegative_stocks": True}

    def change_control(self, site, owner, controller):
        if site not in self.sites:
            raise ValueError("unknown site")
        self.ownership[site] = owner
        self.control[site] = controller
        self.events.append({"tick": self.tick, "type": "rights_change", "site": site,
                            "owner": owner, "controller": controller})
        self.check()

    def step(self, orders: list[Order], consumption: Mapping[str, int] | None = None):
        """Commit a complete tick atomically; failed ticks include no regrowth.

        Maintenance -> snapshot -> shared grid -> reserve orders -> commit -> eat.
        Harvested food is available to consumption, not biofuel in the same batch.
        Ownership/control is recorded, not authorization: institutions supply orders.
        """
        candidate = deepcopy(self)
        result = candidate._step(orders, {} if consumption is None else consumption)
        candidate.check()
        self.__dict__.update(candidate.__dict__)
        return result

    def _step(self, orders, consumption):
        self.check()
        # Fixed explicit reference coefficients. Integer floor is part of the model.
        for s in self.sites.values():
            growth = s.biomass * (s.capacity - s.biomass) // (10 * s.capacity)
            s.biomass += growth
            self.growth += growth
            spoiled = s.food // 20
            s.food -= spoiled
            self.biological_outflows += spoiled
            decayed = s.plants // 20
            s.plants -= decayed
            s.scrap += 2 * decayed
        snapshot = deepcopy(self.sites)
        energy_solar = sum(min(s.solar * 2, s.solar_opportunity) for s in snapshot.values())
        inputs = {k: {} for k in snapshot}
        outputs = {k: {} for k in snapshot}
        labor = {k: 0 for k in snapshot}
        energy_used = 0
        biofuel_energy = 0
        production_events = []
        # Canonical event ordering removes order-list dependence.
        for order in sorted(orders, key=lambda o: (o.site, o.activity, o.actor, o.beneficiary, o.entitlement, o.units)):
            natural(order.units, "units")
            if order.site not in snapshot:
                raise Infeasible(f"unknown site {order.site}")
            s = snapshot[order.site]
            n = order.units
            recipes = {
                "mine": ({"ore": n}, {"material": n}, n, n * s.mining_energy),
                "harvest": ({"biomass": n}, {"food": n}, n, n),
                "build_plant": ({"material": 2*n}, {"plants": n}, 2*n, 2*n),
                "build_solar": ({"material": 2*n}, {"solar": n}, 2*n, 2*n),
                "recycle": ({"scrap": n}, {"material": n}, n, n),
                "dispose": ({"material": n}, {"waste": n}, n, 0),
                "biofuel": ({"food": n}, {}, n, 0),
                "care": ({}, {}, n, 0),
                "governance": ({}, {}, n, 0),
                "enforcement": ({}, {}, n, 0),
                "migration": ({}, {}, n, 0),
            }
            if order.activity not in recipes:
                raise Infeasible(f"unknown activity {order.activity}")
            ins, outs, work, energy = recipes[order.activity]
            for k, v in ins.items():
                inputs[order.site][k] = inputs[order.site].get(k, 0) + v
            for k, v in outs.items():
                outputs[order.site][k] = outputs[order.site].get(k, 0) + v
            labor[order.site] += work
            energy_used += energy
            if order.activity == "biofuel":
                biofuel_energy += 2 * n
                self.biological_outflows += n
            production_events.append({"tick": self.tick, "type": "production", "site": order.site,
                "activity": order.activity, "physical_contribution": {"actor": order.actor, "inputs": ins, "labor": work, "energy": energy},
                "ownership": self.ownership.get(order.site), "control": self.control.get(order.site),
                "contractual_entitlement": order.entitlement,
                "realized_allocation": {"beneficiary": order.beneficiary, "outputs": outs}})
        if energy_used > energy_solar + biofuel_energy:
            raise Infeasible("shared energy budget exceeded")
        for name, s in snapshot.items():
            if labor[name] > s.labor:
                raise Infeasible(f"labor exceeded at {name}")
            for k, v in inputs[name].items():
                if v > getattr(s, k):
                    raise Infeasible(f"snapshot {k} exceeded at {name}")
            for k, v in inputs[name].items():
                setattr(self.sites[name], k, getattr(self.sites[name], k) - v)
            for k, v in outputs[name].items():
                setattr(self.sites[name], k, getattr(self.sites[name], k) + v)
        for name, amount in consumption.items():
            natural(amount, "consumption")
            if name not in self.sites or amount > self.sites[name].food:
                raise Infeasible("food consumption exceeded")
            self.sites[name].food -= amount
            self.biological_outflows += amount
        balance = {"solar": energy_solar, "biofuel": biofuel_energy, "used": energy_used,
                   "curtailed": energy_solar + biofuel_energy - energy_used}
        self.events.extend(production_events)
        self.events.append({"tick": self.tick, "type": "accounting", "energy": balance,
                            "labor": labor, "consumption": dict(consumption)})
        self.tick += 1
        return {"tick": self.tick, "energy": balance, "labor": labor, "invariants": self.check()}
