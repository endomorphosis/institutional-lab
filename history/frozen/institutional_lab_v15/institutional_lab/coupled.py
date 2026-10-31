"""Atomic physical-budget coupling for the reduced demographic model.

Residence is explicit. This is not a housing, market, mating or migration model.
Births inherit the gestator's site; care consumes the same labor as production.
"""
from copy import deepcopy
from dataclasses import dataclass
from typing import Mapping

from .evolution import Allocation, Population
from .kernel import Order, World


@dataclass
class CoupledWorld:
    world: World
    population: Population
    residence: dict[str, str]

    def validate(self):
        self.world.check()
        for pid in self.population.individuals:
            if pid not in self.residence or self.residence[pid] not in self.world.sites:
                raise ValueError("each individual requires a known residence")

    def step(self, orders: list[Order], allocations: Mapping[str, Allocation],
             conception_requests: tuple[tuple[str, str], ...] = ()):
        """Commit physical consumption and demography together, or neither.

        Food may be harvested in this tick. Care is reserved alongside all other
        labor; caller-added care orders are additional labor, not free credit.
        Economic-return values remain exogenous accounting labels, not money
        created by this wrapper. Use zero absent a separate economic ledger.
        """
        self.validate()
        work = deepcopy(self)
        food = {site: 0 for site in work.world.sites}
        care = {site: 0 for site in work.world.sites}
        for pid, allocation in allocations.items():
            if pid not in work.population.individuals or not isinstance(allocation, Allocation):
                raise ValueError("unknown individual or malformed allocation")
            if not work.population.individuals[pid].alive:
                raise ValueError("cannot allocate to a dead individual")
            site = work.residence[pid]
            food[site] += allocation.food
            care[site] += allocation.care
        reserved = list(orders) + [
            Order(site, "care", amount, actor="caregivers", beneficiary="dependents")
            for site, amount in care.items() if amount
        ]
        physical = work.world.step(reserved, consumption=food)
        demographic = work.population.step(
            allocations, food_budget=sum(food.values()), care_budget=sum(care.values()),
            conception_requests=conception_requests)
        for pid, person in work.population.individuals.items():
            if pid not in work.residence:
                work.residence[pid] = work.residence[person.parents[0]]
        work.validate()
        self.world, self.population, self.residence = work.world, work.population, work.residence
        return {"physical": physical, "demographic": demographic}
