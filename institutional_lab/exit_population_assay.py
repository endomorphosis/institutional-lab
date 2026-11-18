"""Arm-specific founder and entrant accounting under exit policies."""
import json
from .paired_exit_assay import run_pair
from .exit_placement_assay import SETTINGS


def evaluate():
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in range(4):
            for protocol in ('continuous','tick_stream_keyed'):
                pair=run_pair(seed=seed,ticks=24,config_overrides=dict(SETTINGS,environment=environment),
                              randomization=protocol,track_entry_cohorts=True)
                arms=[]
                for a in pair['arms']:
                    ledger=a['entry_cohorts'];founders=ledger['cohorts'][0]
                    entrants={k:ledger['total'][k]-founders[k] for k in ledger['total']}
                    if (founders['realized_meals']!=a['cohort']['initial_cohort_meals']
                        or entrants['realized_meals']!=a['cohort']['entrant_meals']
                        or entrants['opening_alive_person_ticks']!=a['cohort']['entrant_observed_person_ticks']
                        or entrants['living_people']!=a['cohort']['living_entrants']):
                        raise ArithmeticError('Entry partition must reconcile with independent founder/entrant recorder sums')
                    arms.append({'exit_enabled':a['exit_enabled'],'entry_cohorts':ledger,'entrants':entrants,
                                 'observation_sha256':a['observation_sha256']})
                deltas={partition:{k:arms[1]['entry_cohorts']['total'][k]-arms[0]['entry_cohorts']['total'][k]
                                   if partition=='total' else arms[1][partition][k]-arms[0][partition][k]
                                   for k in arms[0]['entry_cohorts']['total']}
                        for partition in ('total','entrants')}
                deltas['founders']={k:deltas['total'][k]-deltas['entrants'][k] for k in deltas['total']}
                cases.append({'environment':environment,'seed':seed,'protocol':protocol,
                              'initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],
                              'initial_rng_sha256':pair['common_initial_rng_sha256'],
                              'arms':arms,'enabled_minus_disabled':deltas})
    return {'schema':'institutional-lab/exit-population-cohorts/v1','ticks':24,
            'settings':json.loads(json.dumps(SETTINGS)),'cases':cases,
            'scope':'Eight fixed scenarios under two RNG protocols; same initial founders, policy-dependent entrants. '
                    'Whole-population realized totals decompose exactly into founders and entrants. '
                    'Entrants sharing entry tick across arms are not matched people or a common counterfactual cohort. '
                    'More total meals can reflect more people rather than better nutrition. '
                    'No fertility calibration, human causal inference, welfare scalar, uncertainty interval or ESS claim.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
