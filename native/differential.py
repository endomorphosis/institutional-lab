"""Exhaustive one-tick equivalence on the restricted 13x13 mine action space."""
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.kernel import Infeasible, Order, Stock, World

binary = Path(__file__).resolve().parent / 'build/smoke'
count = 0
for a in range(13):
    for b in range(13):
        world = World({'A': Stock(mining_energy=3), 'B': Stock()})
        rejected = False
        energy = 0
        try:
            result = world.step([Order('A', 'mine', a), Order('B', 'mine', b)])
            energy = result['energy']['used']
        except Infeasible:
            rejected = True
        expected = {'tick': world.tick, 'ore': [s.ore for s in world.sites.values()],
                    'material': [s.material for s in world.sites.values()],
                    'biomass': [s.biomass for s in world.sites.values()],
                    'growth': world.growth, 'energy': energy, 'rejected': int(rejected)}
        actual = json.loads(subprocess.check_output([str(binary), str(a), str(b)], text=True))
        assert actual == expected, (a, b, actual, expected)
        count += 1
print(f'{count} Python/native one-tick differential cases passed')

# Multi-step trajectories, including automatic reset after eight successful
# physical ticks. Infeasible proposals do not advance reference physical time.
import random
rng = random.Random(426)
actions = [(rng.randrange(13), rng.randrange(13)) for _ in range(500)]
lines = subprocess.check_output([str(binary), '--trace'],
    input=''.join(f'{a} {b}\n' for a, b in actions), text=True).splitlines()
world = World({'A': Stock(mining_energy=3), 'B': Stock()})
resets = rejections = 0
for (a, b), line in zip(actions, lines, strict=True):
    energy = rejected = terminal = 0
    try:
        energy = world.step([Order('A', 'mine', a), Order('B', 'mine', b)])['energy']['used']
    except Infeasible:
        rejected = 1
        rejections += 1
    if world.tick >= 8:
        terminal = 1
        resets += 1
        world = World({'A': Stock(mining_energy=3), 'B': Stock()})
        energy = rejected = 0
    a_stock, b_stock = world.sites.values()
    expected = [world.tick, a_stock.ore, b_stock.ore, a_stock.material, b_stock.material,
                a_stock.biomass, b_stock.biomass, world.growth, energy, rejected, terminal]
    assert list(map(int, line.split())) == expected, ((a, b), line, expected)
assert resets > 0 and rejections > 0
print(f'500 multi-step differential cases passed ({resets} resets, {rejections} rejections)')
