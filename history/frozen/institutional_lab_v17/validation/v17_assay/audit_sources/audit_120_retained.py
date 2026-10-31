"""Independent read-only accounting and cohort audit of declared six development cells."""
import json,gzip,hashlib,collections
from pathlib import Path
from fractions import Fraction as F
ROOT=None
SOURCE_ROOT=None
if not __debug__:raise RuntimeError("This retained historical auditor requires Python assertions; do not run with -O")
OUT=Path(__file__).resolve().parent
def audit(path):
 d=json.load(gzip.open(path)); r=d['final_report']; init=d['initial']; rows=d['rows']; es=r['mechanism_events']; re=r['reproductive_events']; ce=r['circular_events']
 for p,h in d['source_hashes'].items(): assert hashlib.sha256((SOURCE_ROOT/p).read_bytes()).hexdigest()==h,(p,'hash')
 bytick=collections.defaultdict(list)
 for e in es: bytick[e['tick']].append(e)
 harvest=collections.defaultdict(list)
 for e in re:
  if e['event']=='harvest': harvest[e['tick']].append(e)
 food={p['pid']:p['food'] for p in init['people']}; generations={p['pid']:0 for p in init['people']}; parents={p['pid']:p['parents'] for p in init['people']}; born=[]
 for e in re:
  if e['event']=='birth':
   assert e['endowment']==0 and e['cost']==4
   assert all(p in generations for p in e['parents'])
   generations[e['pid']]=1+max(generations[p] for p in e['parents']);parents[e['pid']]=e['parents'];born.append(e)
 slots={(site['group'],z['slot_id']):dict(z) for site in init['claims']['sites'] for z in site['slots']}
 recs={z['pid']:z for z in d['cohorts']['records']}
 def alive_before_birth(pid,t):
  z=recs[pid]
  return (z['founder'] or z['birth_tick']<t) and (z['death_tick'] is None or z['death_tick']>t)
 def descendant(anchor,t):
  frontier={anchor}; seen=set(frontier)
  while frontier:
   children={pid for pid,pp in parents.items() if any(p in frontier for p in pp) and pid not in seen and (recs[pid]['founder'] or recs[pid]['birth_tick']<t)}
   live=sorted(pid for pid in children if alive_before_birth(pid,t))
   if live:return live[0]
   seen|=children;frontier=children
  return None
 gross=alloc=escrow=0
 for row,plan in zip(rows,d['control_plans']):
  t=row['tick']; assert t==plan['tick']; ev=bytick[t]
  for e in ev:
   if e['event']=='claim_succession':
    z=slots[e['group'],e['slot_id']];assert z['beneficiary']==e['previous']; assert descendant(e['anchor'],t)==e['beneficiary']
    z['beneficiary']=e['beneficiary'];z['succession_anchor']=e['anchor']
   if e['event'] in ('dividend','dividend_escrow','claim_escrow_release'):
    z=slots[e['group'],e['slot_id']]
    if e['event']=='dividend_escrow':assert z['beneficiary'] is None;z['food_escrow']+=e['amount']
    else:
     assert e['pid']==z['beneficiary'] and alive_before_birth(e['pid'],t)
     if e['event']=='claim_escrow_release':z['food_escrow']-=e['amount']
   if e['event']=='personal_food_flow': food[e['pid']]=food.get(e['pid'],0)+e['credit']-e['debit']; assert food[e['pid']]>=0
   if e['event']=='dividend_escrow': escrow+=e['amount']
   if e['event']=='claim_escrow_release': escrow-=e['amount']
   if e['event']=='residual_settlement':
    a=e['stipend']+e['diversion_paid']+e['rebate_paid']+e['dividends_paid']+e['dividends_escrowed']
    assert a==e['budget_allocated']; assert e['budget_after']==e['budget_before']-a
    assert a<=max(0,e['budget_before']) and a<=e['liquid_available'];alloc+=a
  gross+=sum(e['amount'] for e in harvest[t])
  assert sum(food.values())==row['private_food'],(t,'private')
  assert escrow==row['food_escrow'],(t,'escrow')
  assert sum(row['biomass'])+sum(row['banks'])+row['private_food']+escrow==row['physical_inventory']
  assert init['physical_inventory']+row['growth_total']-sum(row['outflows'].values())==row['physical_inventory']
  assert gross-sum(row['outflows'].values())-alloc==sum(row['physical_surplus_allowance']),(t,'surplus')
  reserved=set()
  for site in plan['sites']:
   care={int(p) for p in site['care']};gov=set(site['governance']);ind=set(site['selected']['workers']) if site['selected'] else set()
   assert not care&gov and not care&ind and not gov&ind
   reserved|=care|gov|ind
   for p,children in site['care'].items():
    assert children and all(int(p) in parents[c] for c in children)
  assert not reserved&{e['pid'] for e in harvest[t] if e['amount']>0},(t,'labor')
 for site in r['claims']['sites']:
  assert sum(F(z['fraction']) for z in site['slots'])==1
  for z in site['slots']:assert slots[site['group'],z['slot_id']]==z
 for p in r['individuals']: assert food.get(p['pid'],0)==p['food'],(p['pid'],'finalfood')
 for st in r['circular_resources']:
  assert sum(map(F,st['stocks'].values()))+sum(F(e['mass']) for e in st['equipment'])==F(st['material']['initial'])
  en={k:F(v) for k,v in st['energy'].items()}
  assert en['initial_energy']+en['cumulative_delivered']==en['storage']+en['available_energy']+en['cumulative_used']+en['cumulative_spill']
 records=d['cohorts']['records']; assert len(born)==d['summary']['births'];assert sum(not x['alive'] for x in records)==d['summary']['deaths']
 gen={}
 for g in sorted(set(generations.values())):
  rr=[x for x in records if generations[x['pid']]==g]
  gen[g]={'count':len(rr),'matured':sum(x['mature_tick'] is not None for x in rr),'positive_harvest':sum(x['first_positive_harvest_tick'] is not None for x in rr),'net_food_producer':sum(x['first_net_food_producing_tick'] is not None for x in rr),'reproduced':sum(x['first_reproduction_tick'] is not None for x in rr),'alive':sum(x['alive'] for x in rr)}
 moves=[e for e in es if e['event']=='migration_committed']
 for e in moves:
  assert e['accepted'] and e['admission']['accepted'] and e['public_resources_moved']==0
  assert sum(v for p,v in e['payment_sources'])==e['food_cost']
  assert sum(e['portable_food_before'].values())-sum(e['portable_food_after'].values())==e['food_cost']
  assert e['admission']['arrival_food']>=e['admission']['arrival_required']
  assert F(e['scores']['benefit'])>F(e['scores']['moving_threshold'])
 assert sum(e['food_cost'] for e in moves)==rows[-1]['outflows']['migration']
 a,b=rows[-25],rows[-1]
 def stocks(x):return {'edible_food':sum(x['banks'])+x['private_food']+x['food_escrow'],'spendable_food':sum(x['banks'])+x['private_food'],'escrow':x['food_escrow'],'biomass':sum(x['biomass']),'combined':x['physical_inventory']}
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'all_accounting_and_labor_checks':True,'ticks':len(rows),'summary':d['summary'],'generations':gen,'migration_household_sizes':dict(collections.Counter(len(e['household']) for e in moves)),'last24':{'start_tick':a['tick'],'start':stocks(a),'end':stocks(b),'delta':{k:stocks(b)[k]-stocks(a)[k] for k in stocks(a)}}}
if __name__=='__main__':
 import argparse
 def is_project(p):return (p/'institutional_lab/__init__.py').is_file() and (p/'validation/v17_mechanisms/common_fixture.py').is_file()
 default_project=next((p for p in Path(__file__).resolve().parents if is_project(p)),None)
 if default_project is None and is_project(Path.cwd()):default_project=Path.cwd()
 parser=argparse.ArgumentParser();parser.add_argument('--project',type=Path,default=default_project,required=default_project is None);parser.add_argument('--output',type=Path,default=OUT);parser.add_argument('--source-root',type=Path,help='explicit byte-exact historical source snapshot; default live project');parser.add_argument('--results',type=Path,help='explicit retained-results directory; default original six120 controls')
 args=parser.parse_args();ROOT=args.project.resolve();SOURCE_ROOT=(args.source_root or ROOT).resolve();OUT=args.output.resolve();OUT.mkdir(parents=True,exist_ok=True)
 files=sorted((args.results or ROOT/'validation/v17_mechanisms/development_results_120tick').glob('*.json.gz'))
 expected={f'{mode}_{prob}.json.gz' for mode in ('closed_capped','open_capped','closed_natural') for prob in ('p1','p065')}
 if not is_project(ROOT) or {p.name for p in files}!=expected:raise RuntimeError('requires the actual v17 project and exactly six declared retained120 controls')
 results={p.stem.removesuffix('.json'):audit(p) for p in files}
 (OUT/'development120_retained_audit.json').write_text(json.dumps(results,indent=2)+'\n');print('PASS',len(results),'cells',sum(x['ticks'] for x in results.values()),'retained ticks')
