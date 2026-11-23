"""Journal-backed assay of later original-issuer dividends after native moves."""
from collections import Counter
from fractions import Fraction
import json
from math import lcm
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import OnsetWorld, TICKS

SOURCE = Path(__file__).resolve().parents[1] / 'native_diversion_exit/report.json'
CAPS = (SETUP['distribution_cash_limit'], 5, 8)
PRIORITY = {'executive_stipend', 'executive_diversion', 'resident_rebate'}
CLAIM = {'cash_dividend', 'dividend_escrow'}


class Observer(OnsetWorld):
    in_settlement = False

    def _update_claim_succession(self):
        super()._update_claim_succession()
        if self.in_settlement:
            self.books_at_payment = tuple(self.claim_books)

    def _migration_phase(self):
        books = tuple(self.claim_books)
        j0 = len(self.mechanism_events)
        result = super()._migration_phase()
        by_member = {p: (m['origin'], m['destination'])
                     for m in self.mechanism_events[j0:] if m['event'] == 'migration_committed'
                     for p in m['household']}
        for b in books:
            for s in b.slots:
                pid = s.beneficiary
                if pid not in by_member:
                    continue
                a, z = by_member[pid]
                key = (b.group, s.slot_id, pid)
                if a == b.group:
                    self.away_since[key] = self.tick
                if z == b.group:
                    self.away_since.pop(key, None)
        return result

    def _tax_and_settle(self):
        j0, m0 = len(self.adapter_ledger.events), len(self.mechanism_events)
        self.in_settlement = True
        self.books_at_payment = None
        try:
            result = super()._tax_and_settle()
        finally:
            self.in_settlement = False
        if self.books_at_payment is None:
            raise ArithmeticError('Missing actual settlement claim snapshot')
        events = self.mechanism_events[m0:]
        journal = self.adapter_ledger.events[j0:]
        markers = [m for m in events
                   if m['event'] in ('cash_settlement', 'cash_settlement_skipped')]
        close = {m['group']: m for m in markers}
        if len(markers) != len(close) or set(close) != {b.group for b in self.books_at_payment}:
            raise ArithmeticError('Require exactly one current cash close per issuer')
        by_slot = {(b.group, s.slot_id, s.beneficiary)
                   for b in self.books_at_payment for s in b.slots}
        self.away_since = {k: t for k, t in self.away_since.items() if k in by_slot}
        expected = Counter()
        for book in self.books_at_payment:
            issuer = book.group
            source = f'bank:{issuer}'
            marker = close[issuer]
            if marker['tick'] != self.tick:
                raise ArithmeticError('Wrong settlement phase tick')
            prior = sum(j['amount'] for j in journal
                        if j['source'] == source and j['cause'] in PRIORITY)
            authorized = marker.get('authorized_cash', 0)
            available = authorized - prior
            denom = lcm(*(s.fraction.denominator for s in book.slots))
            blocks, remainder = divmod(available, denom)
            if (available < 0 or (marker['event'] == 'cash_settlement' and
                (marker['remainder'] != remainder or marker['spent'] != prior + blocks*denom))):
                raise ArithmeticError('Settlement cash budget mismatch')
            for s in book.slots:
                pid = s.beneficiary
                if pid is None:
                    residence, cause = None, 'dividend_escrow'
                    target = f'escrow:{issuer}:{s.slot_id}'
                else:
                    p = self.people[pid]
                    if not p.alive:
                        raise ArithmeticError('Dead claimant at payment')
                    residence, cause, target = p.group, 'cash_dividend', f'person:{pid}'
                n = Fraction(blocks*denom) * s.fraction
                if n.denominator != 1:
                    raise ArithmeticError('Nonintegral allocation')
                if n:
                    expected[source, target, cause, int(n), s.slot_id] += 1
                lag = self.away_since.get((issuer, s.slot_id, pid))
                if lag is not None and (lag >= self.tick or residence == issuer):
                    raise ArithmeticError('Later nonresident receipt has invalid departure')
                kind = ('dormant' if pid is None else 'resident' if residence == issuer
                        else 'departed_holder' if lag is not None else 'other_nonresident')
                reason = ('paid' if n else 'unfunded_governance'
                          if marker['event'] == 'cash_settlement_skipped' else 'below_block')
                self.slots.append(dict(t=self.tick, issuer=issuer, slot=s.slot_id, pid=pid,
                                       site=residence, departure=lag, kind=kind, amount=int(n),
                                       reason=reason, leftover=available, denominator=denom))
        actual = Counter((j['source'], j['destination'], j['cause'], j['amount'],
                         j['slot_id'] if j['cause'] == 'cash_dividend'
                         else int(j['destination'].split(':')[-1]))
                         for j in journal if j['cause'] in CLAIM)
        if any(j['tick'] != self.tick for j in journal if j['cause'] in CLAIM) or actual != expected:
            raise ArithmeticError('Claim slot allocations lack exact journal receipts')
        return result


def replay(seed, env, arm, cap):
    w = Observer(seed=seed, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment=env, audit_effective=False, exit_enabled=True,
               distribution_cash_limit=cap)))
    w.slots, w.away_since, w.requested = [], {}, arm['request']
    movement_count = 0
    for t in TICKS:
        m0 = len(w.mechanism_events)
        w.step()
        events = [m for m in w.mechanism_events[m0:] if m['event']=='migration_committed']
        movement_count += sum(len(m['household']) for m in events)
        if cap == CAPS[0]:
            base = arm['ticks'][t-1]
            if (base['flow'] != [[m['origin'], m['destination'], m['household']] for m in events]
                    or base['food'] != sum(m['food_cost'] for m in events)
                    or base['survivors'] != sorted(p.pid for p in w.people.values() if p.alive)):
                raise ArithmeticError('Pinned native trajectory did not reproduce')
    if cap == CAPS[0] and (w.onset_pre_sha != arm['onset_pre_sha']
                           or w.onset_actor != arm['actor']
                           or _digest(_rng_states(w)) != arm['endpoint_rng_sha']):
        raise ArithmeticError('Pinned native onset or endpoint did not reproduce')
    return [s for s in w.slots if s['t'] in TICKS], movement_count


def statistics(slots):
    return {
        role: dict(opportunities=sum(s['kind']==role for s in slots),
                   paying=sum(s['kind']==role and s['amount']>0 for s in slots),
                   units=sum(s['amount'] for s in slots if s['kind']==role),
                   below_block=sum(s['kind']==role and s['reason']=='below_block' for s in slots),
                   unfunded=sum(s['kind']==role and s['reason']=='unfunded_governance' for s in slots))
        for role in ('resident','departed_holder','other_nonresident','dormant')
    }


def evaluate():
    source = json.loads(SOURCE.read_text())
    caps = []
    for cap in CAPS:
        ex = None
        allslots, arms = [], []
        for row in source['states']:
            seed, env = row['seed'], row['environment']
            for arm in row['conditions'][0]['arms'][1::2]:
                slots, moved = replay(seed, env, arm, cap)
                allslots.extend(slots)
                hit = next((s for s in slots if s['kind']=='departed_holder' and s['amount']), None)
                if ex is None and hit is not None:
                    ex = dict(seed=seed, environment=env, request=arm['request'], **hit)
                arms.append(dict(seed=seed, environment=env, request=arm['request'], moves=moved,
                                 slot_windows=len(slots), departed=statistics(slots)['departed_holder']))
        caps.append(dict(limit=cap, results=statistics(allslots), example=ex, arms=arms))
    return dict(schema='institutional-lab/native-claim-receipts/v1', caps=caps)


def render(report):
    def row(obj):
        return json.dumps(obj, sort_keys=True, separators=(',', ':'))

    caps = []
    for cap in report['caps']:
        header = row({k: v for k, v in cap.items() if k != 'arms'})[:-1]
        arms = ',\n'.join('    ' + row(a) for a in cap['arms'])
        caps.append('  ' + header + ',"arms":[\n' + arms + '\n  ]}')
    return '{"schema":' + row(report['schema']) + ',"caps":[\n' + ',\n'.join(caps) + '\n]}'


if __name__ == '__main__':
    print(render(evaluate()))
