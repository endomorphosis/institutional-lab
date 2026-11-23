"""A backed hold versus a quote, before the same request to spend public cash."""
from dataclasses import replace
from itertools import product
import json

from institutional_lab import sponsored_boundary_admission as sponsor
from institutional_lab import sponsored_admission_hold as hold
from validation.sponsored_boundary_admission.assay import fixture


def run(mode, reserved, action_tick, amount):
    ledger = fixture(4,5)
    terms = sponsor.Terms(0,mode,3,1,(5,5,5),3)
    q = sponsor.quote(ledger,event='admit',members=(0,1),destination=1,terms=terms)
    site = 0 if mode == 'origin_billed' else 1
    paid = False
    if reserved:
        s = hold.reserve(ledger,q,now=0,expires=2,sponsor_confirmed=True)
        if amount:
            try:
                s = hold.compete(s,s,site=site,amount=amount,authorized=True)
                paid = True
            except ValueError as e:
                if 'unreserved' not in str(e):
                    raise
        s = hold.advance(s,s,tick=action_tick)
        if s.status == 'held':
            s = hold.complete(s,s,route_authorized=True)
        status, ledger = s.status, s.ledger
    else:
        key = f'bank:{site}'
        a = dict(ledger.localized_accounts)
        if amount:
            a[key] -= amount
            a[hold.COMPETING_SINK] = amount
            paid = True
        ledger = replace(ledger,localized_accounts=tuple(sorted(a.items())))
        if action_tick >= 2:
            status = 'expired'
        else:
            try:
                ledger = sponsor.commit(ledger,ledger,q,route_authorized=True,sponsor_confirmed=True)
                status = 'consumed'
            except ValueError as e:
                if 'underfunded' not in str(e):
                    raise
                status = 'underfunded'
    a = dict(ledger.localized_accounts)
    return dict(mode=mode,reserved=reserved,action_tick=action_tick,competing_request=amount,
                competing_paid=paid,status=status,sites=[m.site for m in ledger.members[:2]],
                origin_cash=a['bank:0'],host_cash=a['bank:1'],movement_sink=ledger.sink,
                service_sink=a.get(sponsor.SERVICE_SINK,0),
                competing_sink=a.get(hold.COMPETING_SINK,0),
                escrow=sum(v for k,v in a.items() if k.startswith(hold.ESCROW_PREFIX)))


def evaluate():
    return dict(schema='institutional-lab/sponsored-admission-hold/v1',
                cases=[run(*args) for args in product(sponsor.MODES,(False,True),(1,2),(0,1,2))])


def render(data):
    line = lambda v: json.dumps(v,sort_keys=True,separators=(',',':'))
    return '{"schema":'+line(data['schema'])+',"cases":[\n'+',\n'.join('  '+line(v) for v in data['cases'])+'\n]}'


if __name__ == '__main__':
    print(render(evaluate()))
