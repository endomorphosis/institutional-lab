"""Separate descriptive resident proxy; never part of owner/manager selection."""
import json
from fractions import Fraction as F
from audit_retained import OUT,DATA,read,demand
from validation.v18_assay import runner as r

def comparison(a,b):
    demand(set(a)==set(b),'original electorate mismatch')
    values={pid:F(b[pid]['value'])-F(a[pid]['value']) for pid in a}
    consumption=sum((F(b[pid]['consumption_value'])-F(a[pid]['consumption_value']) for pid in a),F())
    return dict(original_electorate_size=len(a),better=sum(x>0 for x in values.values()),worse=sum(x<0 for x in values.values()),equal=sum(x==0 for x in values.values()),
                summed_proxy_difference=str(sum(values.values(),F())),summed_discounted_consumption_difference=str(consumption),
                surviving_original_voters_difference=sum(b[p]['terminal_alive'] for p in b)-sum(a[p]['terminal_alive'] for p in a))

def main():
    demand((DATA/'EXECUTION_COMPLETE.json').exists() and not (DATA/'STOP.json').exists(),'complete matrix required')
    commit=read(DATA/'PLANNING_COMMITMENT.json');rows=[]
    for c in r.contexts():
        site=c['permutation'].index('owner');choice=commit[c['id']]
        def payoff(action):return read(DATA/'heldout'/c['id']/r.branch_id(action)/'payoffs.json.gz')['payoff']
        base=payoff(choice['baseline']);owner=payoff(choice['owner_unilateral'])
        entry=dict(context=c,baseline=choice['baseline'],selected_owner_action=choice['owner_unilateral'],
                   selected_owner_minus_baseline= comparison(base['sites'][site]['resident'],owner['sites'][site]['resident']),
                   endpoint_population_difference=owner['endpoint_population']-base['endpoint_population'],
                   births_difference=owner['actual_births']-base['actual_births'])
        chosen=choice['owner_unilateral']
        if chosen[1]:
            open_action=[chosen[0],False,chosen[2]];open_payoff=payoff(open_action)
            entry['chosen_restriction_minus_same_action_open']=comparison(open_payoff['sites'][site]['resident'],owner['sites'][site]['resident'])
        rows.append(entry)
    result=dict(scope='Descriptive original-electorate proxy only: pre-existing discounted consumption plus one-quarter discounted terminal food; not total social welfare, rights, consent, resistance or utility of all future people. Not a selection objective and no added mortality penalty.',rows=rows)
    (OUT/'RESIDENT_PROXY_DIAGNOSTIC.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Wrote 12 primary owner-choice resident-proxy comparisons, separately from private financial gains.')
if __name__=='__main__':main()
