"""Exact observation checks; no model choices, forecasts or utility optimization."""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from fractions import Fraction as F
from .state import require


def people_state(w):
    return {pid:dict(age=p.age,group=p.group,alive=p.alive,food=p.food,hunger=p.hunger,nutrition=p.nutrition,parents=list(p.parents)) for pid,p in w.people.items()}


def food_stocks(w):
    escrow=[sum(pool.values()) for pool in w.claim_escrow]
    treaty=[sum(t['escrow'].get(i,0) for t in w.treaties) for i in range(3)]
    physical=[sum(p.food for p in w.people.values() if p.group==i)+w.societies[i]['bank']+escrow[i]+treaty[i] for i in range(3)]
    available=[sum(p.food for p in w.living(group=i))+w.societies[i]['bank'] for i in range(3)]
    require(sum(physical)==w.inventory()-sum(g['biomass'] for g in w.groups),'site edible attribution')
    return dict(physical=physical,available=available,claim_escrow=escrow,treaty_escrow=treaty)


def capture(w):
    return dict(tick=w.tick,people=people_state(w),food=food_stocks(w),banks=[s['bank'] for s in w.societies],
        biomass=[g['biomass'] for g in w.groups],resources=deepcopy(w.resource_states),
        inventory=w.inventory(),growth=w.growth_total,outflows=dict(w.outflows),allowances=list(w.operating_budgets),
        executives=list(w.executives),claims=[asdict(b) for b in w.claim_books],
        mechanism=len(w.mechanism_events),reproductive=len(w.reproductive_events),circular=len(w.circular_events),conflict=len(w.conflict_events))


def row(w,b):
    require(w.tick==b['tick']+1,'nonconsecutive tick')
    me=w.mechanism_events[b['mechanism']:];re=w.reproductive_events[b['reproductive']:];ce=w.circular_events[b['circular']:]
    births=[e for e in re if e['event']=='birth'];after=people_state(w)
    require(set(after)-set(b['people'])=={e['pid'] for e in births},'person injection/deletion')
    for e in births:
        p=after[e['pid']]
        require(p['parents']==e['parents'] and p['age']==0 and e['cost']==4 and e['endowment']==0,'ordinary birth provenance')
        require(all(pid in b['people'] and b['people'][pid]['alive'] for pid in e['parents']),'birth parent provenance')
    out={k:v-b['outflows'].get(k,0) for k,v in w.outflows.items()}
    require(w.inventory()-b['inventory']+sum(out.values())==w.growth_total-b['growth'],'global physical food conservation')
    require(sum(e['amount'] for e in re if e['event']=='regrowth')==w.growth_total-b['growth'],'unnamed influx')
    require(out['reproduction']==sum(e['cost'] for e in births),'ordinary birth debit')
    flows=[e for e in me if e['event']=='personal_food_flow'];net=Counter()
    for e in flows:net[e['pid']]+=e['credit']-e['debit']
    for pid,p in after.items():require(b['people'].get(pid,{}).get('food',0)+net[pid]==p['food'],'individual food flow')
    require(all(pid in after for pid in net),'flow to untracked person')
    commits=[e for e in ce if e['event']=='plan_committed'];gov=[e for e in ce if e['event']=='governance_committed'];rejected=[e for e in ce if e['event']=='plan_rejected']
    requests=[e for e in ce if e['event']=='governance_request'];require(len(requests)==1 and requests[0]['accepted']==(not rejected),'atomic request')
    require(not rejected or not(commits or gov),'partial rejected transaction')
    plan=w._opening_plan;expected=set();private=Counter();bank=Counter()
    def reserve(pid,group=None):
        p=b['people'][pid]
        require(pid not in expected and p['alive'] and p['age']>=w.config.maturity and p['hunger']<2 and (group is None or p['group']==group),'invalid or duplicate worker')
        expected.add(pid)
    def funding(sources,gi):
        for pid,n in sources:
            if pid is None:bank[gi]+=n
            else:
                require(b['people'][pid]['alive'] and b['people'][pid]['group']==gi,'food source access')
                private[pid]+=n
    if not rejected:
        for assignment in plan.care:reserve(assignment.caregiver)
        for assignment in plan.governance:
            for pid in assignment.workers:reserve(pid,assignment.group)
            funding(assignment.food_sources,assignment.group)
        for assignment in plan.sites:
            for pid in assignment.workers:reserve(pid,assignment.group)
            funding(assignment.food_sources,assignment.group)
    require(w.circular_reserved==expected,'worker reservation mismatch')
    require(all(b['people'][pid]['food']>=n+2 for pid,n in private.items()) and all(b['banks'][i]>=n for i,n in bank.items()),'preharvest aggregate funding')
    require(not expected.intersection(e['pid'] for e in re if e['event']=='harvest'),'double work')
    require(out['circular_process']==sum(e['food'] for e in commits) and out['governance_activity']==sum(e['food'] for e in gov),'unfunded real costs')
    food=food_stocks(w);sites=[]
    for gi,state in enumerate(w.resource_states):
        old=b['resources'][gi];paid=[e for e in commits if e['group']==gi];gr=[e for e in gov if e['group']==gi]
        require(state.cumulative_used-old.cumulative_used==sum(F(e['energy']) for e in paid),'exact used energy')
        require(state.initial_energy+state.cumulative_delivered==state.storage+state.available_energy+state.cumulative_used+state.cumulative_spill,'energy balance')
        require(state.cumulative_delivered==w.tick*w.technology.delivered_energy and state.heat_rejected==state.cumulative_used,'energy source/heat')
        require(sum(getattr(state,k) for k in ('virgin','extracted','refined','scrap','dispersed','inaccessible'))+sum(e.mass for e in state.equipment)==state.initial_mass==6,'material balance')
        assignments=[x for x in plan.sites if x.group==gi]
        if paid:
            require(len(paid)==len(assignments)==1,'industrial receipt count')
            costs={k:sum(o.quantity*getattr(w.technology.recipes[o.operation],k) for o in assignments[0].resources.orders) for k in ('energy','labor','food')}
            require(all(F(paid[0][k])==v for k,v in costs.items()),'actual recipe bill')
        allocation=[e for e in ce if e['event']=='service_allocation' and e['group']==gi]
        require(len(allocation)==len(paid),'paid service receipt')
        for e in allocation:
            require(0<=e['allocated']<=e['paid']<=20 and e['unused']==e['paid']-e['allocated'],'service budget')
            require(e['paid']==sum(o.quantity for o in assignments[0].resources.orders if o.operation=='operate'),'operation token charge')
        harvest=[e for e in re if e['event']=='harvest' and e['group']==gi]
        gross=sum(e['amount'] for e in harvest);effort=sum(min(1,e['amount']) for e in harvest)
        growth=sum(e['amount'] for e in re if e['event']=='regrowth' and e['group']==gi)
        meals=sum(e['amount'] for e in me if e['event']=='consumption' and e['group']==gi)
        birthcost=sum(e['cost'] for e in births if e['group']==gi)
        industry=sum(e['food'] for e in paid);governance=sum(e['food'] for e in gr)
        moving=sum(e['food_cost'] for e in me if e['event']=='migration_committed' and e['origin']==gi)
        external=0;portable=0
        for e in me:
            if e['event'] in ('dividend','claim_escrow_release','executive_stipend','executive_diversion','resident_rebate','basic_meal_allocation','birth_allowance') and 'destination_group' in e and 'amount' in e:
                require(e.get('transfer_cost',0)==0,'unmodeled transfer cost')
                external+=e['amount']*(int(e['destination_group']==gi)-int(e['group']==gi))
            if e['event']=='migration_committed':
                amount=sum(e['portable_food_after'].values())
                require(sum(e['portable_food_before'].values())-amount==e['food_cost'],'portable food/movement expense')
                portable+=amount*(int(e['destination']==gi)-int(e['origin']==gi))
        delta=gross-effort-meals-birthcost-industry-governance-moving+external+portable
        require(food['physical'][gi]-b['food']['physical'][gi]==delta,'site physical edible movement/transfer balance')
        require(w.groups[gi]['biomass']-b['biomass'][gi]==growth-gross,'site biomass balance')
        accrual=[e for e in me if e['event']=='resource_surplus_accrual' and e['group']==gi]
        require(len(accrual)==1 and accrual[0]['delta']==gross-effort-meals-birthcost-industry-governance,'signed surplus accrual')
        settlement=[e for e in me if e['event']=='residual_settlement' and e['group']==gi]
        allocated=sum(e['budget_allocated'] for e in settlement)
        for e in settlement:
            require(e['available_before']==min(max(e['budget_before'],0),max(e['bank_before']-4,0)) and e['budget_allocated']<=e['available_before'],'settlement funding limits')
            require(e['budget_allocated']==e['stipend']+e['diversion_paid']+e['rebate_paid']+e['dividend_block'],'discretionary debit')
            require(e['dividend_block']==e['dividends_paid']+e['dividends_escrowed'],'dividend block/escrow')
        require(w.operating_budgets[gi]==b['allowances'][gi]+accrual[0]['delta']-allocated-moving,'signed allowance carry')
        sites.append(dict(group=gi,gross_harvest=gross,effort=effort,maintenance=meals,birth_cost=birthcost,industrial_food=industry,governance_food=governance,movement_food=moving,cross_site_financial=external,portable_food_net=portable,edible_delta=delta,
            governance_workers=[pid for e in gr for pid in e['workers']],industry_workers=[pid for e in paid for pid in e['workers']],harvest_workers=[e['pid'] for e in harvest],
            care_workers=[x.caregiver for x in w.circular_care if b['people'][x.caregiver]['group']==gi],service=allocation))
    require(sum(s['maintenance'] for s in sites)==out['maintenance'] and sum(s['movement_food'] for s in sites)==out['migration'],'site meal/movement global ledger')
    return dict(tick=w.tick,people_before=b['people'],people_after=after,food_before=b['food'],food=food,biomass=[g['biomass'] for g in w.groups],banks=[s['bank'] for s in w.societies],
        inventory=w.inventory(),growth=w.growth_total-b['growth'],outflows=out,resources=[s.report() for s in w.resource_states],allowances=list(w.operating_budgets),
        executives_before=b['executives'],executives_after=list(w.executives),claims_before=b['claims'],claims_after=[asdict(book) for book in w.claim_books],
        claim_escrow=deepcopy(w.claim_escrow),sites=sites,opening_plan=asdict(plan),control_plan=w.control_plans[-1],
        mechanism_events=me,reproductive_events=re,circular_events=ce,conflict_events=w.conflict_events[b['conflict']:],invariants_pass=True)
