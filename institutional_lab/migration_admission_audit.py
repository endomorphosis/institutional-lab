"""Read-only observation of actual integrated migration request processing."""
from collections import Counter
from copy import deepcopy
import json
from .integrated_society import IntegratedConfig, IntegratedSocietyWorld
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import _digest, _rng_states
from .multilevel import REGIMES


def context(world, household, destination):
    """Conditional physical quote, not a request or a full eligibility test."""
    payment,reason=world._migration_payment(household)
    return dict(household_size=len(household),
        adult_count=sum(world.people[p].age>=world.config.maturity for p in household),
        household_food=sum(world.people[p].food for p in household),
        occupied=len(world.living(group=destination)),capacity=world.config.group_capacity,
        destination_bank=world.societies[world.groups[destination]['society']]['bank'],
        payment_reason=reason,payment_sources=None if payment is None else [list(x) for x in payment],
        quote=world.admission_quote(household,destination))


class AdmissionAuditWorld(IntegratedSocietyWorld):
    """Instrumentation only: no replacements for selection, payment or admission."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.admission_request_audit=[]
        self._admission_phase_open=None

    def _migration_phase(self):
        # All mutable engine state copied, immutable technology explicitly shared.
        opening=deepcopy(self,{id(self.technology):self.technology})
        self._admission_phase_open=opening
        try:return super()._migration_phase()
        finally:self._admission_phase_open=None

    def apply_migration(self, household, destination, require_advantage=True):
        opening=self._admission_phase_open
        if opening is None:return super().apply_migration(household,destination,require_advantage)
        phase_context=context(opening,household,destination)
        current_context=context(self,household,destination)
        result=super().apply_migration(household,destination,require_advantage)
        self.admission_request_audit.append(dict(tick=self.tick,
            sequence=sum(r['tick']==self.tick for r in self.admission_request_audit),
            phase_open=phase_context,before_request=current_context,result=deepcopy(result)))
        return result


def run(*,seed=0,environment='abundant',ticks=12):
    if type(seed) is not int or type(ticks) is not int or not 1<=ticks<=24:
        raise ValueError('Integer seed and ticks in [1,24] required')
    if environment not in ('abundant','constrained'):raise ValueError('Unknown retained environment')
    world=AdmissionAuditWorld(seed=seed,config=IntegratedConfig(**dict(SETTINGS,
        environment=environment,horizon=ticks,exit_enabled=True)),regimes=REGIMES)
    initial_rng=_digest(_rng_states(world))
    for _ in range(ticks):world.step();world.check()
    rows=world.admission_request_audit
    summary=dict(requests=len(rows),accepted=sum(r['result']['accepted'] for r in rows),
        committed_person_moves=sum(len(r['result']['household']) for r in rows if r['result']['accepted']),
        food_cost=sum(r['result'].get('food_cost',0) for r in rows),
        reasons=dict(sorted(Counter(r['result']['reason'] for r in rows).items())),
        household_sizes=dict(sorted(Counter(str(r['before_request']['household_size']) for r in rows).items())),
        conditional_quote_reasons=dict(sorted(Counter(r['before_request']['quote']['reason'] for r in rows).items())),
        conditional_quote_accepted_but_request_rejected=sum(r['before_request']['quote']['accepted'] and not r['result']['accepted'] for r in rows),
        phase_to_request_quote_changed=sum(r['phase_open']['quote']!=r['before_request']['quote'] for r in rows),
        phase_to_request_acceptance_changed=sum(r['phase_open']['quote']['accepted']!=r['before_request']['quote']['accepted'] for r in rows),
        no_application_reasons=dict(sorted(Counter(e['reason'] for e in world.mechanism_events if e['event']=='migration_no_application').items())))
    return dict(seed=seed,environment=environment,ticks=ticks,initial_rng_sha256=initial_rng,
        final_rng_sha256=_digest(_rng_states(world)),observation_sha256=_digest(world.observations),
        summary=summary,requests=rows)


def evaluate():
    report=dict(schema='institutional-lab/migration-admission-audit/v1',settings=SETTINGS,
        initial_regimes=list(REGIMES),seeds=[0,1],ticks=12,
        cases=[run(seed=seed,environment=env) for env in ('abundant','constrained') for seed in (0,1)],
        scope='Actual requests from unchanged integrated household migration, not static matching or owner-loss estimates. '
              'Pure admission probes omit preference, governance and origin barrier screening; first rejection reason is ordered, not unique cause. '
              'Phase-opening versus current quotes expose processing state, not a causal order counterfactual. '
              'Four synthetic paths, fixed initial placement; no empirical inference or institutional ranking.')
    return json.loads(json.dumps(report))


if __name__=='__main__':print(json.dumps(evaluate(),separators=(",",":")))
