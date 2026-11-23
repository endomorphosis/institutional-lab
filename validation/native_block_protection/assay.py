"""Feedback-capable native experiment: ring-fence one complete dividend block."""
from collections import Counter
from itertools import product
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import TICKS

DESIGN = Path(__file__).with_name('design.json')


class Observe(IntegratedSocietyWorld):
    def _tax_and_settle(self):
        if self.tick==1:
            self.opening = _digest(dict(people=[vars(p) for p in self.people.values()],
                                        books=repr(self.claim_books),cash=self._accounts(),
                                        offices=self.executives,rng=_rng_states(self)))
        j0, e0 = len(self.adapter_ledger.events), len(self.mechanism_events)
        result = super()._tax_and_settle()
        m, = [e for e in self.mechanism_events[e0:] if e.get('group')==0
              and e['event'] in ('cash_settlement','cash_settlement_skipped')]
        credits = [j for j in self.adapter_ledger.events[j0:] if j['source']=='bank:0']
        paid = Counter()
        for j in credits:
            paid[j['cause']] += j['amount']
            if j['cause']=='cash_dividend':
                p = int(j['destination'].split(':')[1])
                if self.people[p].group != 0:
                    paid['away'] += j['amount']
        allowed = {'cash_dividend','dividend_escrow','resident_rebate','executive_stipend'}
        if any(j['cause'] not in allowed for j in credits):
            raise ArithmeticError('Unexpected discretionary or settlement flow')
        budget = m.get('authorized_cash',0)
        if (sum(j['amount'] for j in credits)!=m.get('spent',0) or
                m.get('bank_before',0)-m.get('bank_after',0)!=m.get('spent',0)):
            raise ArithmeticError('Cash proof from native journal did not close')
        block = self.claim_books[0].denominator_block
        if block!=4:
            raise ArithmeticError('Unexpected claim block')
        left = budget-paid['executive_stipend']
        local = bool(self.living(group=0))
        expected_rebate = min(int(local), left - (4 if self.protect and left>=4 else 0))
        expected_block = (left-expected_rebate)//4*4
        if (paid['resident_rebate'],paid['cash_dividend']+paid['dividend_escrow']) != (
                expected_rebate,expected_block):
            raise ArithmeticError('Native payment schedule does not match policy oracle')
        self.fiscal = (budget, paid['executive_stipend'], paid['resident_rebate'],
                       paid['cash_dividend'],paid['dividend_escrow'],paid['away'],
                       m.get('remainder',0))
        return result


def run(seed, env, cap, gate, protect):
    w = Observe(seed=seed, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment=env,audit_effective=False,exit_enabled=gate,
               distribution_cash_limit=cap)))
    w.protect = protect
    focal = {p.pid for p in w.living(group=0)}
    ticks = []
    for t in TICKS:
        w.set_actions([{'rebate':1, **({'protect_claim_block':True} if protect else {})},{},{}])
        m0, o0 = len(w.mechanism_events), len(w.observations)
        w.step()
        moves = [e for e in w.mechanism_events[m0:] if e['event']=='migration_committed']
        rows = w.observations[o0:]
        if any(r['scope']!='final_after_migration' or r['tick']!=t for r in rows):
            raise ArithmeticError('Wrong period outcomes')
        if not gate and moves:
            raise ArithmeticError('Closed native mobility still recorded moves')
        ticks.append(dict(t=t, fiscal=list(w.fiscal), in_=sum(len(e['household']) for e in moves
                          if e['destination']==0), out=sum(len(e['household']) for e in moves if e['origin']==0),
                          total_moves=sum(len(e['household']) for e in moves),
                          founder_meals=sum(r['consumption'] for r in rows if r['pid'] in focal),
                          resident_count=len(w.living(group=0)), bank=w.societies[0]['bank']))
    totals = dict(rebate=sum(t['fiscal'][2] for t in ticks), claims=sum(t['fiscal'][3] for t in ticks),
                  escrow=sum(t['fiscal'][4] for t in ticks), away=sum(t['fiscal'][5] for t in ticks),
                  arrivals=sum(t['in_'] for t in ticks), departures=sum(t['out'] for t in ticks),
                  gross_moves=sum(t['total_moves'] for t in ticks),
                  founder_meals=sum(t['founder_meals'] for t in ticks),
                  founder_surviving=sum(w.people[p].alive for p in focal),
                  final_residents=ticks[-1]['resident_count'], final_bank=ticks[-1]['bank'])
    return dict(opening=w.opening, totals=totals, ticks=ticks,
                endpoint=_digest(dict(people=[vars(p) for p in w.people.values()],
                                      state=w._accounts(), books=repr(w.claim_books),
                                      rng=_rng_states(w), offices=w.executives)))


def evaluate():
    d = json.loads(DESIGN.read_text())
    if (d['focal'],d['requested_rebates_per_tick'],d['ticks'],
            d['audit_effective'],d['diversion_requested']) != (0,1,list(TICKS),False,False):
        raise ValueError('Design differs from the native experiment implementation')
    cells = []
    for cap, gate in product(d['ceilings'],d['gates']):
        pairs = []
        for env, seed in product(d['environments'],d['seeds']):
            first, protected = (run(seed,env,cap,gate,p) for p in (False,True))
            if first['opening']!=protected['opening']:
                raise ArithmeticError('Unmatched initial settlement')
            # Keep per-arm totals and checksums; retain full rows for a fixed
            # witness, and let run() reproduce detailed rows for any other pair.
            witness = dict(rebate_first=first['ticks'], block_first=protected['ticks']) if (
                cap==5 and gate and seed==520 and env=='abundant') else None
            pairs.append(dict(seed=seed, env=env, opening=first['opening'],
                              endpoints_equal=first['endpoint']==protected['endpoint'],
                              rows_equal=first['ticks']==protected['ticks'],
                              rebate_first=first['totals'], block_first=protected['totals'],
                              delta={k:protected['totals'][k]-v for k,v in first['totals'].items()},
                              **({'witness':witness} if witness else {})))
        cells.append(dict(cap=cap, gate=gate, pairs=pairs,
                          aggregate_delta={k:sum(p['delta'][k] for p in pairs)
                                           for k in pairs[0]['delta']}))
    return dict(schema='institutional-lab/native-block-protection/v1', cells=cells)


def render(report):
    def row(x):
        return json.dumps(x,sort_keys=True,separators=(',', ':'))
    cells = []
    for c in report['cells']:
        header = row({k:v for k,v in c.items() if k!='pairs'})[:-1]
        cells.append('  '+header+',"pairs":[\n'+',\n'.join('    '+row(p) for p in c['pairs'])+'\n  ]}')
    return '{"schema":'+row(report['schema'])+',"cells":[\n'+',\n'.join(cells)+'\n]}'


if __name__=='__main__':
    print(render(evaluate()))
