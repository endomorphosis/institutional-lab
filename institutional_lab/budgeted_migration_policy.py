"""Persistent finite external escrow, with capped deterministic readiness grants."""
from copy import deepcopy
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .integrated_ledger import AdapterLedger
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states,cohort_summary
from .multilevel import REGIMES


class BudgetWorld(IntegratedSocietyWorld):
    def __init__(self,*args,external_budget=0,release_limit=20,**kwargs):
        if type(external_budget) is not int or not 0<=external_budget<=1000:raise ValueError('Budget must be integer0..1000')
        if type(release_limit) is not int or not 1<=release_limit<=100:raise ValueError('Release limit must be integer1..100')
        super().__init__(*args,**kwargs)
        self.external_budget=external_budget;self.external_remaining=external_budget
        self.release_limit=release_limit;self.budget_history=[];self.external_journal=AdapterLedger()

    def _release(self):
        opening=self.external_remaining;available=min(opening,self.release_limit)
        inventory=self.inventory();initial=self.initial_inventory
        token=self.external_journal.begin(dict(self._accounts(),external_escrow=opening))
        grants=[];reserve=self.config.admission_meal_reserve
        needs=[]
        # Stable PID order prioritizes older IDs, not random or equal allocation.
        for p in sorted(self.living(),key=lambda p:p.pid):
            target=reserve+(self.config.movement_fee_per_adult if p.age>=self.config.maturity else 0)
            needs.append(('person',p.pid,max(0,target-p.food)))
        # Conservative common treasury floor, but the finite budget may not reach it.
        floor=self.config.treasury_reserve+self.config.governance_food+reserve*len(self.living())
        for site in sorted(range(3),key=lambda s:(s-self.tick)%3):
            needs.append(('bank',site,max(0,floor-self.societies[site]['bank'])))
        for kind,ident,need in needs:
            amount=min(need,available)
            if not amount:continue
            if kind=='person':self.people[ident].food+=amount
            else:self.societies[ident]['bank']+=amount
            available-=amount;self.external_remaining-=amount
            account=kind+':'+str(ident)
            grants.append(dict(account=account,amount=amount,requested=need))
            self.external_journal.record(self.tick,'external_escrow',account,amount,'finite_readiness_release')
        released=opening-self.external_remaining
        self.initial_inventory+=released
        self.external_journal.reconcile(token,dict(self._accounts(),external_escrow=self.external_remaining),tick=self.tick,phase='finite_budget_release')
        if self.inventory()!=inventory+released:raise ArithmeticError('Release inventory mismatch')
        self.budget_history.append(dict(tick=self.tick,escrow_before=opening,escrow_after=self.external_remaining,
            release_limit=self.release_limit,released=released,grants=grants,
            public_floor=floor,inventory_before=inventory,inventory_after=self.inventory(),
            initial_inventory_before=initial,initial_inventory_after=self.initial_inventory))
        if self.external_remaining+sum(r['released'] for r in self.budget_history)!=self.external_budget:
            raise ArithmeticError('Escrow budget mismatch')
        self.check()

    def _migration_phase(self):
        self._release()
        return super()._migration_phase()


def run_pair(seed=0,environment='abundant',ticks=12,budget=120):
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=24:raise ValueError('Invalid seed/ticks')
    if environment not in ('abundant','constrained'):raise ValueError('Invalid environment')
    base=BudgetWorld(seed=seed,config=IntegratedConfig(**dict(SETTINGS,environment=environment,horizon=ticks,exit_enabled=True)),regimes=REGIMES,external_budget=budget)
    founders=tuple(p.pid for p in base.living());original_initial=base.initial_inventory
    worlds=[deepcopy(base,{id(base.technology):base.technology}) for _ in range(2)]
    worlds[0].external_budget=worlds[0].external_remaining=0
    initial_rng=_rng_states(base)
    if any(_rng_states(w)!=initial_rng or any(getattr(w,n) is getattr(base,n) for n in initial_rng) for w in worlds):
        raise ArithmeticError('Independent identical initial RNG streams required')
    first_rng=None;trajectory=[[],[]]
    for tick in range(1,ticks+1):
        for i,w in enumerate(worlds):
            w.step();w.check()
            trajectory[i].append(dict(tick=tick,living=len(w.living()),
                founder_survivors=sum(w.people[p].alive for p in founders),
                meals=sum(r['consumption'] for r in w.observations if r['tick']==tick),
                inventory=w.inventory(),escrow_remaining=w.external_remaining,
                cumulative_released=sum(r['released'] for r in w.budget_history)))
            # Include outside escrow in the combined-stock conservation identity.
            if w.inventory()+sum(w.outflows.values())+w.external_remaining!=original_initial+w.growth_total+w.external_budget:
                raise ArithmeticError('Combined world-plus-escrow conservation failed')
        if first_rng is None and _rng_states(worlds[0])!=_rng_states(worlds[1]):first_rng=tick
    arms=[]
    for w in worlds:
        events=[e for e in w.mechanism_events if e['event']=='migration_committed']
        arms.append(dict(budget=w.external_budget,unused_escrow=w.external_remaining,
            released=sum(r['released'] for r in w.budget_history),
            private_released=sum(g['amount'] for r in w.budget_history for g in r['grants'] if g['account'].startswith('person:')),
            public_released=sum(g['amount'] for r in w.budget_history for g in r['grants'] if g['account'].startswith('bank:')),
            budget_history=w.budget_history,journal_sha256=_digest(w.external_journal.report()),
            cohort=cohort_summary(founders,w.observations,[p.pid for p in w.living()],ticks),
            household_moves=len(events),person_moves=sum(len(e['household']) for e in events),
            transport_food=sum(e['food_cost'] for e in events),
            total_meals=sum(r['consumption'] for r in w.observations),final_living=len(w.living()),
            final_world_inventory=w.inventory(),growth=w.growth_total,outflows=dict(w.outflows),
            observation_sha256=_digest(w.observations),final_rng_sha256=_digest(_rng_states(w))))
    return dict(seed=seed,environment=environment,ticks=ticks,initial_world_inventory=original_initial,
        common_initial_rng_sha256=_digest(initial_rng),first_closing_rng_divergence=first_rng,
        arms=arms,trajectories=trajectory,
        policy_minus_baseline={field:arms[1][field]-arms[0][field] for field in
            ('person_moves','household_moves','transport_food','total_meals','final_living','final_world_inventory')},
        founder_differences={field:arms[1]['cohort'][field]-arms[0]['cohort'][field] for field in
            ('initial_cohort_meals','surviving_initial_people')})


def evaluate():
    result=dict(schema='institutional-lab/budgeted-migration-policy/v1',settings=SETTINGS,initial_regimes=list(REGIMES),
        budget=120,release_limit=20,ticks=12,cases=[run_pair(s,e) for e in ('abundant','constrained') for s in (0,1)],
        scope='Persistent finite external escrow, private PID-priority then rotating-site public readiness; no refill, free external resource opportunity cost unmodeled. '
              'Same initial engine/RNG state; later endogenous histories and RNG consumption may diverge. '
              'Actual subsidy stock changes enter later migration observations. Fixed-founder meals/survival not utility or empirical welfare; entrants unmatched.')
    return json.loads(json.dumps(result))

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
