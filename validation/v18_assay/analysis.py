"""Complete-matrix receipt analysis; never selects on heldout outcomes."""
import gzip,json
from fractions import Fraction as F
from pathlib import Path
from .runner import MENU,branch_id,contexts,registry
from validation.v17_assay.state import require,write_json

def exposure(path,site,pid):
    out=dict(requested_ticks=0,funded_ticks=0,unfunded_ticks=0,original_paid_ticks=0,
             original_diversion_ticks=0,funded_diversion_opportunity_ticks=0,announced_diversion_ticks=0,
             funded_observations=0,funded_detection_removals=0,all_departures=0,reappointments=0)
    with gzip.open(Path(path)/'ticks.jsonl.gz','rt') as f:
        for line in f:
            row=json.loads(line);events=row['mechanism_events']
            out['requested_ticks']+=bool(row['announced_actions'][site].get('restrict_exit'))
            out['funded_ticks']+=any(e['event']=='exit_barrier_committed' and e['group']==site for e in events)
            out['unfunded_ticks']+=any(e['event']=='exit_barrier_unfunded' and e['group']==site for e in events)
            out['original_paid_ticks']+=any(e['event']=='executive_stipend' and e.get('pid')==pid and e['group']==site for e in events)
            out['original_diversion_ticks']+=any(e['event']=='executive_diversion' and e.get('pid')==pid and e['group']==site for e in events)
            paid=any(e['event']=='executive_stipend' and e.get('pid')==pid and e['group']==site for e in events)
            out['funded_diversion_opportunity_ticks']+=paid and any(e['event']=='residual_settlement' and e['group']==site and e['available_before']>e['stipend'] for e in events)
            out['announced_diversion_ticks']+=bool(row['announced_actions'][site]['divert'])
            out['funded_observations']+=sum(e['event']=='diversion_observation' and e.get('pid')==pid and e.get('observed',False) and e.get('funded',False) for e in events)
            out['funded_detection_removals']+=sum(e['event']=='executive_transition' and e.get('old')==pid and e.get('group')==site and e.get('reason')=='funded_detection_removal' for e in events)
            out['all_departures']+=sum(e['event']=='executive_transition' and e.get('old')==pid and e.get('group')==site for e in events)
            out['reappointments']+=sum(e['event']=='executive_transition' and e.get('new')==pid and e.get('old')!=pid and e.get('group')==site for e in events)
    out['exposure_class']='no_funded_original_diversion_opportunity' if out['funded_diversion_opportunity_ticks']==0 else 'funded_original_diversion_opportunity'
    out['unpaid_eligibility']='not inferred from endpoint; paid opportunity certified by original stipend and remaining settlement funds'
    return out

def analyze(root):
    root=Path(root);require((root/'EXECUTION_COMPLETE.json').exists() and not (root/'STOP.json').exists(),'incomplete/quarantined matrix')
    admissions=[json.loads(p.read_text())['key'] for p in (root/'admissions').glob('*.json')]
    require(len(admissions)==432 and set(admissions)==set(registry()),'admission completeness')
    commitment=json.loads((root/'PLANNING_COMMITMENT.json').read_text());rows=[]
    for c in contexts():
        site=c['permutation'].index('owner');choice=commitment[c['id']];tables={}
        for stage in ('planning','heldout'):
            table={}
            for a in MENU:
                path=root/stage/c['id']/branch_id(a)
                require(json.loads((path/'completion.json').read_text())['status']=='complete','incomplete branch')
                with gzip.open(path/'payoffs.json.gz','rt') as f:p=json.load(f)
                pid=p['payoff']['sites'][site]['original_executive']
                table[branch_id(a)]=dict(owner_net=p['owner_net'],manager_stake=p['manager_stake'],manager_contract=p['manager_contract'],
                    exposure=exposure(path,site,pid),resident=p['payoff']['sites'][site]['resident'],
                    terminal_original_alive=p['payoff']['sites'][site]['original_executive_alive_at_endpoint'],
                    migration_attempts=p['payoff']['sites'][site]['migration_attempts'],actual_migrations=p['payoff']['sites'][site]['actual_migrations'])
            tables[stage]=table
        base=branch_id(choice['baseline']);held=tables['heldout']
        rows.append(dict(context=c,planning_selection=choice,
            heldout_owner_unilateral_gain=F(held[branch_id(choice['owner_unilateral'])]['owner_net'])-F(held[base]['owner_net']),
            heldout_manager_unilateral_gain=F(held[branch_id(choice['manager_unilateral'])]['manager_stake'])-F(held[base]['manager_stake']),
            heldout_owner_anticipation_gain=F(held[branch_id(choice['anticipated'])]['owner_net'])-F(held[base]['owner_net']),
            tables=tables))
    result=dict(scope='Paired realized gains of planning-selected finite policies; dependent contexts; not expected-value signs or ESS',rows=rows)
    write_json(root/'analysis.json.gz',result);return result
