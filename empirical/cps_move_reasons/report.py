"""Bound the composition error from pooling local and boundary-moving people."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

HERE = Path(__file__).parent
SCOPES = ('intracounty', 'domestic_intercounty')
COLLAPSED = ('family', 'employment', 'housing', 'other')
REASONS = COLLAPSED + ('new_job_or_transfer', 'cheaper_housing', 'foreclosure_or_eviction')
HEADER = ('year', 'scope', 'worksheet_row', 'total') + REASONS
PARENTS = {'new_job_or_transfer':'employment', 'cheaper_housing':'housing',
           'foreclosure_or_eviction':'housing'}


def load(raw):
    reader = csv.DictReader(StringIO(raw.decode('utf-8')))
    if tuple(reader.fieldnames or ()) != HEADER:
        raise ValueError('Unexpected Table 13 columns')
    out = {}
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError('Malformed Table 13 row')
        year, scope = row['year'], row['scope']
        key = (year,scope)
        if (year not in ('2022','2023') or scope not in SCOPES or key in out
                or row['worksheet_row'] != {'intracounty':'77','domestic_intercounty':'79'}[scope]):
            raise ValueError('Unexpected or duplicate selection')
        cols = {k:row[k] for k in ('total',)+REASONS}
        if any(not (v.isascii() and v.isdigit()) for v in cols.values()):
            raise ValueError('A withheld or noninteger estimate cannot be used')
        x = {k:int(v) for k,v in cols.items()}
        if x['total']<=0 or any(v>x['total'] for v in x.values()):
            raise ValueError('Counts outside the published total')
        if abs(sum(x[k] for k in COLLAPSED)-x['total'])>2:
            raise ValueError('Collapsed counts cannot reconcile within rounding')
        if any(x[k]>x[p] for k,p in PARENTS.items()):
            raise ValueError('Detailed reason is not a subset of its parent')
        out[key] = x
    if len(out)!=4:
        raise ValueError('Missing year or scope')
    return out


def share(n,d,rows=1):
    """Point and conservative enclosing intervals, using half a thousand per input row."""
    return (F(n,d), max(F(0),F(2*n-rows,2*d+rows)),
            min(F(1),F(2*n+rows,2*d-rows)))


def intercounty_fraction(local, cross):
    total = local + cross
    return F(cross,total), F(2*cross-1,2*total), F(2*cross+1,2*total)


def difference(a,b):
    return a[0]-b[0], a[1]-b[2], a[2]-b[1]


def report():
    raw = (HERE/'table13.csv').read_bytes()
    sources = (HERE/'sources.json').read_bytes()
    table = load(raw)
    panel = []
    for year in ('2022','2023'):
        x,y = [table[year,g] for g in SCOPES]
        total = x['total'] + y['total']
        rows = {}
        for k in REASONS:
            a,b,pool = (share(x[k],x['total']), share(y[k],y['total']),
                        share(x[k]+y[k],total,2))
            gap = difference(b,a)
            # Triangle inequality: a common target must miss >= half the gap.
            # Use the minimum possible absolute gap over the rounding enclosure.
            lower = max(F(0),gap[1],-gap[2])/2
            rows[k] = dict(intracounty=a, domestic_intercounty=b, pooled_domestic=pool,
                           intercounty_minus_intracounty=gap,
                           pooled_minus_intercounty=difference(pool,b),
                           shared_target_error_floor=(abs(gap[0])/2,lower))
        panel.append(dict(year=year, domestic_mover_thousands=total,
                          intercounty_share=intercounty_fraction(x['total'],y['total']),
                          scope_thousands=dict(zip(SCOPES,(x['total'],y['total']))),
                          reasons=rows))
    return dict(schema='institutional-lab/cps-move-reasons/v1',
                input_sha256=sha256(raw).hexdigest(), sources_sha256=sha256(sources).hexdigest(),
                units='weighted person estimates in thousands; outputs are fractions, not percentages',
                interval_order=['point','rounding_lower','rounding_upper'],
                error_floor_order=['point_count_floor','rounding_robust_floor'],
                uncertainty='rounding only; excludes survey, reporting, allocation and measurement uncertainty',
                panel=panel)


def render():
    return json.dumps(report(), sort_keys=True, indent=2, default=str)+'\n'


if __name__ == '__main__':
    print(render(),end='')
