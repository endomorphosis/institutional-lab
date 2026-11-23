"""One opt-in funded claim batch across a literal outside boundary."""
from dataclasses import dataclass, replace
from fractions import Fraction

from .claims_finance import ClaimBook, ClaimSlot
from .household_boundary_ledger import Ledger, _nat, _registry, _site, commit


@dataclass(frozen=True)
class Award:
    slot: int
    pid: int
    amount: int
    status: str = 'reserved'


@dataclass(frozen=True)
class Batch:
    ledger: Ledger
    issuer: int
    batch_id: str
    require_issuer_residence: bool
    awards: tuple[Award, ...]
    block: int
    priority_paid: int
    funded: bool


def _reserve(issuer, batch_id, slot):
    return f'claim-reserve:{issuer}:{batch_id}:{slot}'


def _total(ledger):
    return (sum(p.food for p in ledger.members) + ledger.sink
            + sum(n for _, n in ledger.localized_accounts))


def _reconcile(opening, closing):
    _registry(closing)
    if _total(opening) != _total(closing):
        raise ArithmeticError('unbalanced cash, household stock and movement sink')


def record(ledger, *, issuer, batch_id, priority, reserve_first, require_issuer_residence):
    """Freeze record-date payees and offer one complete denominator block.

    A competing debit goes to a distinct spending account only if the
    whole request fits in unreserved issuer cash. Under reserve-first,
    the claim block has first use of that same budget.
    """
    people = _registry(ledger)
    if (not _site(issuer) or not isinstance(batch_id, str) or not batch_id.isidentifier()
            or not _nat(priority) or type(reserve_first) is not bool
            or type(require_issuer_residence) is not bool):
        raise ValueError('invalid claim-batch policy')
    marker = f'claim-batch:{issuer}:{batch_id}'
    if marker in ledger.committed:
        raise ValueError('batch already recorded')
    titles = [s for s in ledger.titles if s.issuer == issuer]
    if any(s.beneficiary is None or not people[s.beneficiary].alive for s in titles):
        raise ValueError('fixture requires all issuer slots to name living payees')
    book = ClaimBook(issuer, tuple(ClaimSlot(t.slot, Fraction(t.fraction), t.founder,
                                            t.beneficiary, t.anchor) for t in titles))
    block = book.denominator_block
    reserved, paid, awards = False, 0, ()
    bank = f'bank:{issuer}'
    spending = f'claim-competing-spending:{issuer}'
    accounts = dict(ledger.localized_accounts)
    if bank not in accounts:
        raise ValueError('missing issuer cash account')
    for stage in (('reserve', 'debit') if reserve_first else ('debit', 'reserve')):
        if stage == 'debit' and priority and accounts[bank] >= priority:
            accounts[bank] -= priority
            accounts[spending] = accounts.get(spending, 0) + priority
            paid = priority
        if stage == 'reserve' and accounts[bank] >= block:
            accounts[bank] -= block
            reserved = True
            awards = tuple(Award(s.slot_id, s.beneficiary, int(s.fraction * block))
                           for s in book.slots)
            for a in awards:
                key = _reserve(issuer, batch_id, a.slot)
                if key in accounts:
                    raise ValueError('reserve account already exists')
                accounts[key] = a.amount
    closing = replace(ledger, localized_accounts=tuple(sorted(accounts.items())),
                      committed=(*ledger.committed, marker))
    _reconcile(ledger, closing)
    return Batch(closing, issuer, batch_id, require_issuer_residence, awards, block,
                 paid, reserved)


def cross(batch, opening, crossing, *, route_authorized):
    """Apply the household ledger's independently authorized crossing."""
    return replace(batch, ledger=commit(batch.ledger, opening, crossing,
                                        route_authorized=route_authorized))


def disburse(batch, *, reachable):
    """Credit only the frozen payee; failed delivery leaves funded reserve.

    This bounded policy rechecks residence at each pending delivery
    attempt. Residence rejection returns the slot amount to its issuing
    bank and closes the award. Successful credits cannot be replayed
    on the advanced batch. No new funds are added to unfunded batches.
    """
    ledger = batch.ledger
    people = _registry(ledger)
    if (not isinstance(reachable, frozenset)
            or any(not _nat(p) or p not in people for p in reachable)):
        raise ValueError('reachability must identify registered payees')
    accounts = dict(ledger.localized_accounts)
    credits, awards = {}, []
    for a in batch.awards:
        key = _reserve(batch.issuer, batch.batch_id, a.slot)
        if accounts.get(key) != (a.amount if a.status == 'reserved' else 0):
            raise ValueError('reserve does not match award state')
        if a.status != 'reserved':
            awards.append(a)
            continue
        p = people[a.pid]
        if not p.alive:
            raise ValueError('fixture does not model death between payment attempts')
        if batch.require_issuer_residence and p.site != batch.issuer:
            accounts[key] = 0
            accounts[f'bank:{batch.issuer}'] += a.amount
            awards.append(replace(a, status='residence_rejected'))
        elif p.pid in reachable:
            accounts[key] = 0
            credits[p.pid] = credits.get(p.pid, 0) + a.amount
            awards.append(replace(a, status='paid'))
        else:
            awards.append(a)
    closing = replace(ledger,
                      members=tuple(replace(p, food=p.food + credits[p.pid]) if p.pid in credits
                                    else p for p in ledger.members),
                      localized_accounts=tuple(sorted(accounts.items())))
    _reconcile(ledger, closing)
    return replace(batch, ledger=closing, awards=tuple(awards))
