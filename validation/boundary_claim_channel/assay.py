"""Finite factorial: title eligibility × cash priority × delivery × movement."""
from itertools import product
import json

from institutional_lab.boundary_claim_channel import cross, disburse, record
from institutional_lab.household_boundary_ledger import Ledger, Member, Title, quote


def fixture():
    people = (Member(0, 0, 4, True, 3), Member(1, 0, 1, True, 2, (0, 2)),
              *(Member(i, 0, 4, True, 2) for i in (2, 3, 4)))
    titles = tuple(Title(0, i, '1/4', p, p, p) for i, p in enumerate((0, 2, 3, 4)))
    return Ledger(people, (0, None, None), titles, ((0, 2),), (('bank:0', 4),), 3, 1)


def scenario(moves, resident_required, reserve_first, reachable):
    start = fixture()
    batch = record(start, issuer=0, batch_id='w1', priority=1, reserve_first=reserve_first,
                   require_issuer_residence=resident_required)
    if moves:
        opening = batch.ledger
        route = quote(opening, event='out', members=(0, 1), origin=0, destination=None)
        batch = cross(batch, opening, route, route_authorized=True)
    before_payment = batch.ledger
    batch = disburse(batch, reachable=frozenset((0, 2, 3, 4) if reachable else (2, 3, 4)))
    after_payment = batch.ledger
    receipt = after_payment.members[0].food - before_payment.members[0].food
    returning = None
    if moves:
        try:
            returning = quote(after_payment, event='back', members=(0, 1), origin=None, destination=0)
        except ValueError as e:
            if 'cannot fund' not in str(e):
                raise
    return dict(moves=moves, resident_required=resident_required, reserve_first=reserve_first,
                channel_open=reachable, priority_paid=batch.priority_paid, funded=batch.funded,
                holder_status=next((a.status for a in batch.awards if a.pid==0), 'unfunded'),
                holder_receipt=receipt, local_receipts=sum(a.amount for a in batch.awards
                                                           if a.pid!=0 and a.status=='paid'),
                reserve_remaining=sum(a.amount for a in batch.awards if a.status=='reserved'),
                issuer_cash=dict(after_payment.localized_accounts)['bank:0'],
                movement_sink=after_payment.sink, return_quote_fundable=(returning is not None if moves else None))


def evaluate():
    return dict(schema='institutional-lab/boundary-claim-channel/v1',
                cases=[scenario(*x) for x in product((False, True), repeat=4)])


def render(data):
    rows = ',\n'.join('  ' + json.dumps(row, sort_keys=True) for row in data['cases'])
    return '{"schema":' + json.dumps(data['schema']) + ',"cases":[\n' + rows + '\n]}'


if __name__ == '__main__':
    print(render(evaluate()))
