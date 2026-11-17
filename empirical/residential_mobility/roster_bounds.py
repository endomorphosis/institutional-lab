"""Pooled completion bounds with unknown eligible-cohort membership."""
from fractions import Fraction as F
from . import observe as o, endpoint_bounds as e


def expand_interval(interval, known, optional):
    """Conservative ratio envelope, conditional on a nonempty completed cohort.

    Optional residents may each be absent from the universe or belong to any
    category. This deliberately relaxes all their endpoint/geography constraints.
    """
    if type(known) is not int or type(optional) is not int or known < 0 or optional < 0:
        raise ValueError('Require nonnegative integer cohort counts')
    low, high = interval['lower_count'], interval['upper_count']
    if type(low) is not int or type(high) is not int or not 0 <= low <= high <= known:
        raise ValueError('Invalid conditional count bounds')
    maximum = known + optional
    return {'lower_share_exact': str(F(low,maximum)) if maximum else None,
            'upper_share_exact': str(F(high+optional,maximum)) if maximum else None}


def bounds(previous, current):
    conditional = e.bounds(previous,current)  # Preserve all history validation.
    known = conditional['pooled']['eligible_person_observations']
    uncertainty = {'unknown_region_only':0,'unknown_age_only':0,'unknown_region_and_age':0}
    excluded = {'dead':0,'known_abroad':0,'known_under_one':0}
    observed_known = 0
    for p in current.residents:
        if not p.alive:
            excluded['dead'] += 1
        elif p.residence.region in o.ABROAD:
            excluded['known_abroad'] += 1
        elif p.birth_date is not None and o.age_bin(p.birth_date,current.observed_on) is None:
            # A known infant cannot enter the age-1+ cohort even with unknown region.
            excluded['known_under_one'] += 1
        else:
            region_unknown = p.residence.region is None
            age_unknown = p.birth_date is None
            if not region_unknown and not age_unknown:
                observed_known += 1
            else:
                key = ('unknown_region_and_age' if region_unknown and age_unknown
                       else 'unknown_region_only' if region_unknown else 'unknown_age_only')
                uncertainty[key] += 1
    if observed_known != known:
        raise ArithmeticError('Conditional cohort reconciliation failed')
    optional = sum(uncertainty.values())
    if known+optional+sum(excluded.values()) != len(current.residents):
        raise ArithmeticError('Current roster partition failed')
    return {'schema':'institutional-lab/modeled-roster-bounds/v1',
            'observed_on':conditional['observed_on'],'coverage':conditional['coverage'],
            'cohort_size':{'minimum':known,'maximum':known+optional,
                           'empty_completion_possible':known==0,
                           'nonempty_completion_possible':known+optional>0},
            'optional_members':uncertainty,'definitely_excluded':excluded,
            'category_share_bounds':{
                c:expand_interval(v,known,optional)
                for c,v in conditional['pooled']['category_bounds'].items()},
            'changed_residence_share_bounds':expand_interval(
                conditional['pooled']['changed_residence_bounds'],known,optional),
            'conditional_endpoint_bounds':conditional,
            'scope':'Conservative pooled coordinatewise outer bounds over completed current '
                    'rosters, conditional on at least one eligible current domestic resident age 1+. '
                    'Unknown region/age residents are optional cohort members with unrestricted '
                    'categories in this relaxation; shared geography/person constraints are ignored '
                    'for them. Known infants, deaths and current residents abroad remain excluded. '
                    'Not necessarily sharp or jointly attainable category bounds; no age-specific '
                    'completion claims, imputation, sampling confidence interval, benchmark-export '
                    'payload, empirical calibration or causal/institutional conclusion.'}
