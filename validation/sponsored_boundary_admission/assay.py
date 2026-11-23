"""Counterfactual budgets and payer assignment for the same funded household."""
from itertools import product
import json

from institutional_lab import household_boundary_ledger as b
from institutional_lab import sponsored_boundary_admission as s


def fixture(origin_headroom, host_headroom):
    state = b.Ledger((b.Member(0,0,4,True,5),b.Member(1,0,1,True,2,(0,)),
                      b.Member(2,1,4,True,2)), (0,None,None), (),
                     (), (('bank:0',5+origin_headroom),('bank:1',5+host_headroom),('bank:2',5)),
                     3,1)
    route = b.quote(state,event='exit',members=(0,1),origin=0,destination=None)
    return b.commit(state,state,route,route_authorized=True)


def scenario(o,h,mode,room,confirmation):
    state = fixture(o,h)
    terms = s.Terms(0,mode,3,1,(5,5,5),3 if room else 2)
    status = 'committed'
    try:
        q = s.quote(state,event='admit',members=(0,1),destination=1,terms=terms)
        result = s.commit(state,state,q,route_authorized=True,sponsor_confirmed=confirmation)
    except ValueError as e:
        status = str(e)
        result = state
    accounts = dict(result.localized_accounts)
    return dict(origin_headroom=o,host_headroom=h,mode=mode,capacity=room,
                sponsor_confirmed=confirmation,outcome=status,
                member_sites=[p.site for p in result.members[:2]],
                household_food=sum(p.food for p in result.members[:2]),movement_sink=result.sink,
                bank_origin=accounts['bank:0'],bank_host=accounts['bank:1'],
                service_sink=accounts.get(s.SERVICE_SINK,0))


def evaluate():
    cells = [scenario(o,h,m,room,yes) for o,h,m,room,yes in
             product((2,3),(0,1,3,4),s.MODES,(False,True),(False,True))]
    return dict(schema='institutional-lab/sponsored-boundary-admission/v1',cells=cells)


def render(data):
    rows = ',\n'.join('  '+json.dumps(x,sort_keys=True,separators=(',',':')) for x in data['cells'])
    return '{"schema":'+json.dumps(data['schema'])+',"cells":[\n'+rows+'\n]}'


if __name__=='__main__':
    print(render(evaluate()))
