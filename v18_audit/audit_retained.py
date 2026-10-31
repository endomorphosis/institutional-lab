"""READ ONLY main-artifact verifier; never performs a world transition.
Outputs only in sibling v18_audit. Heldout inspection requires verified planning commitment.
"""
import copy,gzip,hashlib,json,os,platform,random,sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from validation.v18_assay import runner as r
from validation.v17_assay.state import canonical_json,digest,global_state,typed
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'v18_audit'
DATA=Path(os.environ.get('V18_AUDIT_RESULT_ROOT',str(ROOT/'institutional_lab_v18/validation/v18_assay/results')))
SHA='1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946'
def read(p):
    if str(p).endswith('.gz'):
        with gzip.open(p,'rt') as f:return json.load(f)
    return json.loads(Path(p).read_text())
def demand(ok,msg):
    if not ok:raise AssertionError(msg)
def fields(t):return {k[1]:v for k,v in t[1]}
def untype(t):
    tag=t[0]
    if tag in ('builtins.str','builtins.int','builtins.bool','builtins.NoneType'):return t[1]
    if tag=='Fraction':return F(t[1],t[2])
    if tag=='float':return float.fromhex(t[1])
    if tag in ('builtins.list','builtins.tuple'):return [untype(x) for x in t[1]]
    if tag in ('builtins.dict','collections.Counter'):return {untype(k):untype(v) for k,v in t[1]}
    raise TypeError('Unsupported event type '+tag)
def artifact_hashes(path):
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(path.iterdir()) if p.is_file()}
def setfield(t,k,v):
    for pair in t[1]:
        if pair[0][1]==k:pair[1]=v;return
    raise KeyError(k)
def money(receipts,pid,site,first):
    owner=F(0);manager=F(0);component=Counter()
    for e in receipts:
        weight=F(19,20)**(e['tick']-first)
        if e.get('group')==site:
            if e['event'] in ('dividend','claim_escrow_release'):owner+=weight*F(e['amount'])
            elif e['event']=='claimant_cost':owner-=weight*F(e['amount'])
        if e['event']=='personal_food_flow' and e.get('pid')==pid:
            kind=e['kind']
            if kind in ('executive_stipend','executive_diversion','dividend','claim_escrow_release','resident_rebate'):
                component[kind]+=weight*F(e['credit']);manager+=weight*F(e['credit'])
            elif kind in ('opening_industry','opening_governance','migration_cost'):
                component[kind]-=weight*F(e['debit']);manager-=weight*F(e['debit'])
    return owner,manager,{k:str(v) for k,v in component.items()}
def audit_branch(path,initial_typed,initial_inventory,globals_,meta=None):
    init=read(path/'initialization.json');completion=read(path/'completion.json')
    demand(completion['status']=='complete','completion status')
    expected_initial_hash=meta.get('expected_initial_hash') if meta else None
    if expected_initial_hash is None:expected_initial_hash=digest([initial_typed,globals_])
    demand(expected_initial_hash==init['initial_state_hash']==completion['initial_state_hash'],'initial typed state binding')
    demand(digest(globals_)==init['globals_hash'],'globals binding')
    demand(all(fields(initial_typed)[k]==v for k,v in init['rng'].items()),'initial RNG binding')
    endpoint=read(path/'endpoint_state.json.gz')
    demand(digest([endpoint['world'],globals_])==endpoint['state_hash']==completion['final_state_hash'],'endpoint typed state binding')
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
    demand(len(rows)==12 and completion['ticks']==12,'tick count')
    inventory=initial_inventory;previous=None;events=[];barriers=0
    for offset,row in enumerate(rows,1):
        demand(row['relative_tick']==offset and row['invariants_pass'],'tick status')
        demand(row['inventory']-inventory+sum(row['outflows'].values())==row['growth'],'independent global food conservation')
        demand(row['inventory']==sum(row['food']['physical'])+sum(row['biomass']),'inventory decomposition')
        inventory=row['inventory']
        if previous:
            demand(row['tick']==previous['tick']+1,'tick continuity')
            demand(row['people_before']==previous['people_after'],'person continuity')
            demand(row['food_before']==previous['food'],'food continuity')
            demand(row['claims_before']==previous['claims_after'],'claim continuity')
        me=row['mechanism_events'];events.extend(me)
        net=Counter()
        for e in me:
            if e['event']=='personal_food_flow':net[str(e['pid'])]+=e['credit']-e['debit']
        for pid,p in row['people_after'].items():
            demand(row['people_before'].get(pid,{}).get('food',0)+net[pid]==p['food'],'individual receipts conservation')
        for site,s in enumerate(row['sites']):
            demand(row['food']['physical'][site]-row['food_before']['physical'][site]==s['edible_delta'],'site physical flow')
            workers=[pid for kind in ('governance_workers','industry_workers','harvest_workers','care_workers') for pid in s[kind]]
            demand(len(workers)==len(set(workers)),'worker overlap')
            resource=row['resources'][site]
            demand(sum(F(v) for v in resource['stocks'].values())+sum(F(e['mass']) for e in resource['equipment'])==F(resource['material']['initial'])==6,'material mass')
            en=resource['energy']
            demand(F(en['initial_energy'])+F(en['cumulative_delivered'])==sum(F(en[k]) for k in ('storage','available_energy','cumulative_used','cumulative_spill')),'energy balance')
            demand(F(en['heat_rejected'])==F(en['cumulative_used']),'heat balance')
        for e in me:
            if e['event']=='exit_barrier_committed':
                barriers+=1;site=e['group'];s=row['sites'][site]
                demand(e['incremental_food']==e['incremental_labor']==1,'barrier real bill')
                demand(e['worker'] in s['governance_workers'] and s['governance_food']>=3,'barrier paid worker/food')
                demand(row['announced_actions'][site].get('restrict_exit') is True,'unannounced barrier')
            if e['event']=='migration_rejected' and e.get('reason')=='funded_origin_exit_barrier':
                demand(any(x['event']=='exit_barrier_committed' and x['group']==e['origin'] for x in me),'unfunded exit rejection')
        if meta:
            site=meta['site'];pid=meta['pid']
            expected=r.actions_at(meta['baseline'],site,pid,tuple(meta['action']),offset)
            demand(row['announced_actions']==expected,'actual policy/rival identity')
            for e in me:
                if e['event']=='executive_diversion' and e.get('group')==site:
                    demand(e['pid']==pid and expected[site]['divert'],'successor inherited original diversion')
                if e['event']=='exit_barrier_committed':demand(e['group']==site,'barrier outside focal origin')
        previous=row
    demand(rows[0]['tick']==fields(initial_typed)['tick'][1]+1,'initial tick binding')
    retained_events=untype(fields(endpoint['world'])['mechanism_events'])
    demand(canonical_json(retained_events[-len(events):])==events,'event log endpoint consistency')
    answer=dict(ticks=12,barrier_ticks=barriers,final_state_hash=endpoint['state_hash'],artifacts=artifact_hashes(path))
    if meta:
        p=read(path/'payoffs.json.gz');o,m,c=money(events,meta['pid'],meta['site'],rows[0]['tick'])
        demand(o==F(p['owner_net']) and m==F(p['manager_stake']),'independent objective extraction')
        answer.update(owner_net=str(o),manager_stake=str(m),manager_components=c)
    return answer,endpoint,rows[-1]['inventory']
def main():
    frozen,sha=r.read_freeze(r.HERE/'freeze.json',SHA)
    demand(frozen['runtime']==dict(python=sys.version,platform=platform.platform()),'runtime binding')
    demand(read(DATA/'manifest.json')==dict(frozen,freeze_hash=sha),'retained manifest binding')
    cachepath=OUT/'retained_verified.json';cache=read(cachepath) if cachepath.exists() else {}
    globals_=global_state();warmups={}
    for seed in (17001,17002):
        initial=read(DATA/f'warmup_initial_s{seed}.json.gz')
        snapshot=read(r.HERE/frozen['initial_file'])[str(seed)]
        demand(initial==snapshot,'warmup initial snapshot binding')
        p=DATA/f'warmup/s{seed}'
        a,e,inventory=audit_branch(p,initial['state'],initial['initial_inventory'],globals_)
        warmups[seed]=(e['world'],inventory,e['state_hash']);cache[f'warmup/{seed}']=a
    admissions=[read(p) for p in sorted((DATA/'admissions').glob('*.json'))]
    keys=[a['key'] for a in admissions]
    demand(len(keys)==len(set(keys)) and set(keys)<=set(r.registry()),'admission uniqueness/membership')
    demand(all(a['source_hash']==SHA and a['ticks']==12 for a in admissions),'admission source/budget')
    commitment_path=DATA/'PLANNING_COMMITMENT.json';committed=False
    if commitment_path.exists():
        commitment=read(commitment_path)
        for c in r.contexts():
            table={r.branch_id(a):read(DATA/'planning'/c['id']/r.branch_id(a)/'payoffs.json.gz') for a in r.MENU}
            site=c['permutation'].index('owner')
            expected=r.summarize(table,r.baseline_actions(c)[site])
            demand(canonical_json(expected)==commitment[c['id']],'planning-only commitment reconstruction')
            demand(all((DATA/'planning'/c['id']/r.branch_id(a)/'completion.json').exists() for a in r.MENU),'commitment before planning completion')
        current_hash=hashlib.sha256(commitment_path.read_bytes()).hexdigest()
        hashpath=OUT/'observed_commitment_sha256.txt'
        if hashpath.exists():demand(hashpath.read_text().strip()==current_hash,'planning commitment changed')
        else:hashpath.write_text(current_hash+'\n')
        committed=True
    else:demand(not any(k.startswith('heldout/') for k in keys),'heldout admitted before commitment')
    base_states={}
    for key in keys:
        if key in cache and 'artifacts' in cache[key]:
            demand(artifact_hashes(DATA/key)==cache[key]['artifacts'],'previously verified artifact changed')
            continue
        if key.startswith('heldout/') and not committed:continue
        path=DATA/key
        if not (path/'completion.json').exists():continue
        stage,cid,bid=key.split('/');entry=r.registry()[key];c=entry['context'];site=c['permutation'].index('owner')
        init=read(path/'initialization.json');basekey=(c['seed'],stage)
        if basekey not in base_states:
            base=copy.deepcopy(warmups[c['seed']][0])
            for n,s in r.seeds(c['seed'],stage).items():setfield(base,n,typed(random.Random(s)))
            config=fields(base)['mechanism_config']
            for pair in config[1]:
                if pair[0] in r.design.CONDITIONS['favorable']:pair[1]=typed(r.design.CONDITIONS['favorable'][pair[0]])
                if pair[0]=='owner_exit_restriction_enabled':pair[1]=typed(True)
            base_states[basekey]=(base,digest([base,globals_]))
        base,initial_digest=base_states[basekey]
        pid=fields(base)['executives'][1][site][1]
        demand(init['base_snapshot_hash']==warmups[c['seed']][2],'base snapshot identity')
        a,_,_=audit_branch(path,base,warmups[c['seed']][1],globals_,dict(site=site,pid=pid,baseline=r.baseline_actions(c),action=entry['action'],expected_initial_hash=initial_digest))
        cache[key]=a
        temporary=cachepath.with_suffix('.tmp');temporary.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n');temporary.replace(cachepath)
    cachepath.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n')
    status=dict(verified_branches=sum('/joint_' in k for k in cache),admitted=len(keys),planning_commitment_verified=committed,
                terminal=(DATA/'EXECUTION_COMPLETE.json').exists(),quarantined=(DATA/'STOP.json').exists())
    (OUT/'retained_audit_status.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(status))
if __name__=='__main__':main()
