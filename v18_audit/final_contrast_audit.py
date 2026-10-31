"""Independent post-terminal selection and contrast reconstruction from audited receipts."""
import json,gzip
from fractions import Fraction as F
from collections import Counter
from audit_retained import OUT,DATA,read,demand
from validation.v18_assay import runner as r

def main():
    demand((DATA/'EXECUTION_COMPLETE.json').exists() and not (DATA/'STOP.json').exists(),'terminal complete matrix required')
    checked=read(OUT/'retained_verified.json');commitment=read(DATA/'PLANNING_COMMITMENT.json')
    demand(all(k in checked for k in r.registry()),'every branch must first pass retained receipt audit')
    analyzed=read(DATA/'analysis.json.gz');by_context={row['context']['id']:row for row in analyzed['rows']}
    rows=[]
    for c in r.contexts():
        site=c['permutation'].index('owner');baseline=r.baseline_actions(c)[site]
        base=(baseline['rebate'],False,'first' if baseline['divert'] else 'honest')
        def value(stage,a,objective):return F(checked[f'{stage}/{c["id"]}/{r.branch_id(a)}'][objective])
        owner=lambda a:value('planning',a,'owner_net');manager=lambda a:value('planning',a,'manager_stake')
        owner_options=[a for a in r.MENU if a[2]==base[2]]
        manager_options=[a for a in r.MENU if a[:2]==base[:2]]
        # Strict-improvement scan retains first menu option on ties.
        def choose(options,fn):
            winner=options[0]
            for option in options[1:]:
                if fn(option)>fn(winner):winner=option
            return winner
        ob=choose(owner_options,owner);mb=choose(manager_options,manager)
        responses=[choose([a for a in r.MENU if a[:2]==(rebate,barrier)],manager) for rebate in (0,1,2) for barrier in (False,True)]
        anticipated=choose(responses,owner)
        selected=commitment[c['id']]
        for field,expected in [('baseline',base),('owner_unilateral',ob),('manager_unilateral',mb),('anticipated',anticipated)]:
            demand(tuple(selected[field])==expected,'receipt-reconstructed committed selection mismatch')
        demand(selected['manager_responses']==[list(x) for x in responses],'receipt-reconstructed manager responses')
        demand(F(selected['owner_regret'])==owner(ob)-owner(base)>=0,'planning owner finite-menu regret')
        demand(F(selected['manager_regret'])==manager(mb)-manager(base)>=0,'planning manager finite-menu regret')
        gains=dict(owner_unilateral=value('heldout',ob,'owner_net')-value('heldout',base,'owner_net'),
                   manager_unilateral=value('heldout',mb,'manager_stake')-value('heldout',base,'manager_stake'),
                   owner_anticipation=value('heldout',anticipated,'owner_net')-value('heldout',base,'owner_net'))
        for name,gain in gains.items():demand(gain==F(by_context[c['id']]['heldout_'+name+'_gain']),'reported heldout contrast mismatch')
        rows.append(dict(context=c,baseline=list(base),owner_unilateral=list(ob),manager_unilateral=list(mb),anticipated=list(anticipated),
                         heldout_realized_gains={k:str(v) for k,v in gains.items()}))
    signs={name:dict(Counter('positive' if F(row['heldout_realized_gains'][name])>0 else 'negative' if F(row['heldout_realized_gains'][name])<0 else 'zero' for row in rows)) for name in ('owner_unilateral','manager_unilateral','owner_anticipation')}
    result=dict(status='all exact receipt-derived planning choices and heldout contrasts match',logical_contexts=12,independent_state_seeds=2,
                interpretation='Paired realized gains only; dependent contexts, finite known menu, no expected-sign inference or ESS; anticipation is not unilateral Nash regret.',sign_counts=signs,rows=rows)
    (OUT/'FINAL_CONTRAST_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],sign_counts=signs)))
if __name__=='__main__':main()
