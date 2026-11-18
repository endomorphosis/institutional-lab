"""Balanced initial regime-to-site placement sensitivity of synthetic exit paths."""
from fractions import Fraction as F
from itertools import permutations
import json
from .multilevel import REGIMES
from .paired_exit_assay import run_pair

SETTINGS=dict(founders_per_group=10,group_capacity=32,initial_food=24,maximum_age=18,maturity=2,
              trace=True,genetic_strength=.4,genetic_mutation=0.,trait_mutation=0.,social_mutation=0.,
              reproductive_mutation=0.,fertility_probability_low=.5,fertility_probability_high=1.,
              status_threshold=100,partnership_limit=2,investment_endowment=2,bond_maintenance_cost=1,
              conflict_enabled=True,resistance_enabled=True,social_genetics_enabled=True,
              institutional_learning=0.,institutional_mutation=0.,monitoring_cost=0,
              private_tax_per_adult=1,distribution_cash_limit=8)
FIELDS=('surviving_initial_people','initial_cohort_meals')


def summarize(rows):
    """Equal-case descriptive summaries, not standard errors or inferential tests."""
    if not rows:raise ValueError('Require at least one retained pair')
    return {field:{'mean_exact':str(F(sum(r[field] for r in rows),len(rows))),
                   'minimum':min(r[field] for r in rows),'maximum':max(r[field] for r in rows),
                   'positive':sum(r[field]>0 for r in rows),'zero':sum(r[field]==0 for r in rows),
                   'negative':sum(r[field]<0 for r in rows)} for field in FIELDS}


def evaluate():
    placements=tuple(permutations(REGIMES))
    cases=[]
    for environment in ('abundant','constrained'):
        for seed in range(4):
            for placement in placements:
                pair=run_pair(seed=seed,ticks=12,config_overrides=dict(SETTINGS,environment=environment),regimes=placement)
                arms=pair['arms']
                origins={regime:{field:arms[1]['by_initial_site'][str(site)][field]-arms[0]['by_initial_site'][str(site)][field]
                                 for field in FIELDS} for site,regime in enumerate(placement)}
                cases.append({'environment':environment,'seed':seed,'initial_regimes':list(placement),
                    'common_pre_intervention_initial_state_sha256':pair['common_pre_intervention_initial_state_sha256'],
                    'common_initial_rng_sha256':pair['common_initial_rng_sha256'],
                    'first_closing_rng_divergence_by_stream':pair['first_closing_rng_divergence_by_stream'],
                    'right_minus_left':pair['right_minus_left'],'by_initial_regime_origin_differences':origins,
                    'arms':[{'exit_enabled':a['exit_enabled'],'cohort':a['cohort'],
                             'by_initial_site':a['by_initial_site'],
                             'committed_person_moves':a['committed_person_moves'],
                             'migration_food_cost':a['migration_food_cost'],
                             'observation_sha256':a['observation_sha256']} for a in arms]})
    summaries={}
    for environment in ('abundant','constrained'):
        selected=[c for c in cases if c['environment']==environment]
        summaries[environment]={
            'all_placements':summarize([c['right_minus_left'] for c in selected]),
            'by_placement':[{'initial_regimes':list(p),
                'summary':summarize([c['right_minus_left'] for c in selected if c['initial_regimes']==list(p)])} for p in placements],
            'by_initial_regime_origin':{r:summarize([c['by_initial_regime_origin_differences'][r] for c in selected]) for r in REGIMES},
            'within_seed_placement_ranges':[
                {'seed':seed,**{field:{'minimum':min(c['right_minus_left'][field] for c in selected if c['seed']==seed),
                                     'maximum':max(c['right_minus_left'][field] for c in selected if c['seed']==seed)} for field in FIELDS}}
                for seed in range(4)]}
    return {'schema':'institutional-lab/exit-placement-sensitivity/v1',
            'seeds':list(range(4)),'ticks':12,'settings':json.loads(json.dumps(SETTINGS)),
            'placements':[list(p) for p in placements],'cases':cases,'summaries':summaries,
            'scope':'All six initial rule-to-site permutations for each declared seed/environment; '
                    '48 paired synthetic cases. Each pair clones its own initialized world; different '
                    'placements are not asserted to share identical people or random draws. '
                    'Exit toggles apply to the whole three-site world, with spillovers and policy-dependent '
                    'later RNG paths. Initial-rule-origin labels follow initial people, not current '
                    'institutions or migrant destinations. Descriptive sensitivity only: no independent '
                    'replicates assumption, confidence interval, empirical welfare or institutional ranking.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
