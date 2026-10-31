"""Independent, explicitly approximate Hammond–Axelrod spatial control.

Not coupled to the resource-accounting world or the fairness model. Reproduction
probabilities are the published toy RP variable, NOT human demographic rates.
"""
from dataclasses import dataclass, asdict
import math
import random
import statistics


@dataclass(frozen=True)
class Parameters:
    size: int = 50
    tags: bool = True
    local_offspring: bool = True
    benefit: float = .03
    cost: float = .01
    reproduction: float = .12
    death: float = .10
    mutation: float = .005

    def __post_init__(self):
        if type(self.size) is not int or self.size < 3:
            raise ValueError('size must be an integer >= 3')
        if type(self.tags) is not bool or type(self.local_offspring) is not bool:
            raise ValueError('tags and local_offspring must be booleans')
        for name in ('benefit', 'cost', 'reproduction', 'death', 'mutation'):
            v = getattr(self, name)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
                raise ValueError(f'{name} must be finite and nonnegative')
        if self.death > 1 or self.mutation > 1:
            raise ValueError('death and mutation must be probabilities')
        if self.reproduction - 4*self.cost < 0 or self.reproduction + 4*self.benefit > 1:
            raise ValueError('all possible reproduction probabilities must lie in [0,1]')


class TagWorld:
    # A genotype is four possible tags times two binary behavior traits.
    # Low bits: 0 defector, 1 same-tag only, 2 different-tag only, 3 humanitarian.
    def __init__(self, parameters=Parameters(), seed=0):
        if type(seed) is not int:
            raise ValueError('seed must be an integer')
        self.parameters = parameters
        self.rng = random.Random(seed)
        self.grid = [-1] * parameters.size**2
        n = parameters.size
        self.neighbors = [(((r-1)%n)*n+c, ((r+1)%n)*n+c,
                           r*n+(c-1)%n, r*n+(c+1)%n)
                          for r in range(n) for c in range(n)]
        self.tick = 0

    def _mutate(self, genotype):
        p, rng = self.parameters, self.rng
        tag, behavior = genotype >> 2, genotype & 3
        if p.tags:
            if rng.random() < p.mutation:
                # Uniform among the other three tags.
                tag = (tag + rng.randrange(1, 4)) % 4
            if rng.random() < p.mutation:
                behavior ^= 1
            if rng.random() < p.mutation:
                behavior ^= 2
        elif rng.random() < p.mutation:
            behavior = 3 - behavior  # One binary action, not two hidden traits.
        return (tag << 2) | behavior

    def step(self):
        p, rng, grid, neighbors = self.parameters, self.rng, self.grid, self.neighbors
        vacancies = [i for i, g in enumerate(grid) if g < 0]
        immigrants = int(bool(vacancies))
        if vacancies:
            grid[rng.choice(vacancies)] = rng.randrange(16) if p.tags else rng.choice((0, 3))
        parents = [i for i, g in enumerate(grid) if g >= 0]
        rp = [p.reproduction] * len(grid)
        cooperative = interactions = 0
        for i in parents:
            g = grid[i]
            behavior, tag = g & 3, g >> 2
            for j in neighbors[i]:
                partner = grid[j]
                if partner < 0:
                    continue
                interactions += 1
                bit = 1 if tag == partner >> 2 else 2
                if behavior & bit:
                    cooperative += 1
                    rp[i] -= p.cost
                    rp[j] += p.benefit
        rng.shuffle(parents)
        births = 0
        for i in parents:
            if rng.random() >= rp[i]:
                continue
            destination = None
            if p.local_offspring:
                free = [j for j in neighbors[i] if grid[j] < 0]
                if free:
                    destination = rng.choice(free)
            else:
                for _ in range(4):
                    j = rng.randrange(len(grid))
                    if grid[j] < 0:
                        destination = j
                        break
            if destination is not None:
                grid[destination] = self._mutate(grid[i])
                births += 1
        deaths = 0
        # Chosen convention: all agents alive after reproduction, including
        # this tick's newborns and immigrant, face mortality.
        for i, g in enumerate(grid):
            if g >= 0 and rng.random() < p.death:
                grid[i] = -1
                deaths += 1
        counts = [0, 0, 0, 0]
        for g in grid:
            if g >= 0:
                counts[g & 3] += 1
        self.tick += 1
        return dict(tick=self.tick, population=sum(counts), births=births,
                    deaths=deaths, immigrants=immigrants, strategy_counts=counts,
                    cooperative_interactions=cooperative, directed_interactions=interactions,
                    cooperation=cooperative/interactions if interactions else 0.)


def run(seed=0, ticks=1000, parameters=Parameters(), tail=100):
    if type(ticks) is not int or ticks < 1 or type(tail) is not int or not 1 <= tail <= ticks:
        raise ValueError('require integer ticks >= tail >= 1')
    world = TagWorld(parameters, seed)
    rows = [world.step() for _ in range(ticks)]
    last = rows[-tail:]
    frequencies = [[r['strategy_counts'][i]/r['population'] if r['population'] else 0.
                    for r in last] for i in range(4)]
    return dict(seed=seed, parameters=asdict(parameters), ticks=ticks, tail=tail,
                tail_mean_population=statistics.mean(r['population'] for r in last),
                tail_mean_cooperation=statistics.mean(r['cooperation'] for r in last),
                tail_strategy_frequencies=dict(zip(('D','E','T','H'), map(statistics.mean, frequencies))),
                snapshots=[rows[i] for i in sorted({0, min(99,ticks-1),min(299,ticks-1),ticks-1})],
                births=sum(r['births'] for r in rows), deaths=sum(r['deaths'] for r in rows))
