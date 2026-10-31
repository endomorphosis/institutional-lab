"""Independent v0.11 retained-data audit; no experiment/helper analysis imports.
Reuses only v0.10 independent event-accounting verifier, not its runner.
The corrected repeat is an accounting revision of 384 worlds, not 768 replicates.
"""
import json,gzip,sys,random,dataclasses,importlib.util
from pathlib import Path
from hashlib import sha256
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
P='viable_invasion_v011_';OLD=ROOT/'validation/v11_superseded_attempt_20261030T045513'
def require(v,m):
 if not v: raise AssertionError(m)
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(v):return sha256(canonical(v)).hexdigest()
def load(base,name):return json.loads((base/(P+name+'.json')).read_text())
def rows(base):
 out=[]
 for p in sorted(base.glob(P+'diagnostics_part*.jsonl.gz')):
  with gzip.open(p,'rt') as f:out.extend(json.loads(s) for s in f)
 return out
def provenance(base,manifest):
 p=manifest['provenance'];require(digest(p['files_sha256'])==p['combined_sha256'],'source combined hash')
 for name,h in p['files_sha256'].items():require(sha256((base/name).read_bytes()).hexdigest()==h,'source '+name)
 return len(p['files_sha256'])
def artifacts(base,m):
 for a in m['artifacts']:
  b=(base/a['filename']).read_bytes();require(len(b)==a['bytes'] and sha256(b).hexdigest()==a['sha256'],'artifact '+a['filename'])
def gate(history):
 z=history[-1];a=history[-13];b=history[-25]
 require(z['tick']-a['tick']==12 and z['tick']-b['tick']==24,'gate windows')
 occ=[i for i,n in enumerate(z['group_populations']) if n];sites=[i for i,n in enumerate(z['site_populations']) if n]
 checks=dict(population_floor=z['population']>=12,adult_floor=z['adults']>=6,
 recent_maturation_positive=z['matured']>a['matured'],adult_replacement=z['matured']-a['matured']>=z['adult_deaths']-a['adult_deaths'],
 population_retention=4*z['population']>=3*a['population'],occupied_group_stock=all(z['biomass'][i]>0 for i in occ),
 occupied_resource_nondepletion=sum(z['group_growth'][i]-b['group_growth'][i]-z['group_harvest'][i]+b['group_harvest'][i] for i in occ)>=0,
 occupied_food_nondepletion=sum(z['food_by_society'][i]-b['food_by_society'][i] for i in sites)>=0,
 global_total_food_nondepletion=z['total_food_inventory']>=b['total_food_inventory'])
 return checks
spec=importlib.util.spec_from_file_location('old_independent',ROOT/'validation/v10_independent_results.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def audit_row(r):
 h=r['history'];require([x['tick'] for x in h]==list(range(73)),'complete history')
 for x in h:
  n=x['population'];require(sum(x['group_populations'])==sum(x['site_populations'])==n,'population census')
  require(sum(x['site_adults'])==x['adults']<=n,'adult census')
  require(sum(x['food_by_society'])==x['food_inventory']<=x['total_food_inventory'],'food census')
  require(x['inventory']==x['total_food_inventory']+sum(x['biomass']),'physical inventory')
  require(sum(x['group_growth'])==x['growth'] and sum(x['group_harvest'])==x['harvest'],'flow census')
  for i,s in enumerate(x['biomass']):require(s==h[0]['biomass'][i]+x['group_growth'][i]-x['group_harvest'][i],'group resource ledger')
 checks=gate(h);require(checks==r['gate']['checks'],'independent gate checks');require(all(checks.values())==r['gate']['passed'],'independent gate result')
 require(set(r['gate']['failure_reasons'])=={k for k,v in checks.items() if not v},'failure reasons')
 l=r['ledger'];require(l['initial']+l['renewable_input']-sum(l['outflows'].values())==l['remaining'] and l['balance']==0,'food ledger')
 m=r['mineral_ledger'];require(m['initial']==sum(m['stocks'])+m['active_capital']+m['retired'] and m['balance']==0,'minerals')
 n=r['metrics']['population'];require(n==h[-1]['population']==sum(r['metrics']['strategy_counts'].values()),'phenotype census')
 require(set(r['metrics']['strategy_counts'])=={'00','01','10','11'},'all four strategies')
 require(36+r['reproductive_metrics']['births']-r['reproductive_metrics']['deaths']==n,'demographic ledger')
 for locus,e in r['reproductive_trait_ledger'].items():
  for bit in (0,1):
   expected=r['initial_reproductive_trait_counts'][locus][str(bit)]+e[f'birth_inherited_{bit}']-e[f'deaths_{bit}']+e[f'mutation_{1-bit}_to_{bit}']-e[f'mutation_{bit}_to_{1-bit}']+e[f'intervention_{1-bit}_to_{bit}']-e[f'intervention_{bit}_to_{1-bit}']
   require(expected==r['reproductive_trait_counts'][locus][str(bit)],'allele ledger')
 if 'audit' in r:
  a=dict(r);a['metrics']={'reproductive.'+k:v for k,v in r['reproductive_metrics'].items()};a['metrics']['biomass_remaining']=r['metrics']['biomass']
  for name in ('reproductive_events','reproductive_trait_events'):
   stream=r['audit'][name];require(digest(stream)==r['event_hashes'][name],'retained event hash')
   a[name.replace('events','event_summary')]=dict(records=len(stream),counts=dict(Counter(e['event'] for e in stream)),sha256=r['event_hashes'][name])
  old.verify_events(a)
def state(v):
 if isinstance(v,random.Random):return {'random_state':state(v.getstate())}
 if dataclasses.is_dataclass(v):return state(dataclasses.asdict(v))
 if isinstance(v,dict):return {k:state(x) for k,x in v.items()}
 if isinstance(v,(tuple,list)):return [state(x) for x in v]
 if isinstance(v,set):return sorted((state(x) for x in v),key=canonical)
 return v
def main():
 base=ROOT/'examples';manifest=load(base,'artifacts');om=load(OLD/'outputs','artifacts')
 ns=provenance(ROOT,manifest);os=provenance(OLD/'source',om);artifacts(base,manifest);artifacts(OLD/'outputs',om)
 design=load(base,'diagnostic_design');summary=load(base,'diagnostic_summary');challenge=load(base,'challenge_design')
 require(design['provenance']==challenge['provenance']==manifest['provenance'],'stage source match')
 for name in ('diagnostic_design','diagnostic_summary'):require(challenge[name+'_sha256']==sha256((base/(P+name+'.json')).read_bytes()).hexdigest(),'stage linkage')
 require(not set(design['discovery_seeds'])&set(design['heldout_seeds']),'disjoint discovery heldout seeds')
 rr=rows(base);oo=rows(OLD/'outputs');key=lambda r:(r['condition_id'],r['seed'],r['rotation'])
 ix={key(r):r for r in rr};oi={key(r):r for r in oo};require(len(ix)==len(oi)==len(rr)==len(oo)==384,'384 unique repeated conditions')
 require(set(ix)==set(oi),'original corrected keys')
 for k,r in ix.items():
  for name in ('full_report_sha256','final_state_sha256','config'):require(r[name]==oi[k][name],'unchanged physics '+name)
  audit_row(r)
 require(len(design['design'])==96,'complete design')
 for c in design['design']:
  for s in design['discovery_seeds']:require((c['condition_id'],s,0) in ix,'complete grid')
 rates=[];selected={}
 for env in ('abundant','constrained','scarce'):
  selected[env]=None
  for p in design['profiles']:
   pid=p['profile_id'];counts={v:sum(ix[(f'{env}/{pid}/{v}',s,0)]['gate']['passed'] for s in design['discovery_seeds']) for v in ('00','01','10','11')}
   eligible=max(counts.values())>=3
   rates.append(dict(environment=env,profile_id=pid,passes_by_resident=counts,seeds_per_resident=4,eligible=eligible))
   if eligible and selected[env] is None:selected[env]=pid
 require(summary['selection']['selected']==selected and summary['selection']['pass_rates']==rates,'independent selection')
 require(all(x is None for x in selected.values()) and challenge['world_runs']==0,'no heldout inference')
 for panel in ('joint','institutions'):require(load(base,panel+'_summary')['worlds']==0,'empty heldout panel')
 from institutional_lab.reproductive_ecology import ReproductiveConfig,ReproductiveWorld
 from institutional_lab.multilevel import REGIMES
 replay=[]
 # Fixed first/last profile per ecology, resident11 seed103, independent direct engine.
 for env in ('abundant','constrained','scarce'):
  for p in (design['profiles'][0],design['profiles'][-1]):
   r=ix[(f"{env}/{p['profile_id']}/11",103,0)]
   config=dict(r['config'])
   def tuplify(v):return tuple(tuplify(x) for x in v) if isinstance(v,list) else v
   for f in dataclasses.fields(ReproductiveConfig):
    if isinstance(getattr(ReproductiveConfig(),f.name),tuple):config[f.name]=tuplify(config[f.name])
   w=ReproductiveWorld(103,ReproductiveConfig(**config),REGIMES,reproductive_trait_override={'fertility':1,'investment':1})
   for _ in range(72):w.step()
   require(digest(w.report())==r['full_report_sha256'],'direct report replay');require(digest(state(vars(w)))==r['final_state_sha256'],'direct complete state replay')
   replay.append(dict(condition_id=r['condition_id'],seed=103,full_report_and_rng_state_match=True))
 result=dict(status='pass',current_sources_verified=ns,archived_sources_verified=os,worlds=384,original_corrected_physics_matches=384,not_independent_new_sample=True,histories_verified=384,retained_event_audit=dict(old.COUNTS),gate_passes=sum(r['gate']['passed'] for r in rr),selected=selected,heldout_worlds=0,source_bundle=manifest['provenance']['combined_sha256'],direct_replays=replay,inference='No invasion tests executed: cannot rank regimes or infer stationary ESS.')
 (ROOT/'validation/v11-independent-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
