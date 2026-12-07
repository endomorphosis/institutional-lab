"""Isolated exact appeal-delivery clock assay, not an engine default."""
from fractions import Fraction as F
from itertools import product
import argparse
import json
from pathlib import Path


def simulate(p, loss, repair, gain, tie, early):
    """Return conditional-on-extraction branches and the owner's comparison."""
    if not 0 <= p <= 1 or repair < 0 or tie not in ('exit','await'):
        raise ValueError('invalid delivery probability, remedy cost, or tie convention')
    branches = []
    late_wait = 10*p > 4 or (10*p == 4 and tie == 'await')
    for latent_success, weight in ((False,1-p),(True,p)):
        if early:
            action = 'stay_after_delivery' if latent_success else 'exit'
        else:
            action = 'await' if late_wait else 'exit'
        left = action == 'exit'
        delivered = latent_success and not left
        branches.append(dict(latent_success=latent_success, weight=weight, decision=action,
            exit=int(left), implemented=int(delivered), no_service_or_exit=int(not left and not delivered),
            delivered_tick=(1 if early else 2) if delivered else None,
            resident_value=4 if left else 10 if delivered else 0,
            owner_consequence=loss if left else repair if delivered else 0))
    def expected(k):
        return sum((b['weight']*b[k] for b in branches), F(0))
    margin = gain - expected('owner_consequence')
    return dict(order_tick=0, delivery_draw_tick=1 if early else 2, outside_deadline=1,
        branches=branches, exit=expected('exit'), implemented=expected('implemented'),
        no_service_or_exit=expected('no_service_or_exit'), resident_value=expected('resident_value'),
        owner_consequence=expected('owner_consequence'), owner_margin=margin,
        owner_choice='extract' if margin > 0 else 'restrain' if margin < 0 else 'tie')


def compare(p, loss, repair, gain, tie):
    early=simulate(p,loss,repair,gain,tie,True)
    late=simulate(p,loss,repair,gain,tie,False)
    return dict(p=p, loss=loss, repair=repair, gain=gain, resident_tie=tie,
        early=early, late=late,
        effect={k:early[k]-late[k] for k in
            ('exit','implemented','resident_value','owner_consequence','owner_margin')})


def report():
    grid = product(map(F, ('0','1/4','1/3','2/5','1/2','1')),
                   (-2,0,6),(0,2,6,10),(0,5,6,7,9),('exit','await'))
    return dict(schema='institutional-lab/appeal-delivery-clock/v1',
        restraint=dict(extraction=False, order=False, exit=0, implemented=0,
                       incremental_resident_value=0, incremental_owner_payoff=0),
        rows=[compare(*cell) for cell in grid])


def render(result):
    def js(x):
        return json.dumps(x,sort_keys=True,separators=(',',':'),default=str)
    prefix = {k:v for k,v in result.items() if k != 'rows'}
    return js(prefix)[:-1]+',\n"rows":[\n'+',\n'.join('  '+js(r) for r in result['rows'])+'\n]}\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args=parser.parse_args()
    rendered=render(report())
    if args.output is None:
        print(rendered,end='')
    else:
        args.output.write_text(rendered,encoding='utf-8')


if __name__ == '__main__':
    main()
