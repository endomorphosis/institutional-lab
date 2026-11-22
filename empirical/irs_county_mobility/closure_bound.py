"""Quantify the minimum endpoint-share discrepancy induced by closing the panel."""
from fractions import Fraction
import json

from empirical.irs_county_mobility.benchmark import DESIGN


def calculate(counties):
    outgoing_inside = sum(sum(n for k,n in c['outgoing'].items()
                              if k not in (site,'outside')) for site,c in counties.items())
    incoming_inside = sum(sum(n for k,n in c['incoming'].items()
                              if k not in (site,'outside')) for site,c in counties.items())
    if outgoing_inside!=incoming_inside:
        raise ValueError('Internal movements do not cancel')
    out = sum(c['outgoing']['outside'] for c in counties.values())
    inc = sum(c['incoming']['outside'] for c in counties.values())
    net = sum(c['domestic_net'] for c in counties.values())
    bounds = {}
    for site,c in counties.items():
        bounds[site] = {}
        for label,total in (('outgoing','origin_total'),('incoming','destination_total')):
            p = c[label]
            d = c[total]
            if (d<=0 or sum(p.values())!=d or min(p.values())<0
                    or p[site]!=c['stay'] or set(p)!=(set(counties)|{'outside'})):
                raise ValueError('Invalid endpoint partition')
            outside = p['outside']
            q = dict(p, outside=0)
            q[site] += outside
            if sum(abs(p[k]-q[k]) for k in p)!=2*outside:
                raise ArithmeticError('Closed row witness failed')
            bounds[site][label] = dict(total=d,outside=outside,minimum_tv=str(Fraction(outside,d)),
                                       sharp_closed_row=q)
    if net != inc-out:
        raise ValueError('Outside and panel nets disagree')
    return dict(outside_in=inc,outside_out=out,net=net,observed_gross=inc+out,
                net_only_minimum_gross=abs(net),inside_movement=outgoing_inside,county_rows=bounds)


def evaluate():
    base = json.loads(DESIGN.with_name('development.json').read_text())
    holdout = json.loads(DESIGN.with_name('holdout.json').read_text())['observed']
    return dict(schema='institutional-lab/irs-closed-endpoint-lower-bound/v1',
                development=calculate(base['counties']), holdout=calculate(holdout['counties']))


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2,sort_keys=True))
