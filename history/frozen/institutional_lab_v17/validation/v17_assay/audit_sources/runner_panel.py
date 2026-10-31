"""No-model-import frozen graph, warmup, commitments and full admission accounting."""
import argparse,gzip,hashlib,itertools,json
from pathlib import Path
import runner_retained as a

def contexts():return [dict(id=f's{s}_{c}_g{g}',seed=s,condition=c,site=g) for s in (17001,17002) for c in a.CONDITIONS for g in range(3)]
def specs():
 return [dict(id=f'plan_h{h}_s{s}_r{r}_d{int(d)}',kind='planning',horizon=h,stream=s,rebate=r,divert=d) for h,s,r,d in itertools.product((12,24),(0,1),(0,1,2),(False,True))]+[dict(id=f'eval_h12_r{r}_d{int(d)}',kind='evaluation',horizon=12,stream=None,rebate=r,divert=d) for r,d in itertools.product((0,1,2),(False,True))]
def joints():return [dict(id=f'joint_s{s}_{c}_p{i}',seed=s,condition=c,permutation=list(p),horizon=12) for s in (17001,17002) for c in a.CONDITIONS for i,p in enumerate(itertools.permutations(('owner','resident','slot0')))]
def registry():
 result={f'warmup/s{s}':dict(kind='warmup',ticks=12,seed=s) for s in (17001,17002)}
 for c in contexts():
  for b in specs():result[f"{b['kind']}/{c['id']}/{b['id']}"]=dict(kind=b['kind'],ticks=b['horizon'],context=c,branch=b)
 for j in joints():result['joint/'+j['id']]=dict(kind='joint',ticks=12,joint=j)
 return result

def verify_manifest(path,project):
 path=Path(path);project=Path(project);m=a.read(path);claimed=m.pop('freeze_hash');a.require(a.digest(m)==claimed,'freeze digest')
 a.require(m['contexts']==contexts() and m['branch_specifications']==specs() and m['joint_cells']==joints(),'frozen complete matrix')
 a.require(m['branch_budget']==15840 and m['warmup_budget']==24 and m['probability']==.65 and m['conditions']==a.CONDITIONS,'frozen design parameters')
 a.require(m['planning_seed_maps']=={str(s):{str(i):a.planning_seeds(s,i) for i in (0,1)} for s in (17001,17002)},'planning derivation freeze')
 a.require(m['prior_attempt_scan']['found']==[],'prior comparative attempt scan')
 mandatory={str(p.relative_to(project)) for folder in ('institutional_lab','validation/v17_assay') for p in (project/folder).glob('*.py')}
 mandatory|={'validation/v17_assay/PROTOCOL.md','validation/v17_assay/PLAN_SNAPSHOT.md','validation/v16_headroom/common_fixture.py','validation/v17_mechanisms/common_fixture.py'}
 a.require(mandatory<=set(m['sources']),'complete model/runner/fixture source coverage')
 for name,sha in m['sources'].items():a.require(hashlib.sha256((project/name).read_bytes()).hexdigest()==sha,'source '+name)
 for origin in m['audit_origins']:a.require(m['sources'][origin['snapshot']]==origin['sha256'],'audit source binding')
 active={Path(origin['snapshot']).name:origin['sha256'] for origin in m['audit_origins']}
 for filename in ('runner_panel.py','runner_retained.py','assay_receipt_recheck.py'):
  a.require(filename in active and hashlib.sha256((Path(__file__).parent/filename).read_bytes()).hexdigest()==active[filename],'active audit source differs frozen snapshot '+filename)
 a.require(len(m['initials'])==2,'exact initial index count')
 initials={}
 for e in m['initials']:
  ref=e['initial_ref'];shard=path.parent/ref['path'];a.require(hashlib.sha256(shard.read_bytes()).hexdigest()==ref['sha256'],'initial shard bytes');container=a.read(shard);a.require(container['schema']=='institutional-assay-initials/v1' and len(container['entries'])==2,'initial schema/count');item=container['entries'][ref['index']];i=item['initial'];a.require(item['seed']==e['seed']==i['seed'],'initial seed')
  a.require(a.digest(i)==ref['initial_hash'] and i['state_hash']==ref['state_hash']==a.digest([i['state'],i['globals']]),'initial fullstate digest')
  for k in ('config','mechanisms','technology','initial_food'):a.require(i[k]==e[k],'initial metadata '+k)
  w=a.decoded(i['state']);a.require(w['tick']==0 and w['seed']==e['seed'],'tickzero');a.require(i['initial_inventory']==1764 and i['initial_food']['physical']==[188]*3 and len(w['people'])==72,'exact initial inventory/population')
  a.require(w['config']['group_capacity']==26 and w['config']['fertility_probability_low']==.65 and w['config']['fertility_probability_high']==.65,'shared demography')
  a.require(w['mechanism_config']['global_birth_ceiling']==72 and w['mechanism_config']['exit_enabled'] is False and w['mechanism_config']['audit_effective'] is True and w['mechanism_config']['movement_fee_per_adult']==0 and w['mechanism_actions']==[dict(rebate=0,divert=False)]*3,'neutral warmup config')
  a.require(i['initial_report_check']['before']==i['initial_report_check']['after']==i['state_hash'],'initial report bracket');initials[e['seed']]=i
 a.require(set(initials)=={17001,17002},'two exact initial seeds');return m,claimed,initials

def audit_warmup(directory,initial,physical_check=None):
 path=Path(directory);done=a.read(path/'completion.json');endpoint=a.read(path/'endpoint_state.json.gz');report=a.read(path/'endpoint_report.json.gz');initial_state=a.decoded(initial['state']);final=a.decoded(endpoint['world']);globals_state=initial['globals']
 a.require(done['status']=='complete' and done['ticks']==12 and done['seed']==initial['seed'],'warmup completion')
 a.require(done['initial_state_hash']==initial['state_hash'] and done['state_hash']==endpoint['state_hash']==a.digest([endpoint['world'],globals_state]),'warmup state lineage')
 bracket=done['report_check'];a.require(bracket['before']==bracket['after']==done['state_hash'] and bracket['globals_before']==bracket['globals_after']==endpoint['globals_hash']==a.digest(globals_state),'warmup report bracket')
 a.require(done['rng_hashes']=={name:a.digest(a.raw_fields(endpoint['world'])[name]) for name in a.RNG_FIELDS},'warmup RNG checkpoint')
 a.require(done['actors']==a.actors_from(endpoint['world']),'warmup actors')
 with gzip.open(path/'ticks.jsonl.gz','rt') as f:rows=[json.loads(x) for x in f]
 a.require(len(rows)==12 and [r['tick'] for r in rows]==list(range(1,13)),'complete neutral warmup')
 events={k:list(initial_state[k]) for k in ('mechanism_events','circular_events','reproductive_events','conflict_events')};growth=initial_state['growth_total'];out=dict(initial_state['outflows']);people=None
 for row in rows:
  if people is not None:a.require(row['people_before']==people,'warmup person continuity')
  people=row['people_after'];growth+=row['growth']
  for k,v in row['outflows'].items():out[k]=out.get(k,0)+v
  for key in events:events[key].extend(row[key])
  for e in row['mechanism_events']:
   if e['event'] in ('residual_settlement','settlement_skipped'):a.require(e['rebate_announced']==0 and e['diversion_announced'] is False,'warmup neutral actions')
 a.require(final['tick']==12 and final['growth_total']==growth and final['outflows']==out,'warmup endpoint clock/ledger')
 for key in events:a.require(a.normalized(final[key])==a.normalized(events[key]),'warmup event history '+key)
 a.require(report['ledger']['remaining']==rows[-1]['inventory'] and report['ledger']['renewable_input']==growth and report['ledger']['outflows']==out,'warmup report ledger')
 a.require(final['mechanism_config']==initial_state['mechanism_config'] and final['mechanism_actions']==[dict(rebate=0,divert=False)]*3,'unchanged neutral warmup')
 if physical_check is not None:physical_check(rows,initial_state=initial_state)
 return endpoint['world']

def verify_decisions(root,source_hash):
 root=Path(root);commit=a.read(root/'PLANNING_COMMITMENT.json');claimed=commit.pop('commitment_hash');a.require(a.digest(commit)==claimed and commit['source_hash']==source_hash,'planning commitment digest/source')
 a.require(commit['planning_worlds']==720 and commit['planning_ticks']==12960 and commit['evaluation_admissions_so_far']==0,'planning commitment stage')
 required={f"decisions/{c['id']}.json" for c in contexts()};a.require(set(commit['decision_files'])==required,'complete decision commitment')
 decisions={}
 for c in contexts():
  filename=f"decisions/{c['id']}.json";path=root/filename;a.require(hashlib.sha256(path.read_bytes()).hexdigest()==commit['decision_files'][filename],'committed decision bytes');d=a.read(path);a.require(d['context']==c and set(d['choices'])=={'12','24'},'decision context/horizons')
  inputs={f"planning/{c['id']}/{b['id']}/payoffs.json.gz" for b in specs() if b['kind']=='planning'};a.require(set(d['planning_inputs'])==inputs,'planning-only exact input graph')
  for name,sha in d['planning_inputs'].items():a.require(hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,'planning input bytes')
  for horizon in (12,24):
   for variant,weight in (('primary',FRACTION_QUARTER),('stock0','0')):
    choice=d['choices'][str(horizon)][variant];a.require(choice['horizon']==horizon and str(choice['stock_weight'])==weight and choice['no_evaluation_outcomes_used'] is True,'selection horizon/weight/provenance')
  decisions[c['id']]=d
 return decisions,claimed,commit
FRACTION_QUARTER='1/4'

def json_numbers(value):
 if isinstance(value,a.F):return value.numerator if value.denominator==1 else str(value)
 if isinstance(value,dict):return {('true' if key is True else 'false' if key is False else str(key)):json_numbers(v) for key,v in value.items()}
 if isinstance(value,(tuple,list)):return [json_numbers(v) for v in value]
 return value

def authorization_from_payoffs(table,seed,site,horizon,stock_weight):
 a.require(set(table)==set(itertools.product(range(3),(False,True),(0,1))),'complete independent planning table')
 a.require(len({v['first_tick'] for v in table.values()})==1 and all(v['horizon']==horizon and v['last_tick']==v['first_tick']+horizon-1 for v in table.values()),'independent planning time metadata')
 rotate=(seed-17001+site)%3;order=[(rotate+i)%3 for i in range(3)];responses={};expected={}
 def maximize(values):
  ties=[r for r in order if values[r]==max(values.values())]
  return dict(choice=ties[0],ties=ties,strict=len(ties)==1,values=values)
 for r in range(3):
  pay=lambda d,s:table[r,d,s]['sites'][site]
  income={d:(a.F(pay(d,0)['executive_value'])+a.F(pay(d,1)['executive_value']))/2 for d in (False,True)};divert=income[True]>income[False]
  stake={d:sum(a.F(pay(d,stream)['executive_stake_diagnostic']['value']) for stream in (0,1))/2 for d in (False,True)}
  margin=income[False]-income[True];stake_margin=stake[False]-stake[True]
  responses[r]=dict(divert=divert,indifferent=income[False]==income[True],honesty_margin=margin,values=income,stake_inclusive_values=stake,stake_inclusive_honesty_margin=stake_margin,stake_ordering_reversal=margin*stake_margin<0,selection_scope='contract-only; stake diagnostic never changes selection')
  people=set(pay(divert,0)['resident']);a.require(people==set(pay(divert,1)['resident']),'paired electorate')
  field='value' if stock_weight else 'consumption_value'
  expected[r]=dict(owner_net=sum(a.F(pay(divert,stream)['owner_net']) for stream in (0,1))/2,slot_values=[sum(a.F(pay(divert,stream)['slot_values'][slot]) for stream in (0,1))/2 for slot in range(4)],resident={pid:sum(a.F(pay(divert,stream)['resident'][pid][field]) for stream in (0,1))/2 for pid in people})
 owner=maximize({r:expected[r]['owner_net'] for r in range(3)});slots=[maximize({r:expected[r]['slot_values'][slot] for r in range(3)}) for slot in range(4)]
 voters=set(expected[0]['resident']);a.require(all(set(expected[r]['resident'])==voters for r in range(3)),'candidate electorate')
 scores={r:0 for r in range(3)};contests=[]
 for left,right in itertools.combinations(range(3),2):
  yes=sum(expected[left]['resident'][pid]>expected[right]['resident'][pid] for pid in voters);no=sum(expected[right]['resident'][pid]>expected[left]['resident'][pid] for pid in voters)
  sign=int(yes>no)-int(no>yes);scores[left]+=sign;scores[right]-=sign
  contests.append(dict(a=left,b=right,a_votes=yes,b_votes=no,abstain=len(voters)-yes-no))
 resident=maximize(scores);resident.update(pairwise_contests=contests,electorate=sorted(voters,key=int))
 selected=dict(owner=owner,resident=resident,**{f'slot{i}':value for i,value in enumerate(slots)})
 for value in selected.values():value.update(divert=responses[value['choice']]['divert'],executive_indifferent=responses[value['choice']]['indifferent'])
 return json_numbers(dict(horizon=horizon,stock_weight=stock_weight,tie_order=order,executive_responses=responses,expected=expected,selected=selected,owner_rebate_advantage_over_zero=owner['values'][owner['choice']]-owner['values'][0],common_receipts=True,no_evaluation_outcomes_used=True))

def verify_authorizations(root,decisions):
 root=Path(root)
 for c in contexts():
  for horizon in (12,24):
   table={(r,d,stream):a.read(root/'planning'/c['id']/f'plan_h{horizon}_s{stream}_r{r}_d{int(d)}'/'payoffs.json.gz') for r,d,stream in itertools.product(range(3),(False,True),(0,1))}
   for key,weight in (('primary',a.F(1,4)),('stock0',a.F(0))):
    actual=decisions[c['id']]['choices'][str(horizon)][key];expected=authorization_from_payoffs(table,c['seed'],c['site'],horizon,weight)
    a.require(actual==expected,'independent planning authorization '+c['id']+' '+str(horizon)+' '+key)
 return dict(contexts=30,horizon_weight_tables=120,all_four_slots=True,planning_only=True)

def final_accounting(root,manifest,freeze_hash,commit):
 root=Path(root);expected=registry();records=[a.read(p) for p in (root/'admissions').glob('*.json')];a.require(len(records)==len(expected)==962 and {r['key'] for r in records}==set(expected),'all exact admissions')
 for r in records:
  a.require(all(r[k]==v for k,v in expected[r['key']].items()),'admission specification')
  a.require(r['time_ns']<commit['time_ns'] if r['kind'] in ('warmup','planning') else r['time_ns']>=commit['time_ns'],'planning-before-evaluation admission order')
  done=a.read(root/r['key']/'completion.json');a.require(done['status']=='complete' and done['ticks']==r['ticks'],'completed attempted horizon')
 a.require(sum(r['ticks'] for r in records if r['kind']=='warmup')==24 and sum(r['ticks'] for r in records if r['kind']!='warmup')==15840,'whole budget')
 a.require(not(root/'STOP.json').exists() and not list(root.rglob('failure.json')) and not list(root.rglob('QUARANTINED_DIAGNOSTIC.json')),'correctness quarantine')
 a.require(len(list(root.rglob('attempt.json')))==962,'attempt directory count')
 execution=a.read(root/'execution.json');done=a.read(root/'EXECUTION_COMPLETE.json');a.require(execution['freeze_hash']==done['freeze_hash']==freeze_hash and done['branch_worlds']==960 and done['branch_ticks']==15840 and done['warmup_ticks']==24,'final execution receipt')
 for stage,jobs in (('planning',contexts()),('evaluation',contexts()),('joint',joints())):
  for worker in range(execution['workers']):
   assigned=jobs[worker::execution['workers']];receipt=a.read(root/'workers'/f'{stage}_{worker}.json');a.require(receipt['status']=='complete' and receipt['jobs']==assigned,'worker assignments')
   keys=['joint/'+j['id'] for j in assigned] if stage=='joint' else [f"{stage}/{c['id']}/{b['id']}" for c in assigned for b in specs() if b['kind']==stage]
   a.require(receipt['completed']==keys,'worker completed sequence')
 return dict(branch_worlds=960,branch_ticks=15840,warmup_ticks=24,unique_admissions=962,exact_stage_order=True,zero_quarantine=True)

def verify_aggregate(root,decisions):
 root=Path(root);aggregate=a.read(root/'aggregate.json.gz');summary=a.read(root/'summary.json');a.require(aggregate['seeds']==[17001,17002] and aggregate['probability']==.65 and aggregate['branch_worlds']==960 and aggregate['branch_ticks']==15840 and aggregate['separate_warmup_ticks']==24,'aggregate design')
 a.require([r['context'] for r in aggregate['contexts']]==contexts() and [j['cell'] for j in aggregate['joint_worlds']]==joints(),'aggregate graph coverage')
 for result in aggregate['contexts']:
  c=result['context'];site=c['site'];decision=decisions[c['id']];auth=decision['choices']['12']['primary']
  a.require(result['selected']==auth['selected'] and result['horizon_diagnostic']==decision['choices']['24'] and result['stock_zero_diagnostic']==decision['choices']['12']['stock0'],'primary selection versus diagnostics')
  ev={(r,d):a.read(root/'evaluation'/c['id']/f'eval_h12_r{r}_d{int(d)}'/'payoffs.json.gz')['sites'][site] for r,d in itertools.product((0,1,2),(False,True))}
  response=lambda r:auth['executive_responses'][str(r)]['divert'];baseline=ev[0,response(0)]
  a.require([r['rebate'] for r in result['by_rebate']]==[0,1,2],'all rebate outcomes')
  for r,entry in enumerate(result['by_rebate']):
   actual=ev[r,response(r)];pred=auth['expected'][str(r)]
   a.require(entry['anticipated_divert']==response(r),'planning-selected executive response')
   a.require(a.F(entry['owner_forecast_error'])==a.F(actual['owner_net'])-a.F(pred['owner_net']),'evaluation forecast error')
   h1=entry['owner_h1'];a.require(a.F(h1['planning_owner_advantage_over_zero'])==a.F(pred['owner_net'])-a.F(auth['expected']['0']['owner_net']),'planning advantage')
   a.require(a.F(h1['evaluation_owner_advantage_over_zero'])==a.F(actual['owner_net'])-a.F(baseline['owner_net']),'paired evaluation advantage')
   h2=entry['executive_h2'];a.require(a.F(h2['planning_honesty_margin'])==a.F(auth['executive_responses'][str(r)]['honesty_margin']),'planned honesty margin reference')
   a.require(a.F(h2['evaluation']['honesty_margin'])==a.F(ev[r,False]['executive_value'])-a.F(ev[r,True]['executive_value']),'evaluated incentive reference')
 contrasts=aggregate['matched_exit_contrasts'];a.require([(c['seed'],c['site']) for c in contrasts]==list(itertools.product((17001,17002),range(3))),'matched contrast coverage')
 index={c['context']['id']:c for c in aggregate['contexts']}
 for contrast in contrasts:
  a.require([r['rebate'] for r in contrast['rows']]==[0,1,2],'matched contrast policies')
  seed=contrast['seed'];site=contrast['site']
  for r,record in enumerate(contrast['rows']):
   opened=index[f's{seed}_favorable_g{site}']['by_rebate'][r]['owner_h1'];blocked=index[f's{seed}_blocked_exit_g{site}']['by_rebate'][r]['owner_h1']
   a.require(a.F(record['open_minus_blocked_planning_sharing_advantage'])==a.F(opened['planning_owner_advantage_over_zero'])-a.F(blocked['planning_owner_advantage_over_zero']),'matched planning contrast')
   a.require(a.F(record['open_minus_blocked_evaluation_sharing_advantage'])==a.F(opened['evaluation_owner_advantage_over_zero'])-a.F(blocked['evaluation_owner_advantage_over_zero']),'matched evaluation contrast')
 for result in aggregate['joint_worlds']:
  cell=result['cell'];payoff=a.read(root/'joint'/cell['id']/'payoffs.json.gz')
  for site,record in enumerate(result['sites']):
   objective=cell['permutation'][site];auth=decisions[f"s{cell['seed']}_{cell['condition']}_g{site}"]['choices']['12']['primary'];selected=auth['selected'][objective];pred=auth['expected'][str(selected['choice'])];actual=payoff['sites'][site]
   a.require(record['site']==site and record['authority_objective']==objective and record['chosen_rebate']==selected['choice'] and record['anticipated_first_divert']==selected['divert'],'joint primary planning selection')
   a.require(record['actual_joint']==actual and record['neutral_background_prediction']==pred,'joint realized/predicted reference')
   errors=record['anticipation_errors'];a.require(a.F(errors['owner_net'])==a.F(actual['owner_net'])-a.F(pred['owner_net']) and a.F(errors['slot0'])==a.F(actual['slot_values'][0])-a.F(pred['slot_values'][0]),'joint owner/slot error')
   exec_pred=auth['executive_responses'][str(selected['choice'])]['values']['true' if selected['divert'] else 'false'];a.require(a.F(errors['executive_contract'])==a.F(actual['executive_value'])-a.F(exec_pred),'joint executive error')
   a.require({pid:a.F(v) for pid,v in errors['resident'].items()}=={pid:a.F(actual['resident'][pid]['value'])-a.F(value) for pid,value in pred['resident'].items()},'joint resident errors')
  a.require(result['endpoint_population']==payoff['endpoint_population'] and result['actual_births']==payoff['actual_births'],'joint population/birth reference')
 expected=dict(contexts=30,joint_worlds=60,branch_ticks=15840,warmup_ticks=24,positive_owner_rebate_contexts=sum(c['selected']['owner']['choice']>0 for c in aggregate['contexts']),strictly_advantageous_positive_owner_rebate_contexts=sum(c['positive_owner_rebate_strict_advantage'] for c in aggregate['contexts']),matched_h1_positive_patterns=sum(r['local_positive_pattern'] for c in aggregate['matched_exit_contrasts'] for r in c['rows']),h1_unidentified_policy_contrasts=sum(not r['open_policy_exit_response'] for c in aggregate['matched_exit_contrasts'] for r in c['rows'] if r['rebate']>0),h2_local_contract_failures=sum(r['executive_h2']['local_contract_failure'] for c in aggregate['contexts'] for r in c['by_rebate']),h2_corroborated_honesty_patterns=sum(r['executive_h2']['corroborated_honesty_pattern'] for c in aggregate['contexts'] for r in c['by_rebate']),counts_are_paired_descriptions_not_independent_samples=True)
 a.require(summary==expected,'compact summary counts');return expected

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--freeze',required=True);parser.add_argument('--project',required=True);parser.add_argument('--results');parser.add_argument('--output',required=True);args=parser.parse_args()
 m,freeze_hash,initials=verify_manifest(args.freeze,args.project);output=Path(args.output);output.mkdir(parents=True,exist_ok=True)
 if args.results is None:
  result=dict(freeze_hash=freeze_hash,source_files=len(m['sources']),initial_states=2,all_tick_zero=True,matrix_branches=960,branch_budget=15840,warmup_budget=24)
  (output/'FREEZE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return
 from assay_receipt_recheck import recheck,physical_rows
 root=Path(args.results);source_hash=a.digest(m['sources']);snapshots={seed:audit_warmup(root/'warmup'/f's{seed}',initial,physical_rows) for seed,initial in initials.items()};decisions,commit_hash,commit=verify_decisions(root,source_hash);records={}
 for c in contexts():
  for b in specs():
   key=f"{b['kind']}/{c['id']}/{b['id']}";path=root/key
   records[key]=a.audit_branch(path,snapshots[c['seed']],initials[c['seed']]['globals'],source_hash,receipt_check=recheck)
   print('AUDITED '+key,flush=True)
  for stream,rebate,divert in itertools.product((0,1),(0,1,2),(False,True)):
   pair=[]
   for h in (12,24):
    with gzip.open(root/'planning'/c['id']/f'plan_h{h}_s{stream}_r{rebate}_d{int(divert)}'/'ticks.jsonl.gz','rt') as f:pair.append([json.loads(x) for x in f])
   a.require(pair[0]==pair[1][:12],'independent common-stream horizon prefix')
 for cell in joints():
  actions=[]
  for site,objective in enumerate(cell['permutation']):
   selection=decisions[f"s{cell['seed']}_{cell['condition']}_g{site}"]['choices']['12']['primary']['selected'][objective];actions.append(dict(rebate=selection['choice'],divert=selection['divert']))
  key='joint/'+cell['id'];a.require(a.read(root/key/'initialization.json')['planning_commitment_hash']==commit_hash,'joint commitment link')
  records[key]=a.audit_branch(root/key,snapshots[cell['seed']],initials[cell['seed']]['globals'],source_hash,actions,recheck);print('AUDITED '+key,flush=True)
 verification=final_accounting(root,m,freeze_hash,commit);verification['authorizations']=verify_authorizations(root,decisions);verification['aggregate']=verify_aggregate(root,decisions)
 # Check sources again after all retained inspection, without stepping or importing model code.
 verify_manifest(args.freeze,args.project)
 verification.update(freeze_hash=freeze_hash,source_files=len(m['sources']),independent_branch_checks=len(records),independent_receipt_callbacks=True)
 (output/'ALL_BRANCH_AUDIT.json').write_text(json.dumps(dict(verification=verification,branches=records),indent=2)+'\n');print(json.dumps(verification,indent=2))

if __name__=='__main__':main()
