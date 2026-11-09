"""Exact per-initial-person scaling of whole-run cohort outcomes."""
from fractions import Fraction as F
from .cohort_ensemble import summarize_vectors,OUTCOMES
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable

RESOLUTIONS=(20,40,100)


def normalize_runs(vectors, *, n):
    if type(n) is not int or n not in RESOLUTIONS:raise ValueError('declared resolution 20, 40 or 100 required')
    # Existing estimator validates dimensions, exact types, replicate count and budgets.
    raw=summarize_vectors(vectors)
    rows=[tuple(_exact(v,'run outcome',12000) for v in row) for row in vectors]
    for row in rows:
        if min(row)<0 or row[5]!=row[0]+row[1] or row[2]!=row[3]+row[4]:raise ValueError('nonnegative run accounting identities required')
        if any(row[i].denominator!=1 for i in (2,3,4)) or row[2]>n or max(row[3:5])>n//2:raise ValueError('bounded integer population outcomes required')
    scale=(F(2,n),F(2,n),F(1,n),F(2,n),F(2,n),F(1,n))
    normalized=[tuple(row[i]*scale[i] for i in range(6)) for row in rows]
    summary=summarize_vectors(normalized)
    if any(summary['mean'][i]!=raw['mean'][i]*scale[i] for i in range(6)) or any(summary['unbiased_sample_covariance'][i][j]!=raw['unbiased_sample_covariance'][i][j]*scale[i]*scale[j] for i in range(6) for j in range(6)):raise ValueError('diagonal scaling identity failed')
    return _jsonable(dict(n=n,initial_owner_size=n//2,outcome_order=OUTCOMES,scale_factors=scale,runs=normalized,summary=summary,
        outcome_units=['discounted stipulated currency per initial owner 0 resident','discounted stipulated currency per initial owner 1 resident',
            'destination occupants per initial total resident','departures per initial owner 0 resident','departures per initial owner 1 resident','discounted stipulated currency per initial total resident'],
        covariance_units='Entry ij has the product of outcome units i and j; exact covariance is D times raw sample covariance times D.',
        normalization='Initial denominators stay fixed after exits. Aggregate per-person fiscal mean equals half the sum of owner per-person fiscal means.'))
