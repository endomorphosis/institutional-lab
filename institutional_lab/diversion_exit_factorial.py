"""Audited original-executive diversion request crossed with constrained exit gate."""
from copy import deepcopy
from dataclasses import replace
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states,cohort_summary
from .multilevel import REGIMES

FIELDS=('source_tax','source_stipend','source_diversion','source_dividends',
        'original_executive_source_cash','initial_beneficiaries_source_cash','person_moves',
        'founder_meals','founder_survivors')


def run_case(seed,environment,ticks=12):
    base=IntegratedSocietyWorld(seed=seed,config=IntegratedConfig(**dict(SETTINGS,environment=environment,horizon=ticks)),regimes=REGIMES)
    executive=base.executives[0]
    if executive is None:raise ValueError('Original source executive required')
    beneficiaries=sorted({s.beneficiary for s in base.claim_books[0].slots if s.beneficiary is not None})
    founders=tuple(p.pid for p in base.living());arms=[];worlds=[]
    initial_rng=_rng_states(base)
    for exit_enabled in (False,True):
        for request in (False,True):
            w=deepcopy(base,{id(base.technology):base.technology})
            w.config=replace(w.config,exit_enabled=exit_enabled);w.mechanism_config=w.config
            w.set_actions([dict(divert=request,divert_actor=executive),{},{}])
            if _rng_states(w)!=initial_rng:raise ArithmeticError('Initial RNG mismatch')
            worlds.append(w)
    rng_history=[[] for _ in worlds]
    for tick in range(1,ticks+1):
        for i,w in enumerate(worlds):
            w.step();w.check();rng_history[i].append(_digest(_rng_states(w)))
    for i,w in enumerate(worlds):
        rows=[r for r in w.adapter_ledger.events if r['source']=='bank:0' and r['destination'].startswith('person:')]
        cohort=cohort_summary(founders,w.observations,[p.pid for p in w.living()],ticks)
        values=dict(source_tax=sum(r['amount'] for r in w.adapter_ledger.events if r['destination']=='bank:0' and r['cause']=='explicit_private_tax'),
            source_stipend=sum(r['amount'] for r in rows if r['cause']=='executive_stipend'),
            source_diversion=sum(r['amount'] for r in rows if r['cause']=='executive_diversion'),
            source_dividends=sum(r['amount'] for r in rows if r['cause']=='cash_dividend'),
            original_executive_source_cash=sum(r['amount'] for r in rows if r['destination']==f'person:{executive}'),
            initial_beneficiaries_source_cash=sum(r['amount'] for r in rows if int(r['destination'].split(':')[1]) in beneficiaries),
            person_moves=sum(len(e['household']) for e in w.mechanism_events if e['event']=='migration_committed'),
            founder_meals=cohort['initial_cohort_meals'],founder_survivors=cohort['surviving_initial_people'])
        arms.append(dict(exit_enabled=bool(i//2),diversion_request=bool(i%2),outcomes=values,
            original_executive_alive=w.people[executive].alive,final_source_executive=w.executives[0],
            source_cash_events=rows,source_closing_bank=w.societies[0]['bank'],
            observation_sha256=_digest(w.observations),adapter_journal_sha256=_digest(w.adapter_ledger.report()),
            closing_rng_sha256=rng_history[i]))
    effects={str(gate):{f:arms[2*gate+1]['outcomes'][f]-arms[2*gate]['outcomes'][f] for f in FIELDS} for gate in (0,1)}
    return dict(seed=seed,environment=environment,ticks=ticks,original_source_executive=executive,
        initial_source_beneficiaries=beneficiaries,common_initial_rng_sha256=_digest(initial_rng),arms=arms,
        request_effect_by_exit_gate=effects,interaction={f:effects['1'][f]-effects['0'][f] for f in FIELDS})


def evaluate():
    return dict(schema='institutional-lab/diversion-exit-factorial/v1',cases=[run_case(s,e) for e in ('abundant','constrained') for s in (0,1)],
        scope='Original-executive standing audited diversion request, not arbitrary tax extraction. Global exit gate preserves all admission and payment rules; no grants. Actual source cash transfers, not equity/profit/utility. Endogenous audit/removal/death/production paths and RNG divergence remain. No causal mediation or empirical extrapolation.')

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
