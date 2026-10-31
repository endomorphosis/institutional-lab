"""Read only completed retained summaries/payoffs. Never imports or steps the model."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json,gzip,hashlib
ROOT=Path('/workspace/scratch/f3c063132eda/institutional_lab_v17')
RESULTS=ROOT/'validation/v17_assay/results'
OUT=Path('/tmp/v17_release_drafts')

def read(path):
    if path.suffix=='.gz':
        with gzip.open(path,'rt') as f:return json.load(f)
    return json.loads(path.read_text())
def exact(x):
    if isinstance(x,F):return str(x) if x.denominator!=1 else x.numerator
    if isinstance(x,dict):return {k:exact(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return list(map(exact,x))
    return x
def sign(x):return (F(x)>0)-(F(x)<0)
def stats(xs):
    xs=list(map(F,xs));return dict(n=len(xs),min=min(xs),max=max(xs),mean=sum(xs,F())/len(xs)) if xs else None

def main():
    complete=read(RESULTS/'EXECUTION_COMPLETE.json');assert complete['status']=='complete' and complete['all_attempts_complete']
    a=read(RESULTS/'aggregate.json.gz');contexts=a['contexts'];rows=[dict(context=c['context'],**r) for c in contexts for r in c['by_rebate']]
    conditions=list(dict.fromkeys(c['context']['condition'] for c in contexts));roles=['owner','resident','slot0','slot1','slot2','slot3']
    by_condition={}
    for condition in conditions:
        cs=[c for c in contexts if c['context']['condition']==condition];rs=[r for r in rows if r['context']['condition']==condition]
        by_condition[condition]=dict(contexts=len(cs),owner_positive=sum(c['selected']['owner']['choice']>0 for c in cs),owner_positive_strict=sum(c['positive_owner_rebate_strict_advantage'] for c in cs),owner_tie_selected=sum(c['selection_by_exact_tie'] for c in cs),h2_planning_signs=dict(Counter(sign(r['executive_h2']['planning_honesty_margin']) for r in rs)),h2_evaluation_classes=dict(Counter(r['executive_h2']['evaluation']['classification'] for r in rs)),h2_frozen_negative_planning_with_heldout_feasibility=sum(r['executive_h2']['local_contract_failure'] for r in rs),h2_corroborated=sum(r['executive_h2']['corroborated_honesty_pattern'] for r in rs),h2_sign_disagreements=sum(sign(r['executive_h2']['planning_honesty_margin'])!=sign(r['executive_h2']['evaluation']['honesty_margin']) for r in rs),selected_rebates={role:dict(Counter(c['selected'][role]['choice'] for c in cs)) for role in roles})
    selected_h1=[];matched=[]
    for c in contexts:
        r=c['selected']['owner']['choice'];h=c['by_rebate'][r]['owner_h1']
        selected_h1.append(dict(context=c['context'],choice=r,strict=c['positive_owner_rebate_strict_advantage'],tie=c['selection_by_exact_tie'],**h))
    for pair in a['matched_exit_contrasts']:
        matched.extend(dict(seed=pair['seed'],site=pair['site'],**r) for r in pair['rows'])
    stake=[]
    for r in rows:
        h=r['executive_h2'];p=F(h['planning_honesty_margin']);sp=sum((F(s['stake_inclusive_honesty_margin']) for s in h['planning_streams']),F())/2;e=h['evaluation']
        stake.append(dict(context=r['context'],rebate=r['rebate'],planning_contract=p,planning_stake=sp,planning_strict_reversal=p*sp<0,evaluation_contract=F(e['honesty_margin']),evaluation_stake=F(e['stake_inclusive_honesty_margin']),evaluation_strict_reversal=e['stake_ordering_reversal'],evaluation_components=e['stake_margin_components']))
    slots={role:dict(choice_differs_from_owner=sum(c['selected'][role]['choice']!=c['selected']['owner']['choice'] for c in contexts),positive_choices=sum(c['selected'][role]['choice']>0 for c in contexts),tie_selections=sum(len(c['selected'][role]['ties'])>1 for c in contexts),horizon24_choice_changes=sum(c['horizon_diagnostic']['primary']['selected'][role]['choice']!=c['selected'][role]['choice'] for c in contexts),stock0_choice_changes=sum(c['stock_zero_diagnostic']['selected'][role]['choice']!=c['selected'][role]['choice'] for c in contexts)) for role in roles}
    welfare=[];cache={}
    for c in contexts:
        ids=set(c['primary_electorate']);site=c['context']['site']
        for role in roles:
            chosen=c['selected'][role];p=RESULTS/'evaluation'/c['context']['id']/f"eval_h12_r{chosen['choice']}_d{int(chosen['divert'])}"/'payoffs.json.gz'
            if p not in cache:cache[p]=read(p)
            data=cache[p]['sites'][site]['resident'];assert set(data)==ids
            values=[F(data[pid]['value']) for pid in ids];cons=[F(data[pid]['consumption_value']) for pid in ids]
            for v in data.values():assert v['terminal_alive'] or F(v['terminal_food'])==0
            welfare.append(dict(context=c['context'],authority_objective=role,chosen_rebate=chosen['choice'],anticipated_divert=chosen['divert'],n=len(ids),sum=sum(values,F()),mean=sum(values,F())/len(ids),consumption_sum=sum(cons,F()),endpoint_alive=sum(v['terminal_alive'] for v in data.values()),endpoint_moved=sum(v['terminal_group']!=site for v in data.values()),evidence_path=str(p.relative_to(ROOT))))
    contrasts=[]
    for c in contexts:
        cr={x['authority_objective']:x for x in welfare if x['context']==c['context']}
        for role in roles[1:]:contrasts.append(dict(context=c['context'],authority_objective=role,minus_owner_mean=cr[role]['mean']-cr['owner']['mean']))
    joint=[]
    for j in a['joint_worlds']:
        pids=[];vals=[];cons=[];site_rows=[]
        for s in j['sites']:
            d=s['actual_joint']['resident'];pids+=list(d);vals +=[F(v['value']) for v in d.values()];cons +=[F(v['consumption_value']) for v in d.values()]
            site_rows.append(dict(site=s['site'],authority=s['authority_objective'],n=len(d),mean=sum((F(v['value']) for v in d.values()),F())/len(d),owner_forecast_error=F(s['anticipation_errors']['owner_net']),resident_forecast_error_mean=sum((F(v) for v in s['anticipation_errors']['resident'].values()),F())/len(d),slot0_forecast_error=F(s['anticipation_errors']['slot0']),executive_forecast_error=F(s['anticipation_errors']['executive_contract'])))
        assert len(pids)==len(set(pids))
        joint.append(dict(cell=j['cell'],n=len(vals),welfare_sum=sum(vals,F()),welfare_mean=sum(vals,F())/len(vals),consumption_sum=sum(cons,F()),endpoint_population=j['endpoint_population'],actual_births=j['actual_births'],sites=site_rows))
    summary=dict(status='completed runner evidence; independent economic seal pending',source_aggregate_sha256=hashlib.sha256((RESULTS/'aggregate.json.gz').read_bytes()).hexdigest(),by_condition=by_condition,h2_all_evaluation_classes=dict(Counter(r['executive_h2']['evaluation']['classification'] for r in rows)),h2_all_planning_signs=dict(Counter(sign(r['executive_h2']['planning_honesty_margin']) for r in rows)),h2_total_sign_disagreements=sum(sign(r['executive_h2']['planning_honesty_margin'])!=sign(r['executive_h2']['evaluation']['honesty_margin']) for r in rows),stake_planning_strict_reversals=sum(s['planning_strict_reversal'] for s in stake),stake_evaluation_strict_reversals=sum(s['evaluation_strict_reversal'] for s in stake),slots=slots,common_welfare_focal_contrasts={role:dict(signs=dict(Counter(sign(x['minus_owner_mean']) for x in contrasts if x['authority_objective']==role)),range=stats(x['minus_owner_mean'] for x in contrasts if x['authority_objective']==role)) for role in roles[1:]},joint_by_condition={condition:dict(populations=stats(j['endpoint_population'] for j in joint if j['cell']['condition']==condition),births=stats(j['actual_births'] for j in joint if j['cell']['condition']==condition),common_cohort_welfare=stats(j['welfare_mean'] for j in joint if j['cell']['condition']==condition)) for condition in conditions},independence='Paired descriptive records, not independent sample estimates; no confidence intervals or new selection criterion')
    detail=dict(summary=summary,selected_h1=selected_h1,matched_h1=matched,stake_rows=stake,common_welfare_focal=welfare,common_welfare_focal_contrasts=contrasts,joint_worlds=joint)
    (OUT/'release_descriptives.json').write_text(json.dumps(exact(detail),indent=2)+'\n')
    print(json.dumps(exact(summary),indent=2))
if __name__=='__main__':main()
