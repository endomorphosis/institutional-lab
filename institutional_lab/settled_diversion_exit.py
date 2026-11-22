"""A constructed, sequenced extraction then relocation counterfactual."""
from copy import deepcopy
from dataclasses import replace
import json
from .integrated_society import IntegratedConfig,IntegratedSocietyWorld
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest,_rng_states
from .multilevel import REGIMES

SETUP=dict(SETTINGS,environment='abundant',exit_enabled=False,horizon=7,maximum_age=100,
           fertility_probability_low=0.,fertility_probability_high=0.,conflict_enabled=False,
           resistance_enabled=False,distribution_cash_limit=4,private_tax_per_adult=4)

class CaptureWorld(IntegratedSocietyWorld):
    def _tax_and_settle(self):
        self.onset=deepcopy(self,{id(self.technology):self.technology})
        return super()._tax_and_settle()


class MissingOnsetActors(ArithmeticError):
    """The declared opening executive or focal singleton does not exist."""


def prepare(*, seed=0, environment='abundant'):
    w=CaptureWorld(seed=seed,config=IntegratedConfig(**dict(SETUP, environment=environment)),regimes=REGIMES)
    w.step()
    base=w.onset;base.__class__=IntegratedSocietyWorld;base._integrated_in_step=False
    executive=base.executives[0]
    households=sorted(h for h in base.households(0) if len(h)==1 and h[0]!=executive)
    if executive is None or not households:raise MissingOnsetActors('Protocol qualification failed')
    household=households[0];claim,role=base._migration_class(household[0])
    base.observations=[dict(tick=1,pid=household[0],group=site,claimholder=claim,executive=role,
        consumption=2,stock_change=change) for site,change in ((0,0),(1,4))]
    return base,executive,household


def cash_summary(events,executive):
    source=[r for r in events if r['source']=='bank:0' and r['destination'].startswith('person:')]
    return dict(source_tax=sum(r['amount'] for r in events if r['destination']=='bank:0' and r['cause']=='explicit_private_tax'),
        source_diversion=sum(r['amount'] for r in source if r['cause']=='executive_diversion'),
        source_stipend=sum(r['amount'] for r in source if r['cause']=='executive_stipend'),
        source_dividends=sum(r['amount'] for r in source if r['cause']=='cash_dividend'),
        original_executive_source_cash=sum(r['amount'] for r in source if r['destination']==f'person:{executive}'))


def _evaluate(*, audit_effective, resident_records=None, prepared=None, require_first_stages=True):
    if type(audit_effective) is not bool:raise ValueError("audit_effective must be Boolean")
    if prepared is None:
        base,executive,household=prepare()
    else:
        original,executive,household=prepared
        base=deepcopy(original,{id(original.technology):original.technology})
    settings=dict(SETUP, environment=base.config.environment)
    arms=[]
    if resident_records is not None:
        resident_records['baseline'] = {p.pid: p.group for p in base.living()}
        resident_records['arms'] = []
    base.config=replace(base.config,audit_effective=audit_effective);base.mechanism_config=base.config
    for request in (False,True):
        for gate in (False,True):
            w=deepcopy(base,{id(base.technology):base.technology});cursor=len(w.adapter_ledger.events)
            w.set_actions([dict(divert=request,divert_actor=executive),{},{}])
            token=w.adapter_ledger.begin(w._accounts());w._tax_and_settle()
            w.adapter_ledger.reconcile(token,w._accounts(),tick=w.tick,phase='constructed_onset_settlement');w.check()
            onset_events=w.adapter_ledger.events[cursor:];settlement=cash_summary(onset_events,executive)
            after_settlement=_digest(dict(accounts=w._accounts(),rng=_rng_states(w),pending=w.pending_removals,events=onset_events))
            pending=deepcopy(w.pending_removals)
            w.config=replace(w.config,exit_enabled=gate);w.mechanism_config=w.config
            inventory=w.inventory();rng=_rng_states(w)
            result=w.apply_migration(household,1,require_advantage=True);w.check()
            if _rng_states(w)!=rng:raise ArithmeticError('Onset migration consumed RNG')
            move_cost=inventory-w.inventory();followcursor=len(w.adapter_ledger.events)
            w.config=replace(w.config,exit_enabled=False);w.mechanism_config=w.config;w.set_actions([{}, {}, {}])
            history=[]
            for _ in range(6):
                w.step();w.check()
                history.append(dict(tick=w.tick,source_executive=w.executives[0],original_executive_alive=w.people[executive].alive,
                    migrant_site=w.people[household[0]].group,migrant_alive=w.people[household[0]].alive,
                    closing_rng_sha256=_digest(_rng_states(w))))
            if resident_records is not None:
                resident_records['arms'].append(dict(
                    observations=[row.copy() for row in w.observations if row['tick'] > base.tick],
                    terminal={pid: (w.people[pid].alive, w.people[pid].food, w.people[pid].group)
                              for pid in resident_records['baseline']}))
            arms.append(dict(request=request,exit_gate=gate,onset_settlement=settlement,
                after_settlement_sha256=after_settlement,onset_pending_removals=pending,
                migration_result=result,migration_food_cost=move_cost,
                followup=cash_summary(w.adapter_ledger.events[followcursor:],executive),
                total=cash_summary(w.adapter_ledger.events[cursor:],executive),history=history,
                source_cash_events=[r for r in w.adapter_ledger.events[cursor:] if r['source']=='bank:0'],
                audit_events=[e for e in w.mechanism_events if e['event'] in ('audit_removal','stale_audit_ignored')],
                observation_sha256=_digest(w.observations),adapter_journal_sha256=_digest(w.adapter_ledger.report())))
    for offset in (0,2):
        if arms[offset]['after_settlement_sha256']!=arms[offset+1]['after_settlement_sha256']:raise ArithmeticError('Exit affected earlier settlement')
        if require_first_stages and arms[offset]['onset_settlement']['source_diversion']!=offset//2:raise ArithmeticError('Diversion first stage failed')
        if arms[offset]['migration_result']['accepted'] or (require_first_stages and not arms[offset+1]['migration_result']['accepted']):raise ArithmeticError('Movement first stage failed')
    fields=tuple(arms[0]['total'])
    return json.loads(json.dumps(dict(schema='institutional-lab/settled-diversion-exit/v1',settings=settings if audit_effective else dict(settings,audit_effective=False),
        executive=executive,household=list(household),constructed_observations=base.observations,
        onset_governance_funded=[base.governance_funded(i) for i in (0,1)],common_initial_rng_sha256=_digest(_rng_states(base)),
        arms=arms,interaction={f:arms[3]['total'][f]-arms[1]['total'][f]-arms[2]['total'][f]+arms[0]['total'][f] for f in fields},
        scope='Constructed one-shot settlement then explicit relocation; later exit disabled and request cleared. Actual receipts, no grants or equity measure. '+('Audit/removal retained' if audit_effective else 'Diversion audit disabled at onset')+'; not automatic behavioral exit or empirical evidence.')))

def evaluate(*, audit_effective=True):
    return _evaluate(audit_effective=audit_effective)


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
