"""Read-only post-terminal mechanism descriptions; never retunes frozen selection."""
import gzip,json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from audit_retained import DATA,OUT,demand,read
from validation.v18_assay import runner as r
from validation.v18_assay.analysis import exposure

def branch(stage,context,action):
    path=DATA/stage/context['id']/r.branch_id(action)
    site=context['permutation'].index('owner');payoff=read(path/'payoffs.json.gz')
    pid=payoff['payoff']['sites'][site]['original_executive'];events=[];paid=0
    with gzip.open(path/'ticks.jsonl.gz','rt') as f:
        for line in f:
            row=json.loads(line);events.extend(row['mechanism_events'])
            paid+=any(e['event']=='exit_barrier_committed' and e['group']==site for e in row['mechanism_events'])
    attempts=[e for e in events if e['event'] in ('migration_committed','migration_rejected') and e.get('origin')==site]
    accepts=[e for e in attempts if e['event']=='migration_committed']
    refusals=[e for e in attempts if e['event']=='migration_rejected' and e.get('reason')=='funded_origin_exit_barrier']
    return dict(owner_net=payoff['owner_net'],manager_stake=payoff['manager_stake'],paid_barrier_ticks=paid,
                origin_attempts=len(attempts),origin_accepted_moves=len(accepts),origin_barrier_refusals=len(refusals),
                rejection_reasons=dict(Counter(e.get('reason','accepted') for e in attempts)),
                original_manager_exposure=exposure(path,site,pid),original_pid=pid,
                origin_attempt_rows=attempts)

def main():
    demand((DATA/'EXECUTION_COMPLETE.json').exists() and not (DATA/'STOP.json').exists(),'terminal complete matrix required')
    demand((OUT/'observed_commitment_sha256.txt').exists(),'independent planning commitment gate required')
    rows=[]
    for stage in ('planning','heldout'):
        for c in r.contexts():
            for rebate in (0,1,2):
                for schedule in r.SCHEDULES:
                    off=branch(stage,c,(rebate,False,schedule));on=branch(stage,c,(rebate,True,schedule))
                    if not on['paid_barrier_ticks']:category='restriction_requested_but_never_paid'
                    elif on['origin_barrier_refusals']:
                        category=('observed_origin_refusals_and_fewer_matched_moves' if on['origin_accepted_moves']<off['origin_accepted_moves']
                                  else 'observed_origin_refusals_without_fewer_matched_moves')
                    elif on['origin_accepted_moves']==off['origin_accepted_moves'] and on['origin_attempts']==off['origin_attempts']:
                        category='paid_resource_cost_without_observed_exit_response'
                    else:category='paid_resource_and_state_effects_without_direct_origin_refusal'
                    rows.append(dict(stage=stage,context=c,rebate=rebate,manager_schedule=schedule,category=category,
                        owner_paid_restriction_minus_open=str(F(on['owner_net'])-F(off['owner_net'])),
                        manager_paid_restriction_minus_open=str(F(on['manager_stake'])-F(off['manager_stake'])),open=off,restriction=on))
    out=dict(scope='Supplemental descriptive matched restriction-on/off comparisons only; frozen primary choices unchanged.',
        warnings=[
            'A paid barrier consumes labor and food even without migration; a receipt difference alone is not an exit-blocking benefit.',
            'An origin refusal precedes later admission checks and need not represent an otherwise feasible move.',
            'Paired branches share initial RNG, not event-indexed shocks after endogenous draw divergence. Branch differences cannot cleanly identify mediation by exit versus resource costs.',
            'No observed exit response is a cost/resource-effect or nonidentification case, not successful commitment or deterrence.',
            'Manager exposure refers only to the original PID and actual funded opportunity; successor office receipts are excluded.'
        ],rows=rows)
    with gzip.open(OUT/'supplemental_mechanisms.json.gz','wt') as f:json.dump(out,f,indent=2)
    print('Wrote 216 matched on/off branch descriptions; no policy selection changed.')
if __name__=='__main__':main()
