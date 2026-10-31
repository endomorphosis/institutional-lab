"""Conserved, simultaneous end-of-tick migration inside a coupled world.

Carried quantities are caller-authorized allocations from site pools, not proof
of personal ownership. Admission capacity is a policy headcount, not housing.
Instant travel and no transit spoilage are explicit simplifying assumptions.
"""
from copy import deepcopy
from dataclasses import asdict, dataclass
import math
from typing import Mapping

from .coupled import CoupledWorld
from .evolution import Allocation
from .kernel import Infeasible, Order, natural


@dataclass(frozen=True)
class Migration:
    person: str
    destination: str
    food: int = 0
    material: int = 0
    food_cost: int = 1
    labor_cost: int = 1

    def __post_init__(self):
        if not isinstance(self.person, str) or not self.person:
            raise ValueError("person must be a nonempty id")
        if not isinstance(self.destination, str) or not self.destination:
            raise ValueError("destination must be a nonempty site")
        for name in ("food", "material", "food_cost", "labor_cost"):
            natural(getattr(self, name), name)


def voluntary_destination(stay_value: float, offers: Mapping[str, tuple[float, float]]):
    """Choose a strictly better net utility; ties among destinations are lexical.

    Utility estimates are supplied, not measured or inferred. Utility movement
    cost is separate from the physical food/labor costs on Migration records.
    """
    def finite(value):
        return type(value) in (int, float) and math.isfinite(value)
    if not finite(stay_value):
        raise ValueError("stay value must be finite")
    ranked = []
    for site, offer in offers.items():
        if (not isinstance(site, str) or not site or
                not isinstance(offer, (tuple, list)) or len(offer) != 2):
            raise ValueError("malformed destination offer")
        value, cost = offer
        if not finite(value) or not finite(cost) or cost < 0:
            raise ValueError("offer utility must be finite and cost nonnegative")
        net = value - cost
        if not finite(net):
            raise ValueError("net utility is not finite")
        if net > stay_value:
            ranked.append((-net, site))
    return min(ranked)[1] if ranked else None


def migrate_and_step(sim: CoupledWorld, moves: list[Migration], orders: list[Order],
                     allocations: Mapping[str, Allocation], conception_requests=(),
                     admission: Mapping[str, bool] | None = None,
                     capacity: Mapping[str, int] | None = None):
    """Reserve, run one physical/demographic tick, and deliver atomically.

    Every emigrant eats/receives care at origin this tick. Migration labor shares
    that site's production budget. Assets enter escrow before production, so new
    harvest, mining or arrivals cannot finance outgoing transfers. A migrant who
    dies during the tick invalidates the whole proposed batch. Caller must then
    choose a different feasible batch; the rejected attempt does not age anyone.
    Capacity applies to final living headcount, including births and departures.
    None means open admission/unbounded policy capacity; explicit admission maps
    deny destinations not listed as True. This is not an enforcement model.
    """
    sim.validate()
    if sim.world.transit_food or sim.world.transit_material:
        raise Infeasible("a previous transit reservation is still outstanding")
    if any(not isinstance(move, Migration) for move in moves):
        raise ValueError("moves must contain Migration records")
    known = sim.world.sites
    for site, admitted in (admission or {}).items():
        if site not in known or type(admitted) is not bool:
            raise ValueError("invalid admission policy")
    for site, limit in (capacity or {}).items():
        if site not in known:
            raise ValueError("unknown capacity site")
        natural(limit, "capacity")
    ordered = sorted(moves, key=lambda move: move.person)
    seen = set()
    food, material, labor = ({site: 0 for site in known} for _ in range(3))
    for move in ordered:
        if move.person in seen:
            raise ValueError("duplicate migrant")
        seen.add(move.person)
        person = sim.population.individuals.get(move.person)
        if person is None or not person.alive:
            raise ValueError("unknown or dead migrant")
        source = sim.residence[move.person]
        if move.destination not in known or move.destination == source:
            raise ValueError("destination must be a different known site")
        if admission is not None and not admission.get(move.destination, False):
            raise Infeasible("destination denies admission")
        food[source] += move.food + move.food_cost
        material[source] += move.material
        labor[source] += move.labor_cost
    for site, stock in known.items():
        if food[site] > stock.food or material[site] > stock.material:
            raise Infeasible("outgoing assets exceed the initial site snapshot")
        if labor[site] > stock.labor:
            raise Infeasible("migration labor exceeds site capacity")
    work = deepcopy(sim)
    for site in known:
        work.world.sites[site].food -= food[site]
        work.world.sites[site].material -= material[site]
    work.world.transit_food = sum(move.food for move in ordered)
    work.world.transit_material = sum(move.material for move in ordered)
    work.world.biological_outflows += sum(move.food_cost for move in ordered)
    work.world.check()
    reserved = list(orders) + [
        Order(site, "migration", amount, actor="migrants", beneficiary="travel")
        for site, amount in labor.items() if amount
    ]
    result = work.step(reserved, allocations, conception_requests)
    records = []
    for move in ordered:
        if not work.population.individuals[move.person].alive:
            raise Infeasible("a migrant did not survive the proposed tick")
        source = work.residence[move.person]
        work.residence[move.person] = move.destination
        work.world.sites[move.destination].food += move.food
        work.world.sites[move.destination].material += move.material
        work.world.transit_food -= move.food
        work.world.transit_material -= move.material
        records.append({"type": "migration", "tick": work.world.tick,
                        "source": source, **asdict(move)})
    counts = {site: 0 for site in known}
    for pid, person in work.population.individuals.items():
        if person.alive:
            counts[work.residence[pid]] += 1
    for site, limit in (capacity or {}).items():
        if counts[site] > limit:
            raise Infeasible("final living headcount exceeds admission capacity")
    work.world.events.extend(records)
    work.validate()
    sim.world, sim.population, sim.residence = work.world, work.population, work.residence
    result["migration"] = {"moves": records, "final_headcount": counts,
                           "food_cost": sum(m.food_cost for m in ordered),
                           "labor_cost": sum(m.labor_cost for m in ordered)}
    return result
