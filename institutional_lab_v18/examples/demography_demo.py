"""Run from project root: python examples/demography_demo.py.

Toy life-course intervals, not calibrated human fertility or historical data.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.coupled import CoupledWorld
from institutional_lab.evolution import Allocation, DemographyConfig, Individual, Population
from institutional_lab.kernel import Order, Stock, World

population = Population({p: Individual(p, 20, (0, 1)) for p in ("a", "b")}, seed=7,
                        config=DemographyConfig(gestation=2, conception_probability=1))
sim = CoupledWorld(World({"A": Stock()}), population, {"a": "A", "b": "A"})
rows = []
for tick in range(8):
    allocations = {pid: Allocation(food=1, care=int(p.age < sim.population.config.maturity))
                   for pid, p in sim.population.individuals.items() if p.alive}
    rows.append(sim.step([Order("A", "harvest", len(allocations))], allocations,
                         (("a", "b"),) if tick == 0 else ()))
print(json.dumps({"kind": "uncalibrated_toy_demo", "ticks": rows}, indent=2))
