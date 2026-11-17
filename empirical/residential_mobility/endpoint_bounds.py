"""Conservative endpoint-completion bounds, not imputation or survey uncertainty."""
from fractions import Fraction as F
from . import observe as o


def feasible_categories(previous, current):
    """Overapproximate categories consistent with the pair's supplied facts.

    History-wide identity checks are the caller's responsibility. No geography
    is inferred from names or from other persons/waves.
    """
    if not isinstance(current, o.Residence) or current.region != o.DOMESTIC:
        raise ValueError('Require a known domestic current residence')
    if previous is not None and not isinstance(previous, o.Residence):
        raise ValueError('Require a Residence or missing prior endpoint')
    if previous is None or previous.region is None:
        return tuple(o.CATS)
    if previous.region in o.ABROAD:
        return ('from_abroad',)
    # Stable dwelling identity overrides missing fields, never contradictory ones.
    if previous.dwelling is not None and previous.dwelling == current.dwelling:
        return ('same_house',)
    different_dwelling = (previous.dwelling is not None and current.dwelling is not None)
    known_states = previous.state is not None and current.state is not None
    same_state = known_states and previous.state == current.state
    different_state = known_states and previous.state != current.state
    known_counties = previous.county is not None and current.county is not None
    different_county = same_state and known_counties and previous.county != current.county
    possible = []
    if not different_dwelling and not different_state and not different_county:
        possible.append('same_house')
    if not different_state:
        if not same_state or not known_counties or previous.county == current.county:
            possible.append('within_county')
        if not same_state or not known_counties or previous.county != current.county:
            possible.append('different_county_same_state')
    if not same_state:
        possible.append('different_state')
    return tuple(cat for cat in o.CATS if cat in possible)


def interval(lower, upper, denominator):
    return {'lower_count': lower, 'upper_count': upper,
            'lower_share_exact': str(F(lower,denominator)) if denominator else None,
            'upper_share_exact': str(F(upper,denominator)) if denominator else None}


def bounds(previous, current):
    """Bounds conditional on current known-domestic residents of known age 1+.

    Every eligible resident enters the denominator even if their prior endpoint
    is missing. Existing observation/export behavior is untouched.
    """
    observed = o.observe_year_apart(previous, current)  # All existing history checks.
    prior = {p.person:p for p in previous.residents}
    by_age = {a:[] for a in o.AGES}
    for p in current.residents:
        if not p.alive or p.residence.region != o.DOMESTIC or p.birth_date is None:
            continue
        age = o.age_bin(p.birth_date,current.observed_on)
        if age is None:
            continue
        old = prior.get(p.person)
        possible = feasible_categories(old.residence if old else None,p.residence)
        if not possible:
            raise ArithmeticError('Eligible resident has no possible endpoint category')
        by_age[age].append(possible)
    def summarize(options):
        n = len(options)
        return {'eligible_person_observations': n,
                'category_bounds': {c:interval(sum(x==(c,) for x in options),sum(c in x for x in options),n)
                                    for c in o.CATS},
                'changed_residence_bounds': interval(sum('same_house' not in x for x in options),
                                                    sum(any(c!='same_house' for c in x) for x in options),n),
                'point_identified_person_observations': sum(len(x)==1 for x in options),
                'ambiguous_person_observations': sum(len(x)>1 for x in options)}
    return {'schema':'institutional-lab/modeled-endpoint-bounds/v1',
            'observed_on':observed['observed_on'],'coverage':observed['coverage'],
            'by_age':{a:summarize(v) for a,v in by_age.items()},
            'pooled':summarize([x for v in by_age.values() for x in v]),
            'original_observation':observed,
            'unassigned_potential_cohort_members':{
                k:observed['unresolved'][k] for k in ('unknown_current_region','unknown_age')},
            'scope':'Conservative coordinatewise outer bounds over endpoint completions for '
                    'current living known-domestic residents with known age 1+. Missing prior '
                    'endpoints remain in this conditional denominator. Unknown current region '
                    'or age may hide additional eligible residents and are not covered by these '
                    'shares. Category bounds are not a jointly attainable probability vector; '
                    'shared dwelling/person constraints can prevent independent completions. '
                    'No imputation, sampling confidence interval, ACS comparison, export payload, '
                    'causal evidence or simulator parameter change.'}
