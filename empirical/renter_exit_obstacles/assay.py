"""Sharp overlap bounds for separate multi-answer survey margins."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).parent
SCALE = 2000  # Half of the published tenth of a percentage point.
FIELDS = ('affordable_rent_search','upfront_move_cost')


def rounded(n):
    if type(n)!=int or not 0<=n<=1000:
        raise ValueError('Expected a published percentage in tenths')
    return max(0,2*n-1), min(SCALE,2*n+1)


def table(a,b,x,total=SCALE):
    cells = (x,a-x,b-x,total-a-b+x)
    if min(cells)<0:
        raise ValueError('Infeasible joint table')
    return cells


def overlap_witnesses(a_bound,b_bound):
    """For both margins vary rounded inputs independently within each cohort."""
    if any(not 0<=lo<=hi<=SCALE for lo,hi in (a_bound,b_bound)):
        raise ValueError('Margins outside population')
    records = []
    for a,b in product(a_bound,b_bound):
        for x in (max(0,a+b-SCALE),min(a,b)):
            records.append(table(a,b,x))
    return records


def bounds_witnesses(rows, statistic):
    ends = sorted((statistic(v),v) for v in rows)
    return [dict(share=F(q,SCALE), cell_units=v) for q,v in (ends[0],ends[-1])]


def status_projection(s):
    keys = ('moved','almost','other')
    if set(s)!=set(keys):
        raise ValueError('Wrong movement status partition')
    cs = [rounded(s[k]) for k in keys]
    # Enumerating the integer half-unit grid includes all box-simplex vertices.
    valid = [v for v in product(*(range(lo,hi+1) for lo,hi in cs)) if sum(v)==SCALE]
    if not valid or min(v[0]+v[1] for v in valid)<=0:
        raise ValueError('Invalid status denominator or partition')
    ratios = [F(a,m+a) for m,a,_ in valid]
    return [min(ratios),max(ratios)]


def report():
    data = (HERE/'source.json').read_bytes()
    src = json.loads(data)
    groups = {}
    for k in ('moved','almost'):
        d = src['obstacles_percent_tenths'][k]
        bounds = [rounded(d[n]) for n in FIELDS]
        rows = overlap_witnesses(*bounds)
        groups[k] = dict(both=bounds_witnesses(rows,lambda v:v[0]),
                         either=bounds_witnesses(rows,lambda v:SCALE-v[3]))
    diffs = {k: [groups['almost'][k][0]['share']-groups['moved'][k][1]['share'],
                 groups['almost'][k][1]['share']-groups['moved'][k][0]['share']]
             for k in ('both','either')}
    return dict(schema='institutional-lab/renter-exit-obstacles/v1',
                input_sha256=sha256(data).hexdigest(),
                rounding_units_per_cohort=SCALE,
                witness_cell_order=['both','rent_only','upfront_only','neither'],
                interval_order=['lower','upper'], cohorts=groups,
                almost_minus_moved=diffs,
                almost_share_within_moved_or_almost=status_projection(src['status_percent_tenths']),
                caveat='published-estimate rounding plus unknown overlap only; not inference or intervention effects')


def render():
    return json.dumps(report(),sort_keys=True,indent=2,default=str)+'\n'


if __name__=='__main__':
    print(render(),end='')
