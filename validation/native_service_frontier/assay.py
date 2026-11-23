"""Fixed-state cash reprioritization, not a rerun of migration behavior."""
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_claim_receipts.assay import Observer, SOURCE, TICKS, statistics

CAPS = (4, 5, 6)
REPLAY_CAP = 5
REPLAY_CONTROL = Path(__file__).resolve().parents[1] / 'native_claim_receipts/report.json'


class BudgetObserver(Observer):
    def _tax_and_settle(self):
        m0, j0, s0 = len(self.mechanism_events), len(self.adapter_ledger.events), len(self.slots)
        result = super()._tax_and_settle()
        if self.tick not in TICKS:
            return result
        markers = [e for e in self.mechanism_events[m0:]
                   if e.get('group')==0 and e['event'] in ('cash_settlement','cash_settlement_skipped')]
        marker, = markers
        funded = marker['event']=='cash_settlement'
        stipend = sum(e['amount'] for e in self.adapter_ledger.events[j0:]
                      if e['source']=='bank:0' and e['cause']=='executive_stipend')
        book = self.books_at_payment[0]
        local = [s for s in self.slots[s0:] if s['issuer']==0]
        away = {s['slot'] for s in local if s['kind']=='departed_holder'}
        block = book.denominator_block
        toward_away = sum((book_slot.fraction * block for book_slot in book.slots
                           if book_slot.slot_id in away), Fraction())
        if block!=4 or toward_away.denominator!=1 or stipend not in (0, 1):
            raise ArithmeticError('Unexpected frozen assay cash schedule')
        self.budgets.append(dict(t=self.tick, funded=funded, stipend=stipend,
                                 before_bank=marker.get('bank_before'), reserve=self.config.treasury_reserve,
                                 award_away=int(toward_away), paid_away=sum(s['amount'] for s in local
                                                     if s['kind']=='departed_holder')))
        return result


def collect():
    source = json.loads(SOURCE.read_text())
    control = next(x for x in json.loads(REPLAY_CONTROL.read_text())['caps'] if x['limit']==REPLAY_CAP)
    pinned = {(a['seed'],a['environment'],a['request']):a for a in control['arms']}
    outcomes = []
    for row in source['states']:
        for arm in row['conditions'][0]['arms'][1::2]:
            w = BudgetObserver(seed=row['seed'], regimes=REGIMES, config=IntegratedConfig(
                **dict(SETUP, environment=row['environment'], audit_effective=False,
                       exit_enabled=True, distribution_cash_limit=REPLAY_CAP)))
            w.requested, w.slots, w.away_since, w.budgets = arm['request'], [], {}, []
            moves = 0
            for _ in TICKS:
                m0 = len(w.mechanism_events)
                w.step()
                moves += sum(len(e['household']) for e in w.mechanism_events[m0:]
                             if e['event']=='migration_committed')
            ref = pinned[row['seed'],row['environment'],arm['request']]
            slotted = [s for s in w.slots if s['t'] in TICKS]
            if ([b['t'] for b in w.budgets]!=list(TICKS)
                    or (moves,len(slotted),statistics(slotted)['departed_holder'])
                    !=(ref['moves'],ref['slot_windows'],ref['departed'])):
                raise ArithmeticError('Budget replay changed pinned cap-5 results')
            outcomes.extend(dict(seed=row['seed'], env=row['environment'], request=arm['request'], **b)
                            for b in w.budgets)
    return outcomes


def opportunity(event, cap):
    """One real-cash unit for service or one four-unit dividend block.

    Senior stipend stands. Treasury reserves cannot be consumed. The
    service is a hypothetical legitimate program payment, not native
    diversion, actual service output or a fiscal shock to the trajectories.
    """
    if not event['funded']:
        return 'neither', 0
    cash = min(cap, max(0, event['before_bank']-event['reserve']))-event['stipend']
    if cash < 0 or cash >= 8:
        raise ValueError('expected at most one representable block')
    if cash < 1:
        return 'neither', 0
    if cash < 4:
        return 'service_only', 0
    return ('both' if cash>=5 else 'exclusive'), event['award_away']


def frontier(events, cap):
    rows = [opportunity(e,cap) for e in events]
    counts = {tag:sum(x==tag for x,_ in rows)
              for tag in ('neither','service_only','exclusive','both')}
    weights = sorted((award for tag,award in rows if tag=='exclusive'), reverse=True)
    compatible = sum(award for tag,award in rows if tag=='both')
    available_services = counts['both'] + counts['service_only'] + len(weights)
    value = compatible
    endpoints = []
    # Native windows do not lend to one another: sacrifice the highest-value
    # exclusive service opportunities first for any allowed number of misses.
    for misses, added in enumerate([0, *weights]):
        value += added
        endpoints.append(dict(services=available_services-misses, away_paid=value,
                              blocks=counts['both']+misses))
    return dict(cap=cap, opportunity_counts=counts, all_service=endpoints[0],
                all_claims=endpoints[-1],
                efficient=[p for i,p in enumerate(endpoints)
                           if i==0 or p['away_paid']>endpoints[i-1]['away_paid']],
                max_away_by_services=endpoints)


def evaluate():
    events = collect()
    return dict(schema='institutional-lab/native-service-frontier/v1',
                native_replay_limit=REPLAY_CAP, focal_only=True, event_count=len(events),
                native_observed_away_units=sum(e['paid_away'] for e in events),
                caps=[frontier(events,c) for c in CAPS])


def render(data):
    keys = {k:v for k,v in data.items() if k != 'caps'}
    caps = ',\n'.join('  '+json.dumps(row,sort_keys=True,separators=(',',':')) for row in data['caps'])
    return json.dumps(keys,sort_keys=True)[:-1]+', "caps":[\n'+caps+'\n]}'


if __name__=='__main__':
    print(render(evaluate()))
