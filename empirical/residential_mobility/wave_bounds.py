"""Count-pooled outer bounds for repeated modeled residence observations."""
from . import observe as o, roster_bounds as r


def aggregate(snapshot_pairs, *, benchmark_use):
    pairs = list(snapshot_pairs)
    # Includes all cross-pair history checks, duplicate dates and original gates.
    original = o.aggregate_observations(pairs, benchmark_use=benchmark_use)
    coverage = {current.coverage for _, current in pairs}
    if len(coverage) != 1:
        raise ValueError('Require a common coverage population across waves')
    pairs.sort(key=lambda pair: pair[1].observed_on)
    waves = [r.bounds(previous,current) for previous,current in pairs]
    known = sum(w['cohort_size']['minimum'] for w in waves)
    maximum = sum(w['cohort_size']['maximum'] for w in waves)
    optional = maximum-known
    conditional = [w['conditional_endpoint_bounds']['pooled'] for w in waves]
    def pooled_interval(intervals):
        counts = {'lower_count':sum(x['lower_count'] for x in intervals),
                  'upper_count':sum(x['upper_count'] for x in intervals)}
        return {'known_cohort_count_bounds':counts,
                **r.expand_interval(counts,known,optional)}
    return {'schema':'institutional-lab/modeled-wave-bounds/v1',
            'coverage':next(iter(coverage)), 'benchmark_use':benchmark_use,
            'observation_dates':[w['observed_on'] for w in waves],
            'wave_count':len(waves), 'waves':waves,
            'pooled_person_observations':{
                'minimum':known,'maximum':maximum,
                'empty_completion_possible':known==0,
                'nonempty_completion_possible':maximum>0},
            'category_share_bounds':{c:pooled_interval([w['category_bounds'][c] for w in conditional])
                                     for c in o.CATS},
            'changed_residence_share_bounds':pooled_interval([w['changed_residence_bounds'] for w in conditional]),
            'optional_person_observations':{
                key:sum(w['optional_members'][key] for w in waves) for key in waves[0]['optional_members']},
            'definitely_excluded_person_observations':{
                key:sum(w['definitely_excluded'][key] for w in waves) for key in waves[0]['definitely_excluded']},
            'original_export_blockers':original['export_blockers'],
            'original_export_eligible':original['evaluator_payload'] is not None,
            'scientific_validity_established':False,
            'scope':'Conservative count-pooled endpoint-completion envelopes for repeated modeled '
                    'person-observations, not unique people or an equal-wave average. Known count '
                    'bounds and optional-membership counts are summed before division. Repeated '
                    'people and shared unknown facts across waves are not independent; relaxing '
                    'their completion coupling can widen these coordinatewise outer bounds. '
                    'Existing time/coverage/unresolved-data export blockers are retained without '
                    'emitting a benchmark payload. Share bounds are conditional on nonempty '
                    'completed cohorts. No sampling confidence interval, survey design inference, '
                    'calibrated migration hazard or causal/institutional conclusion.'}
