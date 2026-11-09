"""Stock-share-derived labor rates, with explicit undefined unemployment rate."""
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def labor_rates(shares):
    if type(shares) not in (list,tuple) or len(shares)!=3:raise ValueError('three exact shares required')
    values=tuple(_exact(v,'derived share',12000) for v in shares)
    if min(values)<0 or sum(values)!=1:raise ValueError('nonnegative normalized shares required')
    employed,unemployed,outside=values
    participation=_exact(employed+unemployed,'derived participation',12000)
    return _jsonable(dict(unemployment_rate=_exact(unemployed/participation,'derived unemployment rate',12000) if participation else None,
        labor_force_participation=participation,employment_population_ratio=employed))
