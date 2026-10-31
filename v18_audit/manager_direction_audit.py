"""Original-person schedule exposure and receipt channels, separately by direction."""
import json,gzip
from fractions import Fraction as F
from audit_retained import OUT,DATA,read
from validation.v18_assay import runner as r

def opportunities(path,site,pid):
    answer=dict(announced=0,original_funded_opportunities=0,announced_and_original_funded=0,paid_diversions=0,observed_diversions=0,funded_removals=0,reappointments=0)
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:
        for line in f:
            row=json.loads(line);events=row['mechanism_events'];announced=row['announced_actions'][site]['divert']
            paid=any(e['event']=='executive_stipend' and e.get('pid')==pid and e.get('group')==site for e in events)
            funded=paid and any(e['event']=='residual_settlement' and e.get('group')==site and e['available_before']>e['stipend'] for e in events)
            answer['announced']+=announced;answer['original_funded_opportunities']+=funded;answer['announced_and_original_funded']+=announced and funded
            answer['paid_diversions']+=sum(e['event']=='executive_diversion' and e.get('pid')==pid and e.get('group')==site for e in events)
            answer['observed_diversions']+=sum(e['event']=='diversion_observation' and e.get('pid')==pid and e.get('observed',False) for e in events)
            answer['funded_removals']+=sum(e['event']=='executive_transition' and e.get('old')==pid and e.get('reason')=='funded_detection_removal' for e in events)
            answer['reappointments']+=sum(e['event']=='executive_transition' and e.get('new')==pid and e.get('old')!=pid for e in events)
    return answer

def main():
    cache=read(OUT/'retained_verified.json');contrasts=read(OUT/'FINAL_CONTRAST_AUDIT.json');rows=[]
    for item in contrasts['rows']:
        c=item['context'];site=c['permutation'].index('owner');base=item['baseline'];chosen=item['manager_unilateral']
        key=lambda a:f"heldout/{c['id']}/{r.branch_id(a)}"
        old=cache[key(base)]['manager_components'];new=cache[key(chosen)]['manager_components']
        deltas={k:str(F(new.get(k,0))-F(old.get(k,0))) for k in sorted(set(old)|set(new))}
        strategies={}
        for schedule in r.SCHEDULES:
            action=[base[0],base[1],schedule];path=DATA/key(action);p=read(path/'payoffs.json.gz')['payoff']['sites'][site]
            strategies[schedule]=dict(financial_value=cache[key(action)]['manager_stake'],original_pid=p['original_executive'],alive_at_endpoint=p['original_executive_alive_at_endpoint'],exposure=opportunities(path,site,p['original_executive']))
        rows.append(dict(context=c,baseline=base,selected=chosen,heldout_gain=item['heldout_realized_gains']['manager_unilateral'],receipt_channel_differences=deltas,all_baseline_owner_schedules=strategies))
    result=dict(scope='Original PID only; scheduled-and-funded opportunities separate from opportunities later outside a first-only schedule. No successor exposure substitution. Honest improvements and diversion improvements are different directions.',rows=rows)
    (OUT/'MANAGER_DIRECTION_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    for row in rows:
        print(row['context']['id'],row['baseline'][2]+'->'+row['selected'][2],row['heldout_gain'],{s:v['exposure']['announced_and_original_funded'] for s,v in row['all_baseline_owner_schedules'].items()},'repeated-minus-first',str(F(row['all_baseline_owner_schedules']['repeated']['financial_value'])-F(row['all_baseline_owner_schedules']['first']['financial_value'])))
if __name__=='__main__':main()
