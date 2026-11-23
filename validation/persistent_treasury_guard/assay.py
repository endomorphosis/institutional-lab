"""A stock-conserving grant rule with endogenous feedback across ticks."""
from collections import Counter
from itertools import permutations, product
import json

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedSocietyWorld, IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states, cohort_summary
from validation.treasury_admission_guard.assay import DESIGN, guard, room, commit_map
from validation.treasury_exit_readiness.assay import plan, pay

ARMS = ('baseline', 'unguarded', 'guarded')
FIELDS = ('person_moves', 'founder_meals', 'surviving_founders', 'final_living',
          'paid_food', 'closed_site_phases', 'grant_induced_closures',
          'governance_site_phases', 'closing_bank_food')


class PersistentWorld(IntegratedSocietyWorld):
    def __init__(self, *args, arm, cap, **kwargs):
        super().__init__(*args, **kwargs)
        self.arm = arm
        self.cap = cap
        self.policy_phases = []

    def _migration_phase(self):
        begin = room(self)
        stock = self.inventory()
        baseline = self.initial_inventory
        rng = _rng_states(self)
        grants = [] if self.arm == 'baseline' else plan(self, self.cap)
        if self.arm == 'guarded':
            food = {p.pid:p.food for p in self.living()}
            grants, _ = guard(grants, food, begin, self.config.admission_meal_reserve)
        receipt = pay(self, grants, 'treasury')
        after = room(self)
        if self.inventory() != stock or self.initial_inventory != baseline:
            raise ArithmeticError('Persistent policy must use only actual domestic stock')
        if self.arm == 'guarded' and any(after[g] < min(0,v) for g,v in begin.items()):
            raise ArithmeticError('Guard violated current-phase public floor')
        start = len(self.mechanism_events)
        result = super()._migration_phase()
        events = self.mechanism_events[start:]
        if room(self) != after or _rng_states(self) != rng:
            raise ArithmeticError('Unexpected score-bank or RNG change in migration phase')
        if stock-self.inventory() != sum(e['food_cost'] for e in events
                                         if e['event']=='migration_committed'):
            raise ArithmeticError('Migration loss is not paid transport')
        self.policy_phases.append(dict(
            opening=begin, after_grant=after, paid=sum(g['amount'] for g in grants),
            grant_receipt_sha256=_digest(receipt), moves=commit_map(events),
            governance={g:self.governance_funded(g) for g in begin},
            closing_banks={i:s['bank'] for i,s in enumerate(self.societies)}))
        return result


def run(environment, seed, regimes, *, horizon=None, cap=None, verify_baseline=False):
    if horizon is None:
        horizon = DESIGN['horizon']
    if cap is None:
        cap = DESIGN['per_bank_cap']
    if type(seed) is not int or type(horizon) is not int or not 1<=horizon<=12:
        raise ValueError('Invalid seed or horizon')
    if type(cap) is not int or not 0<=cap<=8 or environment not in DESIGN['environments']:
        raise ValueError('Unknown environment or site cap')
    if type(verify_baseline) is not bool:
        raise ValueError('Baseline verification flag must be boolean')
    cfg = IntegratedConfig(**dict(SETTINGS, environment=environment, horizon=horizon, exit_enabled=True))
    worlds = [PersistentWorld(seed=seed, config=cfg, regimes=regimes, arm=a, cap=cap) for a in ARMS]
    if len({w.initial_integrated_state_hash for w in worlds}) != 1:
        raise ArithmeticError('Policy opening states differ')
    if any(_rng_states(w)!=_rng_states(worlds[0]) for w in worlds):
        raise ArithmeticError('Policy opening streams differ')
    initial = sorted(p.pid for p in worlds[0].living())
    plain = IntegratedSocietyWorld(seed=seed, config=cfg, regimes=regimes) if verify_baseline else None
    first_rng_change = None
    for tick in range(1,horizon+1):
        for w in worlds:
            w.step()
            w.check()
        if plain is not None:
            plain.step()
            if worlds[0].report()!=plain.report() or _rng_states(worlds[0])!=_rng_states(plain):
                raise ArithmeticError('Persistent observer changed native baseline')
        streams = [_rng_states(w) for w in worlds]
        if first_rng_change is None and any(s!=streams[0] for s in streams[1:]):
            first_rng_change = tick
    results = {}
    for w in worlds:
        traces = w.policy_phases
        live = [p.pid for p in w.living()]
        cohort = cohort_summary(initial,w.observations,live,horizon)
        results[w.arm] = dict(
            person_moves=sum(len(p['moves']) for p in traces),
            founder_meals=cohort['initial_cohort_meals'],
            surviving_founders=cohort['surviving_initial_people'],
            final_living=len(live),
            paid_food=sum(p['paid'] for p in traces),
            closed_site_phases=sum(v<0 for p in traces for v in p['after_grant'].values()),
            grant_induced_closures=sum(p['opening'][g]>=0>v for p in traces for g,v in p['after_grant'].items()),
            governance_site_phases=sum(x for p in traces for x in p['governance'].values()),
            closing_bank_food=sum(traces[-1]['closing_banks'].values()),
            trace_sha256=_digest(traces), observation_sha256=_digest(w.observations))
    return dict(arms=results, first_closing_rng_divergence=first_rng_change)


def evaluate():
    cases = []
    totals = {a:Counter() for a in ARMS}
    for env,seed,regimes in product(DESIGN['environments'],DESIGN['seeds'],permutations(REGIMES)):
        out = run(env, seed, regimes, verify_baseline=True)
        for a in ARMS:
            totals[a].update({k:out['arms'][a][k] for k in FIELDS})
        cases.append(dict(environment=env, seed=seed, regimes=list(regimes), **out))
    return dict(schema='institutional-lab/persistent-treasury-guard/v1',
                seeds=DESIGN['seeds'], environments=DESIGN['environments'],
                horizon=DESIGN['horizon'], cap=DESIGN['per_bank_cap'],
                totals={a:dict(totals[a]) for a in ARMS},cases=cases,
                scope='Endogenous policy trajectories with equal, independently initialized random streams; '
                      'not matched future shocks, a welfare estimate or empirical evidence.')


if __name__ == '__main__':
    print(json.dumps(evaluate(),separators=(',',':')))
