"""Paired one-phase intervention, not a persistent capacity-policy rollout."""
from collections import Counter
from copy import deepcopy
from dataclasses import replace
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states
from .multilevel import REGIMES


def outcomes(world,start):
    events=world.mechanism_events[start:]
    requests=[e for e in events if e['event'] in ('migration_committed','migration_rejected')]
    moves=[dict(household=e['household'],origin=e['origin'],destination=e['destination'],food_cost=e['food_cost'])
           for e in requests if e['accepted']]
    return dict(requests=requests,moves=moves,household_moves=len(moves),
        person_moves=sum(len(e['household']) for e in moves),food_cost=sum(e['food_cost'] for e in moves),
        rejection_reasons=dict(sorted(Counter(e['reason'] for e in requests if not e['accepted']).items())),
        closing_locations={str(p.pid):p.group for p in world.living()},
        closing_food={str(p.pid):p.food for p in world.living()},
        closing_rng_sha256=_digest(_rng_states(world)))


def contrast(left,right):
    a={p:e['destination'] for e in left['moves'] for p in e['household']}
    b={p:e['destination'] for e in right['moves'] for p in e['household']}
    return dict(added_movers=sorted(b.keys()-a.keys()),lost_movers=sorted(a.keys()-b.keys()),
        switched_destinations=[dict(pid=p,baseline=a[p],expanded=b[p]) for p in sorted(a.keys()&b.keys()) if a[p]!=b[p]],
        person_move_difference=right['person_moves']-left['person_moves'],
        household_move_difference=right['household_moves']-left['household_moves'],
        food_cost_difference=right['food_cost']-left['food_cost'])


class CapacityInterventionWorld(IntegratedSocietyWorld):
    def __init__(self,*args,extra_seats=4,**kwargs):
        if type(extra_seats) is not int or not 0<=extra_seats<=8:raise ValueError('Extra seats must be integer0..8')
        super().__init__(*args,**kwargs)
        self.extra_seats=extra_seats;self.capacity_pairs=[]

    def _migration_phase(self):
        # Clone before frozen household/observation snapshots and processing begin.
        branches=[deepcopy(self,{id(self.technology):self.technology}) for _ in range(2)]
        start=len(self.mechanism_events);opening_rng=_digest(_rng_states(self))
        capacity=self.config.group_capacity
        branches[1].config=replace(branches[1].config,group_capacity=capacity+self.extra_seats)
        branches[1].mechanism_config=branches[1].config
        results=[]
        for branch in branches:
            # Explicit original method bypasses the instrument's phase override.
            IntegratedSocietyWorld._migration_phase(branch)
            results.append(outcomes(branch,start))
            if _digest(_rng_states(branch))!=opening_rng:raise ArithmeticError('Migration consumed random draws')
            branch.check()
        actual=super()._migration_phase()
        if outcomes(self,start)!=results[0]:raise ArithmeticError('Baseline clone differs from actual continuation')
        self.capacity_pairs.append(dict(tick=self.tick,baseline_capacity=capacity,
            expanded_capacity=capacity+self.extra_seats,opening_rng_sha256=opening_rng,
            baseline=results[0],expanded=results[1],difference=contrast(*results)))
        return actual


def run(*,seed=0,environment='abundant',ticks=12,extra_seats=4):
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=12:raise ValueError('Invalid seed or horizon')
    if environment not in ('abundant','constrained'):raise ValueError('Invalid environment')
    world=CapacityInterventionWorld(seed=seed,extra_seats=extra_seats,
        config=IntegratedConfig(**dict(SETTINGS,environment=environment,horizon=ticks,exit_enabled=True)),regimes=REGIMES)
    for _ in range(ticks):world.step();world.check()
    pairs=world.capacity_pairs
    return dict(seed=seed,environment=environment,ticks=ticks,extra_seats=extra_seats,
        baseline_observation_sha256=_digest(world.observations),pairs=pairs,
        totals={field:sum(p['difference'][field] for p in pairs) for field in
                ('person_move_difference','household_move_difference','food_cost_difference')},
        changed_move_phases=sum(p['baseline']['moves']!=p['expanded']['moves'] for p in pairs))


def controls():
    """One explicit favorable request after a genuinely funded physical tick.

    Preference evidence is deliberately constructed; it is not measured data.
    """
    settings=dict(SETTINGS,group_capacity=10,exit_enabled=False,horizon=2,maximum_age=100,
        fertility_probability_low=0.,fertility_probability_high=0.,conflict_enabled=False,
        resistance_enabled=False,distribution_cash_limit=0,private_tax_per_adult=4)
    base=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(**settings),regimes=REGIMES)
    base.step();base.check()
    household=next(h for h in base.households(0) if len(h)==1)
    claim,executive=base._migration_class(household[0])
    # Hold a strictly favorable matched-class signal fixed across all arms.
    base.observations=[dict(tick=1,pid=household[0],group=site,claimholder=claim,
        executive=executive,consumption=2,stock_change=change) for site,change in ((0,0),(1,4))]
    rows=[]
    for capacity in (10,11,12):
        world=deepcopy(base,{id(base.technology):base.technology})
        world.config=replace(world.config,exit_enabled=True,group_capacity=capacity)
        world.mechanism_config=world.config
        opening_rng=_rng_states(world);inventory=world.inventory()
        result=world.apply_migration(household,1,require_advantage=True)
        world.check()
        if _rng_states(world)!=opening_rng:raise ArithmeticError('Control consumed randomness')
        rows.append(dict(capacity=capacity,result=result,inventory_loss=inventory-world.inventory(),
            closing_location=world.people[household[0]].group))
    return dict(settings=settings,household=list(household),destination_occupied=10,
        destination_bank=base.societies[1]['bank'],governance_funded=[base.governance_funded(i) for i in (0,1)],
        constructed_preference_observations=base.observations,arms=rows,
        scope='Single explicit request, not a migration-phase trajectory; matched-class preference evidence is constructed. '
              'Baseline physical tick, governance funding, private holdings and payment are actual engine state.')


def evaluate():
    report=dict(schema='institutional-lab/migration-capacity-intervention/v1',settings=SETTINGS,
        regimes=list(REGIMES),controls=controls(),cases=[run(seed=s,environment=e) for e in ('abundant','constrained') for s in (0,1)],
        scope='Paired actual migration-phase opening states;32 versus36 seats at each receiving site, unchanged order/preferences/payment/governance. '
              'Only baseline path continues; expanded branches terminate after one phase. Sums across baseline-conditioned phases are not a persistent-policy trajectory. '
              'Synthetic within-model intervention, not an empirical estimate, welfare or owner-loss effect.')
    return json.loads(json.dumps(report))

if __name__=='__main__':print(json.dumps(evaluate(),separators=(',',':')))
