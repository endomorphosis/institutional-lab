"""Same-state capacity/public/private readiness factorial with declared grants."""
from copy import deepcopy
from dataclasses import replace
from itertools import product
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .integrated_ledger import AdapterLedger
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states
from .multilevel import REGIMES
from .migration_capacity_intervention import outcomes,contrast

ARMS=tuple(product((False,True),repeat=3))  # capacity, public, private


def fund(world,public,private):
    """Declared external endowment, not internally generated food or borrowing.

    Rebase the conservation initial inventory by exactly the grant. Keep a
    separate balanced journal with an explicitly endowed outside source account.
    """
    if type(public) is not bool or type(private) is not bool:raise ValueError('Boolean grant toggles required')
    original=world.initial_inventory;inventory=world.inventory()
    grants=[];reserve=world.config.admission_meal_reserve
    # Universal guarantees deliberately exceed some actual applicants' needs.
    if private:
        for p in sorted(world.living(),key=lambda p:p.pid):
            floor=reserve+(world.config.movement_fee_per_adult if p.age>=world.config.maturity else 0)
            amount=max(0,floor-p.food)
            if amount:grants.append(dict(account='person:'+str(p.pid),amount=amount))
    public_floor=world.config.treasury_reserve+world.config.governance_food+reserve*len(world.living())
    if public:
        for i,s in enumerate(world.societies):
            amount=max(0,public_floor-s['bank'])
            if amount:grants.append(dict(account='bank:'+str(i),amount=amount))
    total=sum(g['amount'] for g in grants)
    journal=AdapterLedger();opening=dict(world._accounts(),external_endowment=total)
    token=journal.begin(opening)
    for g in grants:
        kind,ident=g['account'].split(':')
        if kind=='person':world.people[int(ident)].food+=g['amount']
        else:world.societies[int(ident)]['bank']+=g['amount']
        journal.record(world.tick,'external_endowment',g['account'],g['amount'],'declared_readiness_endowment')
    journal.reconcile(token,dict(world._accounts(),external_endowment=0),tick=world.tick,phase='experimental_endowment')
    world.initial_inventory+=total
    if world.inventory()!=inventory+total:raise ArithmeticError('Grant inventory mismatch')
    world.check()
    return dict(total=total,private=sum(g['amount'] for g in grants if g['account'].startswith('person:')),
        public=sum(g['amount'] for g in grants if g['account'].startswith('bank:')),
        public_floor=public_floor,private_meal_floor=reserve,adult_transport_allowance=world.config.movement_fee_per_adult,
        initial_inventory_before=original,initial_inventory_after=world.initial_inventory,
        inventory_before=inventory,inventory_after=world.inventory(),grants=grants,
        balanced_journal_sha256=_digest(journal.report()))


def compact(world,start):
    raw=outcomes(world,start)
    return {k:v for k,v in raw.items() if k not in ('requests','closing_locations','closing_food')} | dict(
        request_count=len(raw['requests']),request_sha256=_digest(raw['requests']),
        closing_locations_sha256=_digest(raw['closing_locations']),closing_food_sha256=_digest(raw['closing_food']))


def effects(arms,field):
    values={tuple(a['toggles']):a['outcome'][field] for a in arms}
    # All contrasts in native move/food units, not ratios or statistical effects.
    contrasts=[]
    for axis,name in enumerate(('capacity','public','private')):
        others=[i for i in range(3) if i!=axis]
        for fixed in product((False,True),repeat=2):
            lo=[False]*3;hi=[False]*3
            for i,v in zip(others,fixed):lo[i]=hi[i]=v
            hi[axis]=True
            contrasts.append(dict(factor=name,other_factors=list(fixed),difference=values[tuple(hi)]-values[tuple(lo)]))
    interaction=sum(((-1)**(3-sum(key)))*value for key,value in values.items())
    return dict(conditional_differences=contrasts,three_way_interaction=interaction)


class ReadinessWorld(IntegratedSocietyWorld):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.readiness_phases=[]

    def _migration_phase(self):
        start=len(self.mechanism_events);opening_rng=_digest(_rng_states(self));arms=[]
        for capacity,public,private in ARMS:
            world=deepcopy(self,{id(self.technology):self.technology})
            world.config=replace(world.config,group_capacity=self.config.group_capacity+(4 if capacity else 0))
            world.mechanism_config=world.config
            funding=fund(world,public,private)
            before_inventory=world.inventory();before_cost=world.outflows['migration']
            IntegratedSocietyWorld._migration_phase(world)
            world.check();result=compact(world,start)
            if before_inventory-world.inventory()!=world.outflows['migration']-before_cost:
                raise ArithmeticError('Phase inventory loss is not migration expenditure')
            if _digest(_rng_states(world))!=opening_rng:raise ArithmeticError('Migration used randomness')
            arms.append(dict(toggles=[capacity,public,private],funding=funding,outcome=result))
        result=super()._migration_phase()
        if compact(self,start)!=arms[0]['outcome']:raise ArithmeticError('Baseline branch differs')
        for arm in arms:arm['versus_baseline']=contrast(arms[0]['outcome'],arm['outcome'])
        self.readiness_phases.append(dict(tick=self.tick,opening_rng_sha256=opening_rng,arms=arms,
            effects={f:effects(arms,f) for f in ('person_moves','household_moves','food_cost')}))
        return result


def run(seed,environment,ticks=12):
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=12:raise ValueError('Invalid seed/ticks')
    if environment not in ('abundant','constrained'):raise ValueError('Invalid environment')
    world=ReadinessWorld(seed=seed,config=IntegratedConfig(**dict(SETTINGS,environment=environment,horizon=ticks,exit_enabled=True)),regimes=REGIMES)
    for _ in range(ticks):world.step();world.check()
    return dict(seed=seed,environment=environment,baseline_observation_sha256=_digest(world.observations),phases=world.readiness_phases)


def evaluate():
    result=dict(schema='institutional-lab/migration-readiness-factorial/v1',settings=SETTINGS,regimes=list(REGIMES),
        toggle_order=['capacity','public','private'],ticks=12,cases=[run(s,e) for e in ('abundant','constrained') for s in (0,1)],
        scope='One-phase baseline-state-conditioned factorial. External grants explicitly endow current stock and rebase conservation inventory; not harvest, loans or waived rules. '
              'Public floor covers all living-person buffers at each site; private floor covers own arrival reserve plus adult transport. '
              'Prior governance funding and observed preferences remain unchanged. Branches terminate after phase; no empirical or persistent-policy effect.')
    return json.loads(json.dumps(result))

if __name__=='__main__':print(json.dumps(evaluate(),separators=(',',':')))
