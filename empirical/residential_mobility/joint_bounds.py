"""Joint count feasibility for the independent endpoint-candidate relaxation."""
from itertools import combinations
from . import observe as o, endpoint_bounds as e


def constraints(candidate_sets):
    """Aggregate all nonempty category-subset constraints; retain no identities."""
    options = []
    for candidate in candidate_sets:
        values = tuple(candidate)
        if not values or len(set(values)) != len(values) or any(c not in o.CATS for c in values):
            raise ValueError('Require nonempty distinct known categories for each observation')
        options.append(frozenset(values))
    rows = []
    for size in range(1,len(o.CATS)+1):
        for cats in combinations(o.CATS,size):
            subset = frozenset(cats)
            rows.append({'categories':list(cats),
                         'lower_count':sum(x <= subset for x in options),
                         'upper_count':sum(bool(x & subset) for x in options)})
    return {'eligible_person_observations':len(options),'subset_count_bounds':rows}


def assess(candidate_sets, proposed_counts):
    """Decide a complete integer histogram in the independent-assignment model.

    All subset capacity inequalities are the capacitated Hall matching criterion.
    Feasibility here does not establish a globally consistent residence history.
    """
    if not isinstance(proposed_counts,dict) or set(proposed_counts) != set(o.CATS):
        raise ValueError('Require exactly all five category counts')
    if any(type(v) is not int or v < 0 for v in proposed_counts.values()):
        raise ValueError('Require nonnegative integer counts')
    report = constraints(candidate_sets)
    if sum(proposed_counts.values()) != report['eligible_person_observations']:
        raise ValueError('Proposed counts must sum to the conditional cohort size')
    violations = []
    for row in report['subset_count_bounds']:
        count = sum(proposed_counts[c] for c in row['categories'])
        if not row['lower_count'] <= count <= row['upper_count']:
            violations.append({**row,'proposed_count':count})
    return {**report,'proposed_counts':dict(proposed_counts),
            'feasible_in_independent_candidate_relaxation':not violations,
            'violated_subset_constraints':violations}


def evaluate(previous,current,proposed_counts):
    """Assess pooled counts for living, known-domestic residents of known age 1+."""
    observed = o.observe_year_apart(previous,current)
    prior = {p.person:p for p in previous.residents}
    options = []
    for person in current.residents:
        if (not person.alive or person.residence.region != o.DOMESTIC or
            person.birth_date is None or o.age_bin(person.birth_date,current.observed_on) is None):
            continue
        old = prior.get(person.person)
        options.append(e.feasible_categories(old.residence if old else None,person.residence))
    return {'schema':'institutional-lab/modeled-joint-endpoint-bounds/v1',
            'observed_on':observed['observed_on'],'coverage':observed['coverage'],
            'assessment':assess(options,proposed_counts),
            'unassigned_potential_cohort_members':{
                k:observed['unresolved'][k] for k in ('unknown_current_region','unknown_age')},
            'scientific_validity_established':False,
            'scope':'Exact joint integer-histogram feasibility only for independently assigned '
                    'endpoint candidate sets in the known-domestic, known-age 1+ living cohort. '
                    'Shared dwelling/history constraints remain relaxed. Rejection rules out '
                    'that histogram in the conditional cohort; acceptance does not establish '
                    'a realizable full history. Unknown cohort membership is excluded. '
                    'No imputation, assignment witness, benchmark payload, sampling inference, '
                    'ACS fit test or causal/institutional conclusion.'}
