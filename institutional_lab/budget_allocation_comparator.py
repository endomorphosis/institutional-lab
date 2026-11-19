"""Same escrow/timing, alternative lowest-private-stock allocation rule."""
from copy import deepcopy
from collections import Counter
import json
from .budgeted_migration_policy import BudgetWorld
from .integrated_society import IntegratedConfig
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states,cohort_summary
from .multilevel import REGIMES


class StockBudgetWorld(BudgetWorld):
    def _release(self):
        opening=self.external_remaining;inventory=self.inventory();initial=self.initial_inventory
        token=self.external_journal.begin(dict(self._accounts(),external_escrow=opening))
        allocations=Counter();people=self.living()
        for _ in range(min(opening,self.release_limit) if people else 0):
            person=min(people,key=lambda p:(p.food,p.pid))
            person.food+=1;allocations[person.pid]+=1;self.external_remaining-=1
        grants=[]
        for pid,amount in sorted(allocations.items()):
            account='person:'+str(pid);grants.append(dict(account=account,amount=amount))
            self.external_journal.record(self.tick,'external_escrow',account,amount,'finite_lowest_stock_release')
        released=opening-self.external_remaining;self.initial_inventory+=released
        self.external_journal.reconcile(token,dict(self._accounts(),external_escrow=self.external_remaining),tick=self.tick,phase='finite_budget_release')
        self.budget_history.append(dict(tick=self.tick,escrow_before=opening,escrow_after=self.external_remaining,
            release_limit=self.release_limit,released=released,grants=grants,
            inventory_before=inventory,inventory_after=self.inventory(),
            initial_inventory_before=initial,initial_inventory_after=self.initial_inventory))
        if self.inventory()!=inventory+released or self.external_remaining+sum(r['released'] for r in self.budget_history)!=self.external_budget:
            raise ArithmeticError('Stock allocation conservation failed')
        self.check()


def run_pair(seed=0,environment='abundant',ticks=12,budget=120):
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=24:raise ValueError('Invalid seed/ticks')
    if environment not in ('abundant','constrained'):raise ValueError('Invalid environment')
    base=BudgetWorld(seed=seed,external_budget=budget,config=IntegratedConfig(**dict(SETTINGS,environment=environment,horizon=ticks,exit_enabled=True)),regimes=REGIMES)
    founders=tuple(p.pid for p in base.living());initial=base.initial_inventory
    worlds=[deepcopy(base,{id(base.technology):base.technology}) for _ in range(2)]
    # Same initialized object state; only release-rule dispatch differs.
    worlds[1].__class__=StockBudgetWorld
    initial_rng=_rng_states(base)
    if any(_rng_states(w)!=initial_rng or any(getattr(w,n) is getattr(base,n) for n in initial_rng) for w in worlds):
        raise ArithmeticError('Initial stream mismatch')
    histories=[[],[]];first_rng=None
    for tick in range(1,ticks+1):
        for i,w in enumerate(worlds):
            w.step();w.check()
            if w.inventory()+sum(w.outflows.values())+w.external_remaining!=initial+w.growth_total+budget:
                raise ArithmeticError('Combined escrow conservation failed')
            histories[i].append(dict(tick=tick,meals=sum(r['consumption'] for r in w.observations if r['tick']==tick),
                living=len(w.living()),founder_survivors=sum(w.people[p].alive for p in founders),
                release=w.budget_history[-1]['released'],escrow=w.external_remaining))
        if first_rng is None and _rng_states(worlds[0])!=_rng_states(worlds[1]):first_rng=tick
    arms=[]
    for label,w in zip(('readiness','lowest_private_stock'),worlds):
        moves=[e for e in w.mechanism_events if e['event']=='migration_committed']
        arms.append(dict(rule=label,released=budget-w.external_remaining,unused_escrow=w.external_remaining,
            grant_history=w.budget_history,journal_sha256=_digest(w.external_journal.report()),
            cohort=cohort_summary(founders,w.observations,[p.pid for p in w.living()],ticks),
            total_meals=sum(r['consumption'] for r in w.observations),final_living=len(w.living()),
            person_moves=sum(len(e['household']) for e in moves),household_moves=len(moves),
            transport_food=sum(e['food_cost'] for e in moves),final_inventory=w.inventory(),
            growth=w.growth_total,outflows=dict(w.outflows),observation_sha256=_digest(w.observations),
            final_rng_sha256=_digest(_rng_states(w))))
    return dict(seed=seed,environment=environment,ticks=ticks,budget=budget,initial_inventory=initial,
        common_initial_rng_sha256=_digest(initial_rng),first_closing_rng_divergence=first_rng,
        matched_release_schedule=[r['release'] for r in histories[0]]==[r['release'] for r in histories[1]],
        arms=arms,trajectories=histories,
        stock_minus_readiness={f:arms[1][f]-arms[0][f] for f in ('person_moves','household_moves','transport_food','total_meals','final_living','final_inventory')},
        founder_differences={f:arms[1]['cohort'][f]-arms[0]['cohort'][f] for f in ('initial_cohort_meals','surviving_initial_people')})


def evaluate():
    result=dict(schema='institutional-lab/budget-allocation-comparator/v1',settings=SETTINGS,initial_regimes=list(REGIMES),
        budget=120,release_limit=20,ticks=12,cases=[run_pair(s,e) for e in ('abundant','constrained') for s in (0,1)],
        scope='Same finite escrow and release cap; match actual timing before interpreting equal-dose comparisons. '
              'Lowest-private-food person gets next unit, PID tie; ordinary stock not forced consumption or migration prohibition. '
              'Persistent endogenous trajectories; no natural mediation, empirical welfare or optimal opportunity-cost estimate.')
    return json.loads(json.dumps(result))

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
