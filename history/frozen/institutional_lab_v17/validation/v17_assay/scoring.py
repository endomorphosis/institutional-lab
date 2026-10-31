"""Receipt-only objectives and deterministic authorizations; no world rollouts."""
from fractions import Fraction as F
from dataclasses import asdict
from institutional_lab.claims_finance import resident_value,owner_value,gross_owner_value,claim_slot_value,executive_value
from .state import require


def actors_at_decision(w):
    return dict(tick=w.tick,executives=list(w.executives),
        electorate=[[p.pid for p in sorted(w.living(group=i,adult=True),key=lambda p:p.pid)] for i in range(3)],
        initial_people={p.pid:dict(age=p.age,group=p.group,food=p.food,alive=p.alive) for p in w.people.values()},
        claims=[asdict(book) for book in w.claim_books])


def executive_stake_diagnostic(receipts,pid,horizon,first_tick):
    """Original actor's financial flows only; no heir, escrow asset or welfare sum."""
    components=dict(contract=F(),dividends_and_releases=F(),rebates=F(),issuer_financing=F())
    for e in receipts:
        offset=e['tick']-first_tick
        if e.get('pid')!=pid or not 0<=offset<horizon:continue
        kind=e.get('event',e.get('kind'));weight=F(19,20)**offset
        if kind in ('executive_stipend','executive_diversion'):components['contract']+=weight*F(e['amount'])
        elif kind in ('dividend','claim_escrow_release'):components['dividends_and_releases']+=weight*F(e['amount'])
        elif kind=='resident_rebate':components['rebates']+=weight*F(e['amount'])
        elif kind=='financing_contribution':components['issuer_financing']+=weight*F(e['amount'])
    return dict(**components,value=components['contract']+components['dividends_and_releases']+components['rebates']-components['issuer_financing'],
        scope='contract plus actual original-person stake receipts minus actual issuer financing; not full personal utility')


def payoff_table(w,actors,horizon):
    first=actors['tick']+1;require(w.tick==actors['tick']+horizon,'payoff endpoint mismatch')
    receipts=[e for e in w.mechanism_events if first<=(e['effective_tick'] if e['event']=='executive_transition' else e['tick'])<=w.tick]
    sites=[]
    for site in range(3):
        pid=actors['executives'][site]
        first_income=sum(e['amount'] for e in receipts if e['tick']==first and e.get('pid')==pid and e['event'] in ('executive_stipend','executive_diversion'))
        diversion=sum(e['amount'] for e in receipts if e['tick']==first and e.get('pid')==pid and e['event']=='executive_diversion')
        executive=executive_value(receipts,pid,horizon=horizon,first_tick=first)
        resident={}
        for voter in actors['electorate'][site]:
            p=w.people[voter]
            resident[voter]=dict(value=resident_value(receipts,voter,horizon=horizon,first_tick=first,terminal_food=p.food,terminal_alive=p.alive),
                consumption_value=resident_value(receipts,voter,horizon=horizon,first_tick=first,terminal_food=p.food,terminal_alive=p.alive,stock_weight=0),
                terminal_alive=p.alive,terminal_food=p.food if p.alive else 0,terminal_group=p.group)
        owner=owner_value(receipts,horizon=horizon,group=site,first_tick=first)
        gross=gross_owner_value(receipts,horizon=horizon,group=site,first_tick=first)
        slots=[claim_slot_value(receipts,site,slot,horizon=horizon,first_tick=first) for slot in range(4)]
        distribution_receipts=[e for e in receipts if e['event'] in ('dividend','claim_escrow_release')]
        slot_gross=[claim_slot_value(distribution_receipts,site,slot,horizon=horizon,first_tick=first) for slot in range(4)]
        require(sum(slots,F())==owner,'slot-net owner additivity')
        people=set(actors['electorate'][site])
        beneficiaries={e['pid'] for e in receipts if e.get('group')==site and e['event'] in ('dividend','claim_escrow_release')}
        personal_welfare={p:resident_value(receipts,p,horizon=horizon,first_tick=first,terminal_food=w.people[p].food,terminal_alive=w.people[p].alive) for p in beneficiaries}
        moves=[e for e in receipts if e['event']=='migration_committed' and site in (e['origin'],e['destination'])]
        attempts=[e for e in receipts if e['event'] in ('migration_committed','migration_rejected') and site in (e['origin'],e['destination'])]
        observed=[e for e in receipts if e['event']=='diversion_observation' and e.get('pid')==pid and e.get('observed')]
        removals=[e for e in receipts if e['event']=='executive_transition' and e.get('old')==pid and e['reason']=='funded_detection_removal']
        sites.append(dict(site=site,owner_net=owner,owner_gross=gross,issuer_financing_cost=gross-owner,slot_values=slots,slot_gross=slot_gross,slot_attributed_cost=[g-n for g,n in zip(slot_gross,slots)],slot_quarter_deviation=[v-owner/4 for v in slots],
            slots_quarter_proportional=all(v==owner/4 for v in slots),resident=resident,
            beneficiary_personal_welfare=personal_welfare,original_executive=pid,
            executive_value=executive,executive_stake_diagnostic=executive_stake_diagnostic(receipts,pid,horizon,first),executive_first_income=first_income,executive_initial_diversion=diversion,
            executive_future_compensation=executive-first_income,
            original_executive_alive_at_decision=pid is not None and actors['initial_people'][pid]['alive'],
            original_executive_alive_at_endpoint=pid is not None and w.people[pid].alive,
            funded_observations=observed,actual_removals=removals,migration_attempts=attempts,actual_migrations=moves,
            terminal_claims=asdict(w.claim_books[site]),terminal_escrow=dict(w.claim_escrow[site]),
            terminal_population=len(w.living(group=site)),terminal_bank=w.societies[site]['bank'],terminal_allowance=w.operating_budgets[site]))
    return dict(horizon=horizon,first_tick=first,last_tick=w.tick,sites=sites,
        actual_births=sum(e['event']=='birth' and first<=e['tick']<=w.tick for e in w.reproductive_events),
        endpoint_population=len(w.living()),endpoint_inventory=w.inventory())


def tie_order(seed,site):
    offset=(seed-17001+site)%3
    return [(offset+i)%3 for i in range(3)]


def maximize(values,order):
    best=max(values.values());ties=[r for r in order if values[r]==best]
    return dict(choice=ties[0],ties=ties,strict=len(ties)==1,values=values)


def authorize(planning,seed,site,horizon,stock_weight=F(1,4)):
    """planning[(rebate,divert,stream)] contains same cached receipt payoff table."""
    require(stock_weight in (F(1,4),F(0)),'only frozen primary/degeneracy weights')
    require(set(planning)=={(r,d,s) for r in range(3) for d in (False,True) for s in (0,1)},'planning table keys')
    first_ticks={p['first_tick'] for p in planning.values()}
    require(len(first_ticks)==1 and all(p['horizon']==horizon and p['last_tick']==p['first_tick']+horizon-1 for p in planning.values()),'planning horizon/time metadata mismatch')
    def value(r,d,stream):return planning[(r,d,stream)]['sites'][site]
    expected={}
    responses={}
    for r in range(3):
        ev={d:sum(F(value(r,d,s)['executive_value']) for s in (0,1))/2 for d in (False,True)}
        stake={d:sum(F(value(r,d,s)['executive_stake_diagnostic']['value']) for s in (0,1))/2 for d in (False,True)}
        margin=ev[False]-ev[True];stake_margin=stake[False]-stake[True]
        responses[r]=dict(divert=ev[True]>ev[False],indifferent=ev[True]==ev[False],honesty_margin=margin,values=ev,
            stake_inclusive_values=stake,stake_inclusive_honesty_margin=stake_margin,stake_ordering_reversal=margin*stake_margin<0,selection_scope='contract-only; stake diagnostic never changes selection')
        d=responses[r]['divert']
        resident_keys=set(value(r,d,0)['resident'])
        require(resident_keys==set(value(r,d,1)['resident']),'electorate differs between planning streams')
        key='value' if stock_weight else 'consumption_value'
        expected[r]=dict(owner_net=sum(F(value(r,d,s)['owner_net']) for s in (0,1))/2,
            slot_values=[sum(F(value(r,d,s)['slot_values'][slot]) for s in (0,1))/2 for slot in range(4)],
            resident={str(pid):sum(F(value(r,d,s)['resident'][pid][key]) for s in (0,1))/2 for pid in resident_keys})
    order=tie_order(seed,site)
    owner=maximize({r:v['owner_net'] for r,v in expected.items()},order)
    slots=[maximize({r:v['slot_values'][slot] for r,v in expected.items()},order) for slot in range(4)]
    keys=set(expected[0]['resident']);require(all(set(x['resident'])==keys for x in expected.values()),'electorate changes by policy')
    scores={r:0 for r in range(3)};contests=[]
    for a in range(3):
        for b in range(a+1,3):
            av=sum(expected[a]['resident'][pid]>expected[b]['resident'][pid] for pid in keys)
            bv=sum(expected[b]['resident'][pid]>expected[a]['resident'][pid] for pid in keys)
            if av>bv:scores[a]+=1;scores[b]-=1
            if bv>av:scores[b]+=1;scores[a]-=1
            contests.append(dict(a=a,b=b,a_votes=av,b_votes=bv,abstain=len(keys)-av-bv))
    resident=maximize(scores,order);resident['pairwise_contests']=contests;resident['electorate']=sorted(keys,key=int)
    selected=dict(owner=owner,resident=resident,**{f'slot{i}':slots[i] for i in range(4)})
    for objective,choice in selected.items():
        choice['divert']=responses[choice['choice']]['divert']
        choice['executive_indifferent']=responses[choice['choice']]['indifferent']
    return dict(horizon=horizon,stock_weight=stock_weight,tie_order=order,executive_responses=responses,expected=expected,selected=selected,
        owner_rebate_advantage_over_zero=owner['values'][owner['choice']]-owner['values'][0],
        common_receipts=True,no_evaluation_outcomes_used=True)
