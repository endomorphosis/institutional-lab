"""Optional boundary admission with one confirmed sponsor; no native engine change."""
from dataclasses import dataclass, replace

from . import household_boundary_ledger as boundary

SERVICE_SINK = 'sink:admission_service'
MODES = ('origin_billed', 'destination_absorbs')


@dataclass(frozen=True)
class Terms:
    prior_sponsor: int
    mode: str
    service_cost: int
    intake_cost: int
    minimum_cash: tuple[int, int, int]
    capacity: int


@dataclass(frozen=True)
class Admission:
    route: boundary.Crossing
    terms: Terms
    issuer_debits: tuple[tuple[int, int], ...]


def quote(state, *, event, members, destination, terms):
    """Return backed debits for an outside-to-panel crossing, not permission.

    Prior sponsor is a named counterparty supplied by the caller; this helper
    does not adjudicate the household's legal or historical sponsorship.
    """
    if (type(terms) is not Terms or not boundary._site(terms.prior_sponsor)
            or not boundary._site(destination) or terms.prior_sponsor == destination
            or terms.mode not in MODES or type(terms.minimum_cash) is not tuple
            or len(terms.minimum_cash) != 3
            or not all(boundary._nat(x) for x in (*terms.minimum_cash, terms.capacity,
                                                  terms.intake_cost, terms.service_cost))
            or not terms.service_cost):
        raise ValueError('invalid admission terms')
    route = boundary.quote(state, event=event, members=members, origin=None,
                           destination=destination)
    residents = sum(p.alive and p.site == destination for p in state.members)
    if residents + len(route.members) > terms.capacity:
        raise ValueError('receiving site has no capacity')
    accounts = dict(state.localized_accounts)
    payer = terms.prior_sponsor if terms.mode == 'origin_billed' else destination
    charges = {destination:terms.intake_cost}
    charges[payer] = charges.get(payer, 0) + terms.service_cost
    # If the receiving site is both payer and processor, test their sum
    # against its one bank once rather than testing each debit separately.
    debits = tuple(sorted((site,amount) for site,amount in charges.items() if amount))
    if any(f'bank:{site}' not in accounts or
           accounts[f'bank:{site}'] - amount < terms.minimum_cash[site]
           for site,amount in debits):
        raise ValueError('required treasury is underfunded above its reserve')
    return Admission(route, terms, debits)


def commit(state, opening, admission, *, route_authorized, sponsor_confirmed):
    """Commit only if both decisions and the complete backing still hold."""
    if route_authorized is not True or sponsor_confirmed is not True:
        raise ValueError('route and selected sponsor require separate confirmation')
    if state != opening:
        raise ValueError('stale opening ledger')
    if type(admission) is not Admission or type(admission.route) is not boundary.Crossing:
        raise ValueError('expected a quoted admission')
    route, terms = admission.route, admission.terms
    backed = quote(state, event=route.event, members=route.members,
                   destination=route.destination, terms=terms)
    accounts = dict(state.localized_accounts)
    crossed = boundary.commit(state, opening, route, route_authorized=route_authorized)
    if (type(admission.issuer_debits) is not tuple
            or any(type(row) is not tuple or len(row) != 2 or not all(boundary._nat(x) for x in row)
                   for row in admission.issuer_debits)
            or admission.issuer_debits != backed.issuer_debits):
        raise ValueError('treasury debits do not match the quote')
    debit_total = sum(amount for _,amount in backed.issuer_debits)
    for site,amount in backed.issuer_debits:
        accounts[f'bank:{site}'] -= amount
    accounts[SERVICE_SINK] = accounts.get(SERVICE_SINK, 0) + debit_total
    if sum(accounts.values()) != sum(dict(state.localized_accounts).values()):
        raise ArithmeticError('admission cost not conserved')
    result = replace(crossed, localized_accounts=tuple(sorted(accounts.items())))
    boundary._registry(result)
    return result
