"""Read-only, replay-verified realized-policy opportunity partitions."""
from fractions import Fraction as F
import re
from .cohort_labor_exit import simulate_cohort
from .lottery_cohort import simulate_lottery_cohort
from .state_gated_cohort import simulate_state_gated_cohort
from .empirical_exit_game import _hash

CATEGORIES=('not_demanding','demanding_unaffordable','eligible_rationed','admitted')
SCHEMAS={'institutional-lab/cohort-labor-exit/v1':'priority','institutional-lab/lottery-cohort-labor-exit/v1':'uniform_lottery','institutional-lab/state-gated-cohort/v1':'gated'}
MAX_NODES=200000
MAX_TEXT=8000000


def _preflight(report):
    stack=[(report,0)];nodes=0;text=0
    while stack:
        value,depth=stack.pop();nodes+=1
        if nodes>MAX_NODES or depth>32:raise ValueError('report structure budget exceeded')
        if type(value) is dict:
            if len(value)>1000 or any(type(k) is not str or len(k)>128 for k in value):raise ValueError('bounded string report keys required')
            stack.extend((v,depth+1) for v in value.values())
        elif type(value) is list:
            if len(value)>1000:raise ValueError('bounded report lists required')
            stack.extend((v,depth+1) for v in value)
        elif type(value) is str:
            text+=len(value)
            if len(value)>8000 or text>MAX_TEXT:raise ValueError('report text budget exceeded')
        elif type(value) is int:
            if value.bit_length()>64:raise ValueError('bounded report integers required')
        elif type(value) is not bool:raise ValueError('JSON-like report types required')


def _fraction(value):
    if type(value) is not str or len(value)>32 or re.fullmatch(r'[0-9]+(?:/[1-9][0-9]*)?',value) is None:raise ValueError('bounded plain nonnegative rational token required')
    return F(value)


def audit_opportunities(report):
    """Validate by deterministic replay, then count actual-policy resident opportunities.

    Reproducibility verifies model integrity, not source authenticity or empirical truth.
    """
    if type(report) is not dict:raise ValueError('trajectory report required')
    _preflight(report)
    schema=report.get('schema')
    if type(schema) is not str or schema not in SCHEMAS:raise ValueError('supported cohort trajectory schema required')
    inputs=report.get('inputs')
    base={'residents','labor_matrix','net_rewards','discount','initial_horizon','destination_capacity','gains_per_resident','seed','ticks','epsilon','initial_profile'}
    mode=SCHEMAS[schema];extra={'state_gates','admission_rule'} if mode=='gated' else ({'admission_rule'} if mode=='uniform_lottery' else set())
    if type(inputs) is not dict or set(inputs)!=base|extra:raise ValueError('exact normalized trajectory inputs required')
    args={k:v for k,v in inputs.items() if k not in ('residents','labor_matrix','net_rewards','gains_per_resident','discount','epsilon')}
    matrix=inputs['labor_matrix']
    if type(matrix) is not list or len(matrix)!=3 or any(type(row) is not list or len(row)!=3 for row in matrix):raise ValueError('three matrix rows required')
    args['labor_matrix']=[[ _fraction(v) for v in row] for row in matrix]
    for key,length in (('net_rewards',3),('gains_per_resident',2)):
        if type(inputs[key]) is not list or len(inputs[key])!=length:raise ValueError('bounded numeric vector required')
        args[key]=[_fraction(v) for v in inputs[key]]
    for key in ('discount','epsilon'):args[key]=_fraction(inputs[key])
    if mode=='gated':replay=simulate_state_gated_cohort(inputs['residents'],**args)
    elif mode=='uniform_lottery':
        if args.pop('admission_rule')!='uniform_lottery':raise ValueError('lottery rule mismatch')
        replay=simulate_lottery_cohort(inputs['residents'],**args)
    else:replay=simulate_cohort(inputs['residents'],**args)
    if _hash(report)!=_hash(replay):raise ValueError('trajectory differs from complete deterministic replay')
    totals={c:0 for c in CATEGORIES};breakdown={str(i):{s:{c:0 for c in CATEGORIES} for s in 'EUN'} for i in (0,1)}
    blocked=set();unaffordable=set();rationed=set();ticks=[];seen_departed=set()
    for row in replay['history']:
        partition={c:[] for c in CATEGORIES};moving=set(row['new_departure_ids'])
        for resident in row['pre_residents']:
            label=resident['id'];owner=resident['owner'];state=resident['labor_state']
            flags=row.get('effective_pre_policy_flags',{}).get(label,resident)
            demand=flags['demand_'+row['profile'][owner]]
            category='not_demanding' if not demand else ('demanding_unaffordable' if not flags['affordable'] else ('admitted' if label in moving else 'eligible_rationed'))
            if label in seen_departed:raise ValueError('departed resident recurs')
            partition[category].append(label);totals[category]+=1;breakdown[str(owner)][state][category]+=1
            if category in ('demanding_unaffordable','eligible_rationed'):blocked.add(label)
            if category=='demanding_unaffordable':unaffordable.add(label)
            if category=='eligible_rationed':rationed.add(label)
        if set(partition['admitted'])!=moving:raise ValueError('admission partition mismatch')
        eligible_count=len(partition['eligible_rationed'])+len(partition['admitted'])
        if len(moving)!=min(row['free_slots_before'],eligible_count):raise ValueError('actual admission does not exhaust eligible capacity')
        if partition['eligible_rationed'] and len(moving)!=row['free_slots_before']:raise ValueError('rationing without exhausted slots')
        seen_departed.update(moving)
        ticks.append(dict(opportunity=row['opportunity'],profile=row['profile'],counts={c:len(ids) for c,ids in partition.items()},resident_ids=partition))
    return dict(schema='institutional-lab/cohort-opportunity-audit/v1',trajectory_sha256=_hash(report),configuration_input_sha256=replay['input_sha256'],
        verification='Complete deterministic local replay equality; not source authentication or empirical observation.',
        total_resident_opportunities=sum(totals.values()),category_person_opportunities=totals,by_owner_and_current_labor_state=breakdown,
        unmet_demand_person_opportunities=totals['demanding_unaffordable']+totals['eligible_rationed'],unique_ever_blocked_ids=sorted(blocked),
        unique_ever_unaffordable_demander_ids=sorted(unaffordable),unique_ever_rationed_ids=sorted(rationed),ticks=ticks,
        limitations=['Realized-policy categories are mutually exclusive: no demand takes precedence over affordability.',
            'Repeated person-opportunities are not distinct residents or independent samples. Ever-blocked IDs may later be admitted.',
            'Simulated mechanism labels do not identify hidden real-world causes. Observed willingness, affordability, eligibility, admission and longitudinal IDs would be needed.',
            'No welfare ranking, causal effect, empirical validation or inference from population margins alone.'])
