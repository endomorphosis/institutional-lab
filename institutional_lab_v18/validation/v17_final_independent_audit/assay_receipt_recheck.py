"""Read-only independent payoff reconstruction; uses no model/scoring helpers."""
import gzip,json
from pathlib import Path
from fractions import Fraction as F

def require(ok,message):
 if not ok:raise RuntimeError(message)
def read(path):
 with gzip.open(path,'rt') if str(path).endswith('.gz') else open(path) as f:return json.load(f)
def physical_rows(rows,initial_state=None):
 """Reconstruct physical/allowance identities without importing model checks."""
 previous=None
 if initial_state is not None:
  state=initial_state
  keys=('age','group','alive','food','hunger','nutrition','parents')
  people={str(pid):{k:(list(p[k]) if k=='parents' else p[k]) for k in keys} for pid,p in state['people'].items()}
  escrow=[sum(x.values()) for x in state['claim_escrow']]
  treaty=[sum(t['escrow'].get(i,0) for t in state['treaties']) for i in range(3)]
  banks=[s['bank'] for s in state['societies']];biomass=[g['biomass'] for g in state['groups']]
  physical=[banks[i]+escrow[i]+treaty[i]+sum(p['food'] for p in people.values() if p['group']==i) for i in range(3)]
  food=dict(physical=physical,available=[banks[i]+sum(p['food'] for p in people.values() if p['group']==i and p['alive']) for i in range(3)],claim_escrow=escrow,treaty_escrow=treaty)
  previous=dict(people_after=people,food=food,biomass=biomass,banks=banks,allowances=state['operating_budgets'],inventory=sum(physical)+sum(biomass),resources=[dict(energy=dict(cumulative_used=r['cumulative_used'])) for r in state['resource_states']])
 for row in rows:
  me=row['mechanism_events'];re=row['reproductive_events'];ce=row['circular_events'];before=row['people_before'];after=row['people_after']
  births=[e for e in re if e['event']=='birth'];require(set(after)-set(before)=={str(e['pid']) for e in births},'new person provenance')
  for e in births:
   require(e['cost']==4 and e['endowment']==0 and after[str(e['pid'])]['parents']==e['parents'],'birth funding/parentage')
   require(all(str(p) in before and before[str(p)]['alive'] for p in e['parents']),'actual existing birth parents')
  net={}
  for e in me:
   if e['event']=='personal_food_flow':net[str(e['pid'])]=net.get(str(e['pid']),0)+e['credit']-e['debit']
  require(set(net)<=set(after),'food to nonexistent person')
  for pid,p in after.items():require(before.get(pid,{}).get('food',0)+net.get(pid,0)==p['food'] and p['food']>=0,'person food balance')
  require(row['outflows']['reproduction']==sum(e['cost'] for e in births),'reproduction physical debit')
  require(row['inventory']==sum(row['food']['physical'])+sum(row['biomass']),'physical compartment sum')
  for site in range(3):
   gross=sum(e['amount'] for e in re if e['event']=='harvest' and e['group']==site)
   effort=sum(min(1,e['amount']) for e in re if e['event']=='harvest' and e['group']==site)
   meals=sum(e['amount'] for e in me if e['event']=='consumption' and e['group']==site)
   birth=sum(e['cost'] for e in births if e['group']==site)
   industry=sum(e['food'] for e in ce if e['event']=='plan_committed' and e['group']==site)
   governance=sum(e['food'] for e in ce if e['event']=='governance_committed' and e['group']==site)
   moving=sum(e['food_cost'] for e in me if e['event']=='migration_committed' and e['origin']==site)
   financial=portable=0
   for e in me:
    if e['event'] in ('dividend','claim_escrow_release','executive_stipend','executive_diversion','resident_rebate','basic_meal_allocation','birth_allowance_transfer') and 'destination_group' in e:
     require(e.get('transfer_cost',0)==0,'undeclared financial transport cost')
     financial+=e['amount']*(int(e['destination_group']==site)-int(e['group']==site))
    if e['event']=='migration_committed':
     amount=sum(e['portable_food_after'].values());require(sum(e['portable_food_before'].values())-amount==e['food_cost'],'movement funded')
     portable+=amount*(int(e['destination']==site)-int(e['origin']==site))
   physical_delta=gross-effort-meals-birth-industry-governance-moving+financial+portable
   require(row['food']['physical'][site]-row['food_before']['physical'][site]==physical_delta,'site edible flow')
   require(row['food']['physical'][site]==row['banks'][site]+row['food']['claim_escrow'][site]+row['food']['treaty_escrow'][site]+sum(p['food'] for p in after.values() if p['group']==site),'site compartments')
   oldslots={x['slot_id']:x for x in row['claims_before'][site]['slots']};newslots={x['slot_id']:x for x in row['claims_after'][site]['slots']}
   require(set(oldslots)==set(newslots) and sum(F(x['fraction']) for x in newslots.values())==1,'conserved claim slots')
   for slot,x in newslots.items():require(x['fraction']==oldslots[slot]['fraction'] and x['founder']==oldslots[slot]['founder'],'immutable slot identity')
   require(sum(row['claim_escrow'][site].values())==row['food']['claim_escrow'][site],'escrow compartment sum')
   for e in me:
    if e.get('group')==site and e['event'] in ('dividend','claim_escrow_release'):
     require(e['pid']==newslots[e['slot_id']]['beneficiary'] and after[str(e['pid'])]['alive'],'paid living actual claim beneficiary')
    if e.get('group')==site and e['event']=='dividend_escrow':require(newslots[e['slot_id']]['beneficiary'] is None,'dormant escrow not income')
   escrow_change=sum(e['amount'] for e in me if e['event']=='dividend_escrow' and e['group']==site)-sum(e['amount'] for e in me if e['event']=='claim_escrow_release' and e['group']==site)
   require(row['food']['claim_escrow'][site]-row['food_before']['claim_escrow'][site]==escrow_change,'segregated escrow')
   accrual=[e for e in me if e['event']=='resource_surplus_accrual' and e['group']==site];require(len(accrual)==1,'accrual count');a=accrual[0]
   require(a['delta']==gross-effort-meals-birth-industry-governance and a['budget_after']==a['budget_before']+a['delta'],'signed operating earnings')
   allocated=0
   for e in me:
    if e['event']=='residual_settlement' and e['group']==site:
     amount=e['stipend']+e['diversion_paid']+e['rebate_paid']+e['dividends_paid']+e['dividends_escrowed'];allocated+=amount
     require(amount==e['budget_allocated'] and amount<=min(max(0,e['budget_before']),max(0,e['bank_before']-4)),'paid discretionary allowance')
     require(e['budget_after']==e['budget_before']-amount,'settlement signed debit')
   require(row['allowances'][site]==a['budget_before']+a['delta']-allocated-moving,'deficit carry')
   if previous:
    require(a['budget_before']==previous['allowances'][site],'allowance continuity')
    growth=sum(e['amount'] for e in re if e['event']=='regrowth' and e['group']==site)
    require(row['biomass'][site]-previous['biomass'][site]==growth-gross,'biomass continuity')
   state=row['resources'][site];energy={k:F(v) for k,v in state['energy'].items()}
   require(sum(map(F,state['stocks'].values()))+sum(F(e['mass']) for e in state['equipment'])==F(state['material']['initial'])==6,'material conservation')
   require(energy['initial_energy']+energy['cumulative_delivered']==energy['storage']+energy['available_energy']+energy['cumulative_used']+energy['cumulative_spill'],'energy conservation')
   require(energy['cumulative_delivered']==4*row['tick'] and energy['heat_rejected']==energy['cumulative_used'],'constant delivered energy/heat')
   if previous:require(energy['cumulative_used']-F(previous['resources'][site]['energy']['cumulative_used'])==sum(F(e['energy']) for e in ce if e['event']=='plan_committed' and e['group']==site),'actual energy payment')
  committed=[e for e in ce if e['event'] in ('plan_committed','governance_committed')];workers=[p for e in committed for p in e['workers']]
  rejected=any(e['event']=='plan_rejected' for e in ce)
  care=[] if rejected else row['opening_plan']['care']
  if not rejected:
   private_funding={};bank_funding={}
   for entry in row['opening_plan']['governance']+row['opening_plan']['sites']:
    for pid,n in entry['food_sources']:
     if pid is None:bank_funding[entry['group']]=bank_funding.get(entry['group'],0)+n
     else:
      require(before[str(pid)]['alive'] and before[str(pid)]['group']==entry['group'],'opening contributor access')
      private_funding[pid]=private_funding.get(pid,0)+n
   require(all(before[str(pid)]['food']>=amount+2 for pid,amount in private_funding.items()),'private opening food reused')
   if previous:require(all(previous['banks'][site]>=amount for site,amount in bank_funding.items()),'bank opening funding reused')
  workers.extend(c['caregiver'] for c in care)
  require(len(workers)==len(set(workers)),'labor double reservation')
  for pid in workers:require(before[str(pid)]['alive'] and before[str(pid)]['age']>=4 and before[str(pid)]['hunger']<2,'capable adult labor')
  require(not set(workers)&{e['pid'] for e in re if e['event']=='harvest'},'labor opportunity cost')
  for c in care:require(c['children'] and all(c['caregiver'] in before[str(child)]['parents'] for child in c['children']),'actual dependent care')
  for e in me:
   if e['event']=='diversion_observation':require(any(g['event']=='governance_committed' and g['group']==e['group'] and g['food']>=2 and g['reserved_shifts']>=1 for g in ce),'unfunded detection')
  if previous:
   require(before==previous['people_after'] and row['food_before']==previous['food'],'state continuity')
   require(row['inventory']-previous['inventory']==row['growth']-sum(row['outflows'].values()),'global physical continuity')
  previous=row
 return True

def recheck(directory,*,initial_state=None):
 directory=Path(directory);init=read(directory/'initialization.json');pay=read(directory/'payoffs.json.gz')
 with gzip.open(directory/'ticks.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
 physical_rows(rows,initial_state)
 actors=init['actors'];first=actors['tick']+1;horizon=pay['horizon'];delta=F(19,20)
 require(len(rows)==horizon and pay['first_tick']==first and pay['last_tick']==first+horizon-1,'payoff window')
 events=[e for row in rows for e in row['mechanism_events']];final=rows[-1]['people_after'];counts=[]
 for site,result in enumerate(pay['sites']):
  pid=actors['executives'][site];execvalue=gross=cost=F();stake=dict(contract=F(),dividends_and_releases=F(),rebates=F(),issuer_financing=F());slots=[F() for _ in range(4)];firstincome=diversion=0;consumption={}
  for e in events:
   tick=e['tick'];kind=e['event']
   if not first<=tick<first+horizon:continue
   weight=delta**(tick-first)
   if kind=='consumption':consumption[e['pid']]=consumption.get(e['pid'],F())+weight*e['amount']
   if e.get('pid')==pid and kind in ('executive_stipend','executive_diversion'):
    execvalue+=weight*e['amount']
    if tick==first:firstincome+=e['amount'];diversion+=e['amount'] if kind=='executive_diversion' else 0
   if e.get('pid')==pid:
    if kind in ('executive_stipend','executive_diversion'):stake['contract']+=weight*e['amount']
    elif kind in ('dividend','claim_escrow_release'):stake['dividends_and_releases']+=weight*e['amount']
    elif kind=='resident_rebate':stake['rebates']+=weight*e['amount']
    elif kind=='financing_contribution':stake['issuer_financing']+=weight*e['amount']
   if e.get('group')!=site:continue
   if kind in ('dividend','claim_escrow_release'):
    gross+=weight*e['amount'];slots[e['slot_id']]+=weight*e['amount']
   if kind=='claimant_cost':
    amount=weight*e['amount'];cost+=amount;exposure=e['claims'];den=sum(F(c['fraction']) for c in exposure)
    require(den>0 and all(c['group']==site for c in exposure),'issuer expense exposure')
    require(len({c['slot_id'] for c in exposure})==len(exposure),'duplicate expense exposure')
    for c in exposure:slots[c['slot_id']]-=amount*F(c['fraction'])/den
  stake['value']=stake['contract']+stake['dividends_and_releases']+stake['rebates']-stake['issuer_financing']
  if 'executive_stake_diagnostic' in result:
   require(all(F(result['executive_stake_diagnostic'][k])==v for k,v in stake.items()),'offline original-person stake utility')
  require(F(result['owner_gross'])==gross and F(result['issuer_financing_cost'])==cost and F(result['owner_net'])==gross-cost,'issuer utility')
  require(list(map(F,result['slot_values']))==slots and sum(slots)==gross-cost,'slot utility')
  require(F(result['executive_value'])==execvalue and F(result['executive_first_income'])==firstincome and F(result['executive_initial_diversion'])==diversion and F(result['executive_future_compensation'])==execvalue-firstincome,'original executive utility')
  for voter in actors['electorate'][site]:
   p=final[str(voter)];rr=result['resident'][str(voter)];c=consumption.get(voter,F());terminal=p['food'] if p['alive'] else 0
   require(F(rr['consumption_value'])==c and F(rr['value'])==c+delta**horizon*F(1,4)*terminal,'resident utility')
   require(rr['terminal_alive']==p['alive'] and rr['terminal_food']==terminal and rr['terminal_group']==p['group'],'resident terminal person')
  for beneficiary,value in result['beneficiary_personal_welfare'].items():
   p=final[beneficiary];terminal=p['food'] if p['alive'] else 0
   require(F(value)==consumption.get(int(beneficiary),F())+delta**horizon*F(1,4)*terminal,'beneficiary welfare')
  removals=[e for e in events if e['event']=='executive_transition' and e.get('old')==pid and e['reason']=='funded_detection_removal' and first<=e['effective_tick']<first+horizon]
  require(result['actual_removals']==removals,'actual removal membership')
  counts.append(dict(site=site,voters=len(actors['electorate'][site]),alive_voters=sum(final[str(p)]['alive'] for p in actors['electorate'][site]),nonzero_terminal_voters=sum(final[str(p)]['alive'] and final[str(p)]['food']>0 for p in actors['electorate'][site])))
 for offset,row in enumerate(rows):
  require(row['announced_actions']==[dict(rebate=a['rebate'],divert=a['divert'] if offset==0 else False) for a in init['initial_actions']],'first action versus continuation')
 return dict(ticks=len(rows),sites=counts,independent_economic_receipts_pass=True,independent_physical_rows_pass=True)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('branch',type=Path);args=p.parse_args();print(json.dumps(recheck(args.branch),indent=2))
