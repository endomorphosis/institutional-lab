"""Cash-limited post-mobility levies kept separate from movement funds."""
from fractions import Fraction

from .open_endpoint_observer import OUTSIDE


def exact_nonnegative(n):
    return type(n) in (int, Fraction) and n >= 0


def settle(locations, bases, payer_cash, site_cash, rates):
    """Return new payer and recipient accounts plus an identity-level receipt ledger.

    Bases determine liabilities; they are not money created by settlement.
    Outside persons are not billed. No arrears carry forward.
    """
    ids = set(locations)
    sites = set(rates)
    if (ids != set(payer_cash) or ids != set(bases) or sites != set(site_cash)
            or not sites or OUTSIDE in sites
            or any(type(i) is not str or not i for i in (*ids, *sites))
            or any(type(s) is not str or s not in sites | {OUTSIDE} for s in locations.values())
            or not all(exact_nonnegative(x) for x in (*bases.values(), *payer_cash.values(),
                                                       *site_cash.values(), *rates.values()))
            or any(r > 1 for r in rates.values())):
        raise ValueError("Invalid exact assessment or fiscal accounts")
    next_payers, next_sites = dict(payer_cash), dict(site_cash)
    journal = []
    for i in sorted(ids):
        s = locations[i]
        if s == OUTSIDE:
            continue
        due = Fraction(bases[i])*rates[s]
        paid = min(due,payer_cash[i])
        next_payers[i] -= paid
        next_sites[s] += paid
        journal.append(dict(person=i, recipient=s, due=due, paid=paid, unpaid=due-paid))
    if sum(next_payers.values())+sum(next_sites.values()) != sum(payer_cash.values())+sum(site_cash.values()):
        raise ArithmeticError("Levy ledger lost or created cash")
    return next_payers,next_sites,journal
