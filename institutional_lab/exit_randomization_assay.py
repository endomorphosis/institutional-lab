"""Synthetic exit-effect sensitivity to continuous versus tick-keyed streams."""
import json
from .exit_placement_assay import SETTINGS
from .paired_exit_assay import run_pair


def evaluate():
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in range(4):
            protocols={}
            for protocol in ('continuous','tick_stream_keyed'):
                pair=run_pair(seed=seed,ticks=12,config_overrides=dict(SETTINGS,environment=environment),randomization=protocol)
                protocols[protocol]={
                    'common_pre_intervention_initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],
                    'common_initial_rng_sha256':pair['common_initial_rng_sha256'],
                    'right_minus_left':pair['right_minus_left'],
                    'first_closing_rng_divergence_by_stream':pair['first_closing_rng_divergence_by_stream'],
                    'randomization_trace':pair.get('randomization_trace',[]),
                    'arms':[{'exit_enabled':a['exit_enabled'],'cohort':a['cohort'],
                             'committed_person_moves':a['committed_person_moves'],
                             'migration_food_cost':a['migration_food_cost'],
                             'observation_sha256':a['observation_sha256']} for a in pair['arms']]}
            left,right=[protocols[p] for p in ('continuous','tick_stream_keyed')]
            if any(left[k]!=right[k] for k in ('common_pre_intervention_initial_state_sha256','common_initial_rng_sha256')):
                raise ArithmeticError('Protocols must share their pre-intervention initialization')
            cases.append({'environment':environment,'seed':seed,'protocols':protocols,
                          'keyed_minus_continuous_exit_effect':{
                              field:right['right_minus_left'][field]-left['right_minus_left'][field]
                              for field in ('surviving_initial_people','initial_cohort_meals')}})
    return {'schema':'institutional-lab/exit-randomization-sensitivity/v1',
            'ticks':12,'settings':json.loads(json.dumps(SETTINGS)),
            'namespace':'paired-exit/v1','cases':cases,
            'scope':'Eight fixed initialization scenarios, each with two randomization protocols and two exit arms. '
                    'Keyed substreams rejoin at each tick boundary, not at person/event boundaries. '
                    'Continuous versus keyed outcomes compare distinct deterministic pseudorandom schedules; '
                    'differences are not estimates of bias or which protocol is correct. '
                    'No independent empirical observations, uncertainty estimate, welfare or institutional ranking.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
