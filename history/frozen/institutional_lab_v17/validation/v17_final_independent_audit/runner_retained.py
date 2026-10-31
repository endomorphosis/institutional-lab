"""Independent v17 retained provenance audit: standard library only, no model imports."""
import copy,gzip,hashlib,json,random
from pathlib import Path
from fractions import Fraction as F

RNG_FIELDS=('rng','conflict_rng','strategic_rng','trait_rng','attitude_rng','resistance_rng','social_trait_rng','reproductive_rng','reproductive_trait_rng','reproductive_role_rng')
CONDITIONS={
 'favorable':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=0),
 'blocked_exit':dict(exit_enabled=False,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=0),
 'ineffective_audit':dict(exit_enabled=True,audit_effective=False,global_birth_ceiling=72,movement_fee_per_adult=0),
 'natural_capacity':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=None,movement_fee_per_adult=0),
 'fee1':dict(exit_enabled=True,audit_effective=True,global_birth_ceiling=72,movement_fee_per_adult=1)}
def require(ok,message):
 if not ok:raise RuntimeError(message)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(path):
 with (gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)) as f:return json.load(f)
def typed_builtin(x):
 if x is None or type(x) in (bool,int,str):return ['builtins.'+type(x).__name__,x]
 if type(x) is random.Random:return ['Random',typed_builtin(x.getstate()),typed_builtin(x.__dict__)]
 if type(x) in (tuple,list):return ['builtins.'+type(x).__name__,[typed_builtin(v) for v in x]]
 if type(x) is dict:return ['builtins.dict',[[typed_builtin(k),typed_builtin(v)] for k,v in x.items()]]
 raise TypeError(type(x))
def decoded(x):
 tag=x[0]
 if tag in ('builtins.int','builtins.str','builtins.bool','builtins.NoneType'):return x[1]
 if tag=='float':return float.fromhex(x[1])
 if tag=='Fraction':return F(x[1],x[2])
 if tag in ('builtins.tuple','builtins.list','builtins.set','builtins.frozenset'):return [decoded(v) for v in x[1]]
 if tag in ('Random','function'):return x
 if tag in ('builtins.dict','collections.Counter','collections.defaultdict','mappingproxy','builtins.mappingproxy'):return {decoded(k):decoded(v) for k,v in x[1]}
 return {k:decoded(v) for k,v in x[1]}
def normalized(x):
 if isinstance(x,F):return str(x)
 if isinstance(x,dict):return {str(k):normalized(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [normalized(v) for v in x]
 return x
def raw_fields(raw):
 require(raw[0]=='builtins.dict','world dictionary schema')
 return {decoded(k):v for k,v in raw[1]}
def replace_raw(raw,key,value):
 for pair in raw[1]:
  if decoded(pair[0])==key:pair[1]=value;return
 raise RuntimeError('missing world field '+key)
def planning_seeds(seed,stream):
 require(stream in (0,1),'planning stream')
 return {name:int(hashlib.sha256(f'v17-first-decision-planning-v1|{seed}|{stream}|{name}'.encode()).hexdigest(),16) for name in RNG_FIELDS}
def physical_hash(raw):
 return digest([raw[0],[[k,v] for k,v in raw[1] if decoded(k) not in (*RNG_FIELDS,'mechanism_config','mechanism_actions')]])
def reconstruction(warmup,condition,actions,seeds):
 raw=copy.deepcopy(warmup);fields=raw_fields(raw);config=copy.deepcopy(fields['mechanism_config'])
 for pair in config[1]:
  if pair[0] in CONDITIONS[condition]:pair[1]=typed_builtin(CONDITIONS[condition][pair[0]])
 replace_raw(raw,'mechanism_config',config);replace_raw(raw,'mechanism_actions',typed_builtin(actions))
 if seeds is not None:
  require(set(seeds)==set(RNG_FIELDS),'planning RNG coverage')
  for name,seed in seeds.items():replace_raw(raw,name,typed_builtin(random.Random(seed)))
 return raw

def actors_from(warmup):
 w=decoded(warmup);maturity=w['config']['maturity']
 return normalized(dict(tick=w['tick'],executives=w['executives'],electorate=[[pid for pid,p in sorted(w['people'].items()) if p['alive'] and p['age']>=maturity and p['group']==g] for g in range(3)],initial_people={pid:{k:p[k] for k in ('age','group','food','alive')} for pid,p in w['people'].items()},claims=w['claim_books']))

def audit_branch(path,warmup,globals_state,source_hash,committed_actions=None,receipt_check=None):
 path=Path(path);init=read(path/'initialization.json');done=read(path/'completion.json');attempt=read(path/'attempt.json');payoff=read(path/'payoffs.json.gz');endpoint=read(path/'endpoint_state.json.gz');meta=done['metadata']
 require(not(path/'failure.json').exists(),'quarantined branch')
 require(done['status']=='complete' and attempt['status']=='started','attempt/completion status')
 require(payoff['provenance']==meta,'payoff provenance')
 require(all(init[k]==v and attempt[k]==v for k,v in meta.items()),'metadata links')
 require(meta['source_hash']==source_hash,'source identity')
 require(meta['base_snapshot_hash']==digest([warmup,globals_state]),'warmup snapshot hash')
 require(meta['base_physical_hash']==physical_hash(warmup),'base physical hash')
 actors=actors_from(warmup);require(init['actors']==actors and meta['actors_hash']==digest(actors),'fixed actor/electorate snapshot')
 if 'branch' in meta:
  c=meta['context'];spec=meta['branch'];horizon=spec['horizon'];require(horizon in (12,24),'horizon')
  actions=[dict(rebate=0,divert=False) for _ in range(3)];actions[c['site']]=dict(rebate=spec['rebate'],divert=spec['divert'])
  require(type(spec['divert']) is bool and spec['rebate'] in (0,1,2),'candidate action')
  seeds=planning_seeds(c['seed'],spec['stream']) if spec['kind']=='planning' else None
  require(spec['kind'] in ('planning','evaluation') and (spec['kind']=='planning' or (horizon==12 and spec['stream'] is None)),'branch role')
  require(meta['planning_seeds']==seeds,'seed derivation independent of action/cell/horizon')
  require(meta['cache_key']==digest(dict(source_hash=source_hash,snapshot=meta['base_snapshot_hash'],context=c,branch=spec,streams=seeds)),'cache identity')
 else:
  c=meta['joint'];horizon=12;seeds=None;require(committed_actions is not None,'joint requires planning commitment')
  actions=committed_actions;require(meta['initial_actions']==actions,'joint action provenance')
 require(init['initial_actions']==actions,'initial announced action')
 expected=reconstruction(warmup,c['condition'],actions,seeds);fields=raw_fields(expected);state=decoded(warmup);t0=state['tick']
 require(init['initial_tick']==done['initial_tick']==t0 and done['ticks']==attempt['horizon']==horizon and done['final_tick']==t0+horizon,'timeline')
 require(init['initial_state_hash']==done['initial_state_hash']==digest([expected,globals_state]),'full initialization reconstruction')
 require(init['initial_rng_hashes']=={name:digest(fields[name]) for name in RNG_FIELDS},'initial RNG fingerprints')
 require(init['mechanism_config']==fields['mechanism_config'] and init['physical_hash']==physical_hash(expected),'condition-only initialization')
 require(init['globals_hash']==endpoint['globals_hash']==digest(globals_state),'global fingerprint')
 require(endpoint['state_hash']==done['final_state_hash']==digest([endpoint['world'],globals_state]),'endpoint state digest')
 require(done['payoff_hash']==digest(payoff),'payoff digest')
 report_check=read(path/'report_check.json');require(report_check==done['report_check'] and report_check['before']==report_check['after']==done['final_state_hash'] and report_check['globals_before']==report_check['globals_after']==digest(globals_state) and report_check['includes_all_rng'] is True,'retained read-only report bracket')
 with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
 require(len(rows)==horizon,'complete horizon retained')
 escrow=[sum(pool.values()) for pool in state['claim_escrow']];treaty=[sum(t['escrow'].get(g,0) for t in state['treaties']) for g in range(3)]
 expected_food=dict(physical=[sum(p['food'] for p in state['people'].values() if p['group']==g)+state['societies'][g]['bank']+escrow[g]+treaty[g] for g in range(3)],available=[sum(p['food'] for p in state['people'].values() if p['alive'] and p['group']==g)+state['societies'][g]['bank'] for g in range(3)],claim_escrow=escrow,treaty_escrow=treaty)
 require(rows[0]['food_before']==expected_food,'opening physical food baseline')
 for g in range(3):
  accrual=[e for e in rows[0]['mechanism_events'] if e['event']=='resource_surplus_accrual' and e['group']==g];require(len(accrual)==1 and accrual[0]['budget_before']==state['operating_budgets'][g],'opening allowance baseline')
  biomass_delta=sum(e['amount']*(1 if e['event']=='regrowth' else -1) for e in rows[0]['reproductive_events'] if e['event'] in ('regrowth','harvest') and e['group']==g)
  require(rows[0]['biomass'][g]==state['groups'][g]['biomass']+biomass_delta,'opening biomass baseline')
 person_keys=('age','group','alive','food','hunger','nutrition','parents');people=normalized({pid:{k:p[k] for k in person_keys} for pid,p in state['people'].items()});events={k:list(state[k]) for k in ('mechanism_events','reproductive_events','circular_events','conflict_events')};inventory=sum(p['food'] for p in state['people'].values())+sum(s['bank'] for s in state['societies'])+sum(g['biomass'] for g in state['groups'])+sum(sum(pool.values()) for pool in state['claim_escrow'])
 growth=state['growth_total'];outflows=dict(state['outflows'])
 for offset,row in enumerate(rows,1):
  require(row['tick']==t0+offset and row['relative_tick']==offset,'tick ordering')
  announced=[dict(rebate=a['rebate'],divert=a['divert'] if offset==1 else False) for a in actions];require(row['announced_actions']==announced,'honest continuation')
  require(row['people_before']==people,'person snapshot continuity');people=row['people_after']
  require(row['inventory']-inventory+sum(row['outflows'].values())==row['growth'],'global physical ledger')
  inventory=row['inventory'];growth+=row['growth']
  for k,v in row['outflows'].items():outflows[k]=outflows.get(k,0)+v
  for key in events:events[key].extend(row[key])
 final=decoded(endpoint['world'])
 require(final['tick']==t0+horizon and final['growth_total']==growth and final['outflows']==outflows,'endpoint clock/ledger')
 require(normalized({pid:{k:p[k] for k in person_keys} for pid,p in final['people'].items()})==people,'endpoint people')
 for key in events:require(normalized(final[key])==normalized(events[key]),'endpoint retained event history '+key)
 require(raw_fields(endpoint['world'])['mechanism_config']==fields['mechanism_config'],'condition changed during branch')
 report=read(path/'endpoint_report.json.gz');require(report['final_population']==sum(p['alive'] for p in final['people'].values()),'report population')
 require(report['ledger']['remaining']==inventory and report['ledger']['renewable_input']==growth and report['ledger']['outflows']==outflows,'report ledger')
 require(payoff['horizon']==horizon and payoff['first_tick']==t0+1 and payoff['last_tick']==t0+horizon,'payoff timeline')
 economic=None if receipt_check is None else receipt_check(path,initial_state=decoded(expected))
 return dict(receipt_check=economic,ticks=horizon,initial_state_hash=init['initial_state_hash'],final_state_hash=done['final_state_hash'],payoff_hash=done['payoff_hash'],provenance_and_state_reconciled=True)
