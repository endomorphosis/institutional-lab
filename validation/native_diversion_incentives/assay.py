"""Matched diversion requests under two cash priorities and two mobility gates."""
from collections import Counter
from itertools import product
import json

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_block_protection.assay import DESIGN, TICKS

CAPS = (5, 6, 7)
ACTOR_CREDITS = {'cash_dividend':'title', 'executive_stipend':'stipend',
                 'executive_diversion':'diversion', 'resident_rebate':'rebate'}
MEASURES = ('diversion','title','stipend','rebate','tax','selected_net',
            'focal_dividends','away_dividends','focal_rebates','departures','arrivals')


class Observer(IntegratedSocietyWorld):
    focal_site = 0

    def _tax_and_settle(self):
        site = self.focal_site
        if self.tick==1:
            self.actor = self.executives[site]
            self.opening = _digest(dict(people=[vars(p) for p in self.people.values()],
                                        books=repr(self.claim_books),cash=self._accounts(),
                                        offices=self.executives,rng=_rng_states(self)))
            if self.actor is None:
                raise ArithmeticError('Fixture requires a pre-settlement focal incumbent')
        actions = [{} for _ in self.societies]
        actions[site] = dict(rebate=1, protect_claim_block=self.protected,
                             divert=(self.request and self.tick==1),
                             divert_actor=self.actor if self.tick==1 else None)
        self.set_actions(actions)
        j0, m0 = len(self.adapter_ledger.events), len(self.mechanism_events)
        out = super()._tax_and_settle()
        j = self.adapter_ledger.events[j0:]
        cash, t, focal = Counter(), f'person:{self.actor}', f'bank:{site}'
        for e in j:
            s,z,n,k = (e[x] for x in ('source','destination','amount','cause'))
            if s==focal and z==t and k in ACTOR_CREDITS:
                cash[ACTOR_CREDITS[k]] += n
            if s==t and z==focal and k=='explicit_private_tax':
                cash['tax'] += n
            if s==focal and k=='cash_dividend':
                cash['focal_dividends'] += n
                if self.people[int(z.split(':')[1])].group!=site:
                    cash['away_dividends'] += n
            if s==focal and k=='resident_rebate':
                cash['focal_rebates'] += n
        cash['selected_net'] = sum(cash[k] for k in ACTOR_CREDITS.values())-cash['tax']
        marker, = [e for e in self.mechanism_events[m0:] if e.get('group')==site
                   and e['event'] in ('cash_settlement','cash_settlement_skipped')]
        authorized = marker.get('authorized_cash',0)
        spend = sum(e['amount'] for e in j if e['source']==focal)
        if spend!=marker.get('spent',0):
            raise ArithmeticError('Actual cash journal and settlement marker disagree')
        diversion = sum(e['amount'] for e in j if e['source']==focal
                        and e['cause']=='executive_diversion')
        if diversion != cash['diversion'] or diversion not in (0,int(self.request and self.tick==1)):
            raise ArithmeticError('Unassigned diversion or changed recipient')
        if self.tick==1:
            stipend = sum(e['amount'] for e in j if e['source']==focal
                          and e['cause']=='executive_stipend')
            room = authorized-stipend
            protected = 4 if self.protected and room>=4 else 0
            if self.claim_books[site].denominator_block!=4:
                raise ArithmeticError('Assay requires one four-unit claim block')
            if diversion != int(self.request and stipend==1 and room>protected):
                raise ArithmeticError('First-stage cash differs from independent arithmetic')
            self.first = [authorized,stipend,diversion,cash['focal_rebates'],
                          cash['focal_dividends'],cash['title'],cash['selected_net']]
        self.cash.update(cash)
        return out


def replay(seed, env, cap, gate, protected, request):
    w = Observer(seed=seed, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment=env, audit_effective=False, exit_enabled=gate,
               distribution_cash_limit=cap)))
    w.protected, w.request, w.cash = protected, request, Counter()
    for _ in TICKS:
        start = len(w.mechanism_events)
        w.step()
        for e in w.mechanism_events[start:]:
            if e['event']=='migration_committed':
                if not gate:
                    raise ArithmeticError('Movement recorded with exit shut')
                w.cash['departures'] += len(e['household'])*int(e['origin']==0)
                w.cash['arrivals'] += len(e['household'])*int(e['destination']==0)
    return w.opening, w.actor, w.first, {k:w.cash[k] for k in MEASURES}


def evaluate():
    d = json.loads(DESIGN.read_text())
    cells = []
    for cap, gate, protected in product(CAPS,d['gates'],(False,True)):
        pairs = []
        for env,seed in product(d['environments'],d['seeds']):
            no, yes = [replay(seed,env,cap,gate,protected,request) for request in (False,True)]
            if no[:2]!=yes[:2]:
                raise ArithmeticError('Initial comparison not matched')
            delta = {k:yes[3][k]-no[3][k] for k in MEASURES}
            pairs.append(dict(seed=seed,env=env,actor=no[1],opening=no[0],delta=delta,
                              no_first=no[2],request_first=yes[2]))
        cells.append(dict(cap=cap,gate=gate,protected=protected,pairs=pairs,
                          aggregate={k:sum(p['delta'][k] for p in pairs) for k in MEASURES}))
    lookup = {(c['cap'],c['gate'],c['protected']):c for c in cells}
    comparisons = []
    for cap,protected in product(CAPS,(False,True)):
        opened = lookup[cap,True,protected]
        closed = lookup[cap,False,protected]
        for a,b in zip(opened['pairs'],closed['pairs'],strict=True):
            if (a['seed'],a['env'],a['actor'],a['opening'])!=(b['seed'],b['env'],b['actor'],b['opening']):
                raise ArithmeticError('Gate contrast did not preserve opening')
        x,y = opened['aggregate'],closed['aggregate']
        comparisons.append(dict(cap=cap,protected=protected,
                                request_effect_open_minus_closed={k:x[k]-y[k] for k in MEASURES}))
    return dict(schema='institutional-lab/native-diversion-incentives/v1',
                first_columns=['authorized','stipend','diversion','focal_rebates',
                               'focal_dividends','actor_title','actor_selected_net'],
                cells=cells,gate_interactions=comparisons)


def render(report):
    def row(x):
        return json.dumps(x,sort_keys=True,separators=(',',':'))

    cells = []
    for c in report['cells']:
        header = row({k:v for k,v in c.items() if k!='pairs'})[:-1]
        cells.append('  '+header+',"pairs":[\n'+',\n'.join('    '+row(p) for p in c['pairs'])+'\n  ]}')
    return row({k:v for k,v in report.items() if k!='cells'})[:-1]+',"cells":[\n'+',\n'.join(cells)+'\n]}'


if __name__=='__main__':
    print(render(evaluate()))
