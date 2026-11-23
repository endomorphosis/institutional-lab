"""Single funded admission hold with exact refund, consumption and clock rules."""
from dataclasses import dataclass, replace

from . import household_boundary_ledger as boundary
from . import sponsored_boundary_admission as sponsor

ESCROW_PREFIX = 'escrow:sponsored_admission:'
COMPETING_SINK = 'sink:competing_public_service'


@dataclass(frozen=True)
class Hold:
    ledger: boundary.Ledger
    admission: sponsor.Admission
    now: int
    expires: int
    status: str = 'held'


def _key(event, site):
    return f'{ESCROW_PREFIX}{site}:{event}'


def _replace_accounts(ledger, accounts):
    if sum(dict(ledger.localized_accounts).values()) != sum(accounts.values()):
        raise ArithmeticError('admission commitment changed total public food')
    result = replace(ledger, localized_accounts=tuple(sorted(accounts.items())))
    boundary._registry(result)
    return result


def _active(state, opening):
    if type(state) is not Hold or state != opening:
        raise ValueError('stale opening hold')
    if (state.status != 'held' or not boundary._nat(state.now) or not boundary._nat(state.expires)
            or state.now >= state.expires):
        raise ValueError('no active hold')
    boundary._registry(state.ledger)
    if state.admission.route.event in state.ledger.committed:
        raise ValueError('admission event already executed')


def reserve(ledger, admission, *, now, expires, sponsor_confirmed):
    """Earmark the payer debits without moving people or reserving a host seat."""
    if (sponsor_confirmed is not True or type(admission) is not sponsor.Admission
            or type(admission.route) is not boundary.Crossing
            or not boundary._nat(now) or not boundary._nat(expires) or now >= expires):
        raise ValueError('reservation needs confirmation and a future expiration')
    route = admission.route
    checked = sponsor.quote(ledger,event=route.event,members=route.members,
                            destination=route.destination,terms=admission.terms)
    if admission != checked:
        raise ValueError('reservation does not match the funded quote')
    accounts = dict(ledger.localized_accounts)
    if any(k.startswith(ESCROW_PREFIX) for k in accounts):
        raise ValueError('this fixture supports only one active hold')
    for site,amount in checked.issuer_debits:
        accounts[f'bank:{site}'] -= amount
        accounts[_key(route.event,site)] = amount
    return Hold(_replace_accounts(ledger,accounts),checked,now,expires)


def _restore(hold):
    accounts = dict(hold.ledger.localized_accounts)
    event = hold.admission.route.event
    expected = {_key(event,site):amount for site,amount in hold.admission.issuer_debits}
    observed = {k:v for k,v in accounts.items() if k.startswith(ESCROW_PREFIX)}
    if observed != expected or any(f'bank:{site}' not in accounts
                                   for site,_ in hold.admission.issuer_debits):
        raise ValueError('reserved balances no longer match the hold')
    for site,amount in hold.admission.issuer_debits:
        accounts[f'bank:{site}'] += accounts.pop(_key(event,site))
    return _replace_accounts(hold.ledger,accounts)


def compete(state, opening, *, site, amount, authorized):
    """A separately authorized competing draw can only use unreserved cash."""
    _active(state,opening)
    if authorized is not True or not boundary._site(site) or not boundary._nat(amount) or not amount:
        raise ValueError('invalid competing draw')
    _restore(state)  # Verify the hold; do not use restored balances to fund this draw.
    a = dict(state.ledger.localized_accounts)
    key = f'bank:{site}'
    if key not in a or a[key]-amount < state.admission.terms.minimum_cash[site]:
        raise ValueError('competing draw exceeds unreserved cash above the floor')
    a[key] -= amount
    a[COMPETING_SINK] = a.get(COMPETING_SINK,0)+amount
    return replace(state,ledger=_replace_accounts(state.ledger,a))


def advance(state, opening, *, tick):
    _active(state,opening)
    if not boundary._nat(tick) or tick <= state.now:
        raise ValueError('clock must advance')
    released = _restore(state)
    if tick < state.expires:
        return replace(state,now=tick)
    return replace(state,ledger=released,now=tick,status='expired')


def cancel(state, opening, *, authorized):
    _active(state,opening)
    if authorized is not True:
        raise ValueError('cancellation must be authorized')
    return replace(state,ledger=_restore(state),status='cancelled')


def complete(state, opening, *, route_authorized):
    _active(state,opening)
    # Restoring escrow to the original bank and debiting it are one pure
    # operation; the restored balances never become a caller-visible state.
    base = _restore(state)
    route, terms = state.admission.route, state.admission.terms
    backed = sponsor.quote(base,event=route.event,members=route.members,
                           destination=route.destination,terms=terms)
    if backed.issuer_debits != state.admission.issuer_debits:
        raise ValueError('new terms would change the reserved debit amounts')
    final = sponsor.commit(base,base,backed,route_authorized=route_authorized,
                           sponsor_confirmed=True)
    return replace(state,ledger=final,status='consumed')
