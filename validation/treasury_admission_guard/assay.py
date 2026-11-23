"""Protect public admission from local grants on held-out financing trajectories."""
from collections import Counter
from copy import deepcopy
from itertools import groupby, permutations, product
import json
from pathlib import Path

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.treasury_exit_readiness.assay import pay, plan

DESIGN = json.loads(Path(__file__).with_name('design.json').read_text())
ARMS = tuple(DESIGN['arms'])


def guard(grants, food, room, buffer):
    """Drop all lines of any over-budget household. Inputs are opening stocks."""
    remaining = {site:max(0, value) for site,value in room.items()}
    kept, skipped = [], []
    for (_, bank), group in groupby(grants, key=lambda g: (tuple(g['household']),g['payer'])):
        block = list(group)
        leakage = sum(g['amount'] - min(g['amount'], max(0,buffer-food[g['pid']])) for g in block)
        if leakage <= remaining[bank]:
            remaining[bank] -= leakage
            kept.extend(block)
        else:
            skipped.extend(block)
    return kept, skipped


def need(world, site):
    b = world.config.admission_meal_reserve
    return sum(max(0,b-p.food) for p in world.living(group=site))


def room(world):
    fixed = world.config.treasury_reserve + world.config.governance_food
    return {g:s['bank']-fixed-need(world,g) for g,s in enumerate(world.societies)}


def commit_map(events):
    moves = {}
    for e in events:
        if e['event'] != 'migration_committed':
            continue
        for p in e['household']:
            if p in moves:
                raise ArithmeticError('Duplicate movement in one phase')
            moves[p] = e['destination']
    return moves


class GuardWorld(IntegratedSocietyWorld):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.phase_trace = []

    def _migration_phase(self):
        opening = room(self)
        buffer = self.config.admission_meal_reserve
        food = {p.pid:p.food for p in self.living()}
        raw = plan(self, DESIGN['per_bank_cap'])
        guarded, skipped = guard(raw, food, opening, buffer)
        rng = _rng_states(self)
        start = len(self.mechanism_events)
        record = dict(tick=self.tick, opening=opening, raw=raw, guarded_grants=guarded, skipped=skipped)
        credited = {}
        for which, grants, source in (('unguarded',raw,'treasury'), ('guarded',guarded,'treasury'),
                                     ('matched_outside',guarded,'external')):
            fork = deepcopy(self, {id(self.technology):self.technology, id(self.phase_trace):[]})
            pay(fork, grants, source)
            credited[which] = {p.pid:p.food for p in fork.living()}
            post = room(fork)
            if which == 'guarded' and any(post[g] < min(0,x) for g,x in opening.items()):
                raise ArithmeticError('Guard lowered a negative margin or closed a funded gate')
            inv = fork.inventory()
            IntegratedSocietyWorld._migration_phase(fork)
            events = fork.mechanism_events[start:]
            if room(fork) != post or _rng_states(fork) != rng:
                raise ArithmeticError('Migration changed public threshold or RNG')
            costs = sum(e['food_cost'] for e in events if e['event']=='migration_committed')
            if inv-fork.inventory() != costs:
                raise ArithmeticError('Migration stock loss diverges from actual transport cost')
            fork.check()
            record[which] = dict(post=post, moves=commit_map(events))
        if credited['guarded'] != credited['matched_outside']:
            raise ArithmeticError('Outside comparison changed grant incidence')
        result = super()._migration_phase()
        if room(self) != opening or _rng_states(self) != rng:
            raise ArithmeticError('Control changed gate or RNG')
        record['baseline'] = dict(post=opening,moves=commit_map(self.mechanism_events[start:]))
        self.phase_trace.append(record)
        return result


def run(environment, seed, regimes, horizon=None):
    if horizon is None:
        horizon = DESIGN['horizon']
    cfg = IntegratedConfig(**dict(SETTINGS, environment=environment, horizon=horizon, exit_enabled=True))
    world = GuardWorld(seed=seed, config=cfg, regimes=regimes)
    plain = IntegratedSocietyWorld(seed=seed, config=cfg, regimes=regimes)
    for _ in range(horizon):
        world.step()
        plain.step()
        if world.report() != plain.report() or _rng_states(world) != _rng_states(plain):
            raise ArithmeticError('Audit changed the native continuation')
    return world.phase_trace


def summary(rows):
    out = Counter()
    for p in rows:
        out['raw_food'] += sum(g['amount'] for g in p['raw'])
        out['guarded_food'] += sum(g['amount'] for g in p['guarded_grants'])
        out['skipped_household_phases'] += len({tuple(g['household']) for g in p['skipped']})
        for arm in ARMS:
            out[arm+'_moves'] += len(p[arm]['moves'])
            out[arm+'_closures'] += sum(v >= 0 > p[arm]['post'][g] for g,v in p['opening'].items())
        left, right = p['unguarded']['moves'], p['guarded']['moves']
        out['guard_added'] += len(right.keys()-left.keys())
        out['guard_lost'] += len(left.keys()-right.keys())
        out['guard_rerouted'] += sum(left[i]!=right[i] for i in left.keys() & right.keys())
    return dict(sorted(out.items()))


def evaluate():
    all_rows = []
    cases = []
    for env, seed, regimes in product(DESIGN['environments'], DESIGN['seeds'], permutations(REGIMES)):
        rows = run(env, seed, regimes)
        all_rows.extend(rows)
        cases.append(dict(env=env,seed=seed,regimes=list(regimes),metrics=summary(rows)))
    return dict(schema='institutional-lab/treasury-admission-guard/v1', design=DESIGN,
                phases=len(all_rows), trace_sha256=_digest(all_rows),
                pooled=summary(all_rows), cases=cases)


if __name__ == '__main__':
    print(json.dumps(evaluate(), separators=(',', ':')))
