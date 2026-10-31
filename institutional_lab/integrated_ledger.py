"""Exact journal for NEW adapter transactions, not invented legacy receipts.

Inherited mechanisms retain their native event ledgers and conservation checks.
Scope reconciliation covers only adapter-only windows; it never synthesizes a
balancing transfer from before/after measurements.
"""
from collections import defaultdict


class AdapterLedger:
    def __init__(self):
        self.events = []
        self.scopes = []

    def record(self, tick, source, destination, amount, cause, **metadata):
        if type(amount) is not int or amount < 0:
            raise ValueError('journal amount must be nonnegative integer')
        if not isinstance(source, str) or not isinstance(destination, str) or source == destination:
            raise ValueError('distinct named accounts required')
        if not isinstance(cause, str) or not cause:
            raise ValueError('transaction cause required')
        row = dict(id=len(self.events), tick=tick, source=source,
                   destination=destination, amount=amount, cause=cause, **metadata)
        self.events.append(row)
        return row

    def begin(self, accounts):
        return dict(accounts), len(self.events)

    def reconcile(self, token, accounts, *, tick, phase):
        opening, cursor = token
        delta = defaultdict(int)
        for event in self.events[cursor:]:
            delta[event['source']] -= event['amount']
            delta[event['destination']] += event['amount']
        keys = set(opening) | set(accounts) | set(delta)
        for key in keys:
            if opening.get(key, 0) + delta[key] != accounts.get(key, 0):
                raise RuntimeError('unaccounted adapter flow: ' + key)
        self.scopes.append(dict(tick=tick, phase=phase, first_event=cursor,
                                end_event=len(self.events), balance=0))

    def report(self):
        return dict(schema='integrated-adapter-journal/v1',
                    scope='actual adapter transfers only; inherited mechanisms use native ledgers',
                    events=list(self.events), reconciled_scopes=list(self.scopes))
