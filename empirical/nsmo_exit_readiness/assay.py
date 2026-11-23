"""Bound self-reported mobility readiness in an official rounded FHFA table."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).parent
YEARS = tuple(range(2021,2025))
PURPOSES = ('purchase','refinance')
COLUMNS = ('origination_year','purpose','able','blocked','unwilling','unsure')
SOURCE = 'https://www.fhfa.gov/document/d/nsmo/nsmo-appendix-d-v70.pdf'
PDF_SHA = '6697c3405bf277244535f020451fa4fff8097689d66dc042c5c68b0ddb48992c'
UNITS = 200  # Two units per reported percentage point.


def load(raw):
    reader = csv.reader(StringIO(raw.decode()))
    if tuple(next(reader,())) != COLUMNS:
        raise ValueError('Wrong header in Table 48 excerpt')
    result = {}
    for row in reader:
        if len(row)!=6 or any(not (j.isascii() and j.isdigit()) for j in row[:1]+row[2:]):
            raise ValueError('Malformed or withheld table value')
        key = int(row[0]),row[1]
        if key in result or key[0] not in YEARS or key[1] not in PURPOSES:
            raise ValueError('Duplicate or unexpected NSMO stratum')
        result[key] = tuple(map(int,row[2:]))
        vertices(result[key])
    if len(result)!=len(YEARS)*len(PURPOSES):
        raise ValueError('Missing NSMO stratum')
    return result


def vertices(displayed):
    """Vertices of the joint rounding enclosure intersected with the simplex."""
    if len(displayed)!=4 or any(type(x)!=int or not 0<=x<=100 for x in displayed):
        raise ValueError('Invalid whole-percentage display')
    bounds = [(max(0,2*x-1),min(UNITS,2*x+1)) for x in displayed]
    out = set()
    for free in range(len(bounds)):
        fixed = [i for i in range(len(bounds)) if i!=free]
        for vals in product(*(bounds[i] for i in fixed)):
            remain = UNITS-sum(vals)
            if bounds[free][0]<=remain<=bounds[free][1]:
                out.add(vals[:free]+(remain,)+vals[free:])
    if not out:
        raise ValueError('Rounded margins are incompatible with a partition')
    return sorted(out)


def enclosure(rows, func):
    scored = sorted((func(v),v) for v in rows)
    return [{'share':q,'witness_half_pp':v} for q,v in (scored[0],scored[-1])]


def scenarios(displayed):
    rows = vertices(displayed)
    if min(a+b for a,b,_,_ in rows)<=0:
        raise ValueError('Conditional readiness denominator can be zero')
    a,b,_,_ = displayed
    blocked = enclosure(rows,lambda v:F(v[1], UNITS))
    explicit = enclosure(rows,lambda v:F(v[1],v[0]+v[1]))
    lower = enclosure(rows,lambda v:F(v[1],v[0]+v[1]+v[3]))[0]
    upper = enclosure(rows,lambda v:F(v[1]+v[3],v[0]+v[1]+v[3]))[1]
    return dict(displayed_percent=dict(zip(COLUMNS[2:],displayed,strict=True)),
                blocked_among_explicit_willing_from_display=F(b,a+b),
                blocked_among_all_answers_rounding=blocked,
                blocked_among_explicit_willing_rounding=explicit,
                blocked_if_unsure_may_be_reclassified=[lower,upper])


def report():
    raw = (HERE/'appendix_d_table48.csv').read_bytes()
    t = load(raw)
    comparisons = []
    for y in YEARS:
        p,r = (scenarios(t[y,k]) for k in PURPOSES)
        gaps = {}
        for k in ('blocked_among_all_answers_rounding',
                  'blocked_among_explicit_willing_rounding','blocked_if_unsure_may_be_reclassified'):
            a,b = p[k],r[k]
            gaps[k] = [b[0]['share']-a[1]['share'], b[1]['share']-a[0]['share']]
        comparisons.append(dict(origination_year=y,purchase=p,refinance=r,
                                refinance_minus_purchase_bounds=gaps))
    return dict(schema='institutional-lab/nsmo-exit-readiness/v1',
                source=dict(table=48,pdf_page=51,printed_page='D-49',release='2026-05-27',
                            pdf=SOURCE,pdf_sha256=PDF_SHA,
                            transcription_sha256=sha256(raw).hexdigest()),
                interval_order=['lower','upper'],
                caveat='fixed rounded composition and stated unsure scenarios only; not a confidence or causal interval',
                comparisons=comparisons)


def render():
    return json.dumps(report(),sort_keys=True,indent=2,default=str)+'\n'


if __name__=='__main__':
    print(render(),end='')
