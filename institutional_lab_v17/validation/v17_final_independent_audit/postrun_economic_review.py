"""Read-only postrun interpretation checks, no model imports/transitions/selection changes.
Adds root-requested descriptive effective-minus-ineffective contrast; frozen
classification and summary bytes are never modified.
"""
import argparse,json,gzip,hashlib,collections
from pathlib import Path
from fractions import Fraction as F

def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def read(p):
 with gzip.open(p,'rt') if str(p).endswith('.gz') else open(p) as f:return json.load(f)
def exact(x):
 if isinstance(x,F):return str(x)
 if isinstance(x,dict):return {str(k):exact(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [exact(v) for v in x]
 return x

def review(root):
 require((root/'EXECUTION_COMPLETE.json').is_file(),'full execution not complete; no partial-study interpretation')
 a=read(root/'aggregate.json.gz');summary=read(root/'summary.json');index={c['context']['id']:c for c in a['contexts']};require(len(index)==30 and len(a['joint_worlds'])==60,'final matrix')
 classifications=collections.Counter();bycondition={};stake_reversals={'planning':0,'evaluation':0};negative_planning_feasible=0;positive_honesty=0
 for ctx in a['contexts']:
  condition=ctx['context']['condition'];bc=bycondition.setdefault(condition,collections.Counter())
  for row in ctx['by_rebate']:
   h=row['executive_h2'];e=h['evaluation'];margin=F(e['honesty_margin']);gain=F(e['immediate_private_gain']);loss=F(e['discounted_future_compensation_loss']);require(margin==loss-gain,'eval contract identity')
   feasible=F(e['actual_initial_diversion'])>0
   expected='unidentified_no_funded_initial_deviation' if not feasible else 'local_contract_incentive_failure' if margin<0 else 'unidentified_exact_contract_tie' if margin==0 else 'positive_honesty_margin_with_actual_removal' if e['funded_observation'] and e['actual_removal'] and loss>0 else 'positive_margin_without_identified_removal_channel'
   require(e['classification']==expected,'heldout classification')
   classifications[expected]+=1;bc[expected]+=1
   pm=F(h['planning_honesty_margin']);require(pm==F(h['planning_future_compensation_loss'])-F(h['planning_immediate_gain']),'planning contract identity')
   ps=sum(F(x['stake_inclusive_honesty_margin']) for x in h['planning_streams'])/2
   stake_reversals['planning']+=pm*ps<0;stake_reversals['evaluation']+=margin*F(e['stake_inclusive_honesty_margin'])<0
   nf=pm<0 and feasible;ph=pm>0 and expected=='positive_honesty_margin_with_actual_removal'
   require(h['local_contract_failure']==nf and h['corroborated_honesty_pattern']==ph,'frozen combined planning/evaluation flag')
   negative_planning_feasible+=nf;positive_honesty+=ph
 require(summary['h2_local_contract_failures']==negative_planning_feasible and summary['h2_corroborated_honesty_patterns']==positive_honesty,'frozen H2 summary unchanged arithmetic')
 agency=[]
 for seed in a['seeds']:
  for site in range(3):
   effective=index[f's{seed}_favorable_g{site}'];ineffective=index[f's{seed}_ineffective_audit_g{site}']
   for r in range(3):
    eh=effective['by_rebate'][r]['executive_h2'];ih=ineffective['by_rebate'][r]['executive_h2']
    agency.append(dict(seed=seed,site=site,rebate=r,planning_effective=F(eh['planning_honesty_margin']),planning_ineffective=F(ih['planning_honesty_margin']),planning_effective_minus_ineffective=F(eh['planning_honesty_margin'])-F(ih['planning_honesty_margin']),heldout_effective=F(eh['evaluation']['honesty_margin']),heldout_ineffective=F(ih['evaluation']['honesty_margin']),heldout_effective_minus_ineffective=F(eh['evaluation']['honesty_margin'])-F(ih['evaluation']['honesty_margin']),effective_classification=eh['evaluation']['classification'],ineffective_classification=ih['evaluation']['classification'],effective_feasible=eh['evaluation']['feasible_initial_deviation'],ineffective_feasible=ih['evaluation']['feasible_initial_deviation']))
 h1_selected=[];positive_all=0
 for contrast in a['matched_exit_contrasts']:
  seed,site=contrast['seed'],contrast['site'];op=index[f's{seed}_favorable_g{site}'];cl=index[f's{seed}_blocked_exit_g{site}'];selected=op['selected']['owner']['choice']
  for row in contrast['rows']:
   r=row['rebate'];x=op['by_rebate'][r]['owner_h1'];y=cl['by_rebate'][r]['owner_h1'];p=F(x['planning_owner_advantage_over_zero'])-F(y['planning_owner_advantage_over_zero']);v=F(x['evaluation_owner_advantage_over_zero'])-F(y['evaluation_owner_advantage_over_zero']);positive=r>0 and F(x['planning_owner_advantage_over_zero'])>0 and p>0 and F(x['evaluation_owner_advantage_over_zero'])>0 and v>0 and x['exit_identified']
   require(F(row['open_minus_blocked_planning_sharing_advantage'])==p and F(row['open_minus_blocked_evaluation_sharing_advantage'])==v and row['local_positive_pattern']==positive,'matched H1 arithmetic/classification');positive_all+=positive
   if r==selected:h1_selected.append(dict(seed=seed,site=site,selected_rebate=selected,selected_policy_positive_pattern=positive,exit_identified=x['exit_identified'],planning_open_minus_blocked=p,heldout_open_minus_blocked=v))
 require(summary['matched_h1_positive_patterns']==positive_all,'H1 frozen summary')
 slots=[]
 for ctx in a['contexts']:
  name=ctx['context']['id'];d=read(root/'decisions'/f'{name}.json')['choices']['12']['primary'];owner=d['selected']['owner']['choice'];details=[]
  for slot in range(4):
   proportional=all(F(v['slot_values'][slot])==F(v['owner_net'])/4 for v in d['expected'].values());choice=d['selected'][f'slot{slot}']['choice']
   if proportional:require(choice==owner,'proportional objectives chose different common-tie policy')
   details.append(dict(slot=slot,choice=choice,same_policy_as_owner=choice==owner,exact_quarter_expected_policy_vector=proportional))
  slots.append(dict(context=name,owner_choice=owner,slots=details,expected_policy_vectors={r:dict(owner_net=v['owner_net'],slot_values=v['slot_values']) for r,v in d['expected'].items()}))
 welfare=[]
 for joint in a['joint_worlds']:
  cell=joint['cell'];directory=root/'joint'/cell['id'];rows=[json.loads(s) for s in gzip.open(directory/'ticks.jsonl.gz','rt')];final=rows[-1]
  actual_deaths=sum(p['alive'] and not row['people_after'][pid]['alive'] for row in rows for pid,p in row['people_before'].items())
  for site,record in enumerate(joint['sites']):
   actual=record['actual_joint'];voters=actual['resident'];cons=sum(F(p['consumption_value']) for p in voters.values());utility=sum(F(p['value']) for p in voters.values())
   welfare.append(dict(joint=cell['id'],seed=cell['seed'],condition=cell['condition'],site=site,authority=record['authority_objective'],rebate=record['chosen_rebate'],first_divert=record['anticipated_first_divert'],original_voters=len(voters),surviving_original_voters=sum(p['terminal_alive'] for p in voters.values()),original_cohort_discounted_consumption_sum=cons,original_cohort_utility_sum=utility,original_cohort_utility_mean=utility/len(voters) if voters else None,all_person_actual_meals=sum(e['amount'] for row in rows for e in row['mechanism_events'] if e['event']=='consumption' and e['group']==site),actual_births=sum(e['event']=='birth' and e['group']==site for row in rows for e in row['reproductive_events']),whole_world_actual_deaths=actual_deaths,final_population=actual['terminal_population'],final_accessible_food=final['food']['available'][site],final_escrow=final['food']['claim_escrow'][site],final_signed_allowance=final['allowances'][site],actual_focal_migrations=len(actual['actual_migrations']),owner_return=F(actual['owner_net']),slot0_return=F(actual['slot_values'][0]),anticipation_errors=record['anticipation_errors']))
 return dict(scope='read-only independent final classification review and root-requested descriptive agency contrast; frozen summary unchanged; no added runs',frozen_summary=summary,independently_checked_contexts=30,independently_checked_joint_worlds=60,heldout_h2_classifications=dict(classifications),heldout_h2_by_condition={k:dict(v) for k,v in bycondition.items()},frozen_negative_planning_with_eval_feasibility=negative_planning_feasible,stake_margin_reversals=stake_reversals,paired_agency_contrast=agency,matched_h1_all_rebate_positive_patterns=positive_all,matched_h1_selected_policy_rows=h1_selected,primary_all_four_slot_diagnostics=slots,joint_common_welfare=welfare,limitations=['paired finite contexts, not independent societies','contract-only primary choice differs from offline stakeholder diagnostic','original voter cohort excludes children/newborns and retains dead/moved members','joint rival policies change; no isolated authority causality','positive margin with removal alone does not identify audit channel','owner successor claims and mortal voter terminal wealth have stipulated asymmetric horizons','no empirical calibration, complete constitution ranking or ESS'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 before={name:hashlib.sha256((args.results/name).read_bytes()).hexdigest() for name in ('aggregate.json.gz','summary.json','EXECUTION_COMPLETE.json')}
 result=review(args.results);after={name:hashlib.sha256((args.results/name).read_bytes()).hexdigest() for name in before};require(before==after,'frozen results changed during review');result['input_sha256']=before
 require(not args.output.exists(),'never overwrite independent final review');args.output.write_text(json.dumps(exact(result),indent=2)+'\n');print('PASS30 contexts,60 joint worlds; no source/result edits')
