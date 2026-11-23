"""Measure who gains from the same paired one-shot appropriation experiment."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json

from validation.native_diversion_placement import assay as placement

fiscal = placement.fiscal
COHORTS = ('incumbent', 'other_initial_focal', 'initial_elsewhere', 'all_initial')
METRICS = ('terminal_food', 'cumulative_meals', 'alive')


class Observer(fiscal.Observer):
    def _tax_and_settle(self):
        start = len(self.adapter_ledger.events)
        result = super()._tax_and_settle()
        if self.tick == 1:
            self.initial_disbursements = tuple(
                (int(e['destination'].split(':')[1]), e['cause'], e['amount'])
                for e in self.adapter_ledger.events[start:]
                if e['source'] == f'bank:{self.focal_site}'
                and e['destination'].startswith('person:'))
            self.initial_bank_spend = sum(
                e['amount'] for e in self.adapter_ledger.events[start:]
                if e['source'] == f'bank:{self.focal_site}')
        return result


def replay(d, env, seed, regimes, site, gate, request):
    w = Observer(seed=seed, regimes=regimes, config=fiscal.IntegratedConfig(
        **dict(fiscal.SETUP, environment=env, exit_enabled=gate, audit_effective=d['audit_effective'],
               distribution_cash_limit=d['distribution_cash_limit'])))
    w.focal_site = site
    w.protected, w.request, w.cash = d['protect_claim_block'], request, Counter()
    initial = tuple(sorted((pid, p.group, p.food) for pid, p in w.people.items() if p.alive))
    ids = {p[0] for p in initial}
    observed_meals, observed_stock = Counter(), Counter()
    for _ in range(d['horizon']):
        start = len(w.observations)
        tick_meals = Counter()
        w.step()
        for event in w.observations[start:]:
            if event['pid'] in ids:
                observed_meals[event['pid']] += event['consumption']
                observed_stock[event['pid']] += event['stock_change']
                tick_meals[event['pid']] += event['consumption']
        if any(tick_meals[pid] != w._tick_actual_consumption.get(pid,0) for pid in ids):
            raise ArithmeticError('Native meal totals disagree with final observations')
    if w.actor not in ids:
        raise ArithmeticError('Incumbent not in the fixed opening cohort')
    outcomes = {}
    for pid, _, food in initial:
        p = w.people[pid]
        if p.food != food + observed_stock[pid] or (not p.alive and p.food):
            raise ArithmeticError('Opening-cohort stock does not telescope')
        outcomes[pid] = (p.food, observed_meals[pid], int(p.alive))
    births = [p for pid,p in w.people.items() if pid not in ids and p.alive]
    if len(births)+sum(v[2] for v in outcomes.values()) != len(w.living()):
        raise ArithmeticError('Opening cohort and later entrants do not partition terminal survivors')
    return dict(digest=w.opening, census=initial, actor=w.actor, outcomes=outcomes,
                first=w.initial_disbursements, first_spend=w.initial_bank_spend, paid=w.first[2],
                later_alive=len(births), later_food=sum(p.food for p in births))


def difference(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def measure(effects, members):
    rows = [effects[pid] for pid in members]
    return dict(n=len(rows), totals=[sum(r[i] for r in rows) for i in range(len(METRICS))],
                food_signs=[sum((r[0]>0)-(r[0]<0)==k for r in rows) for k in (-1,0,1)])


def pair(yes,no,members):
    effect = {pid:difference(yes['outcomes'][pid], row) for pid,row in no['outcomes'].items()}
    initial_payments = Counter()
    for arm, sign in ((yes,1),(no,-1)):
        for pid,cause,amount in arm['first']:
            key = next((k for k in COHORTS[:-1] if pid in members[k]),'nonopening')
            initial_payments[f'{key}:{cause}'] += sign*amount
    spend = yes['first_spend']-no['first_spend']
    if sum(initial_payments.values()) != spend:
        raise ArithmeticError('First-settlement payment incidence does not reconcile to focal bank spend')
    return effect, dict(cohorts={k:measure(effect,ids) for k,ids in members.items()},
                        first_payments={k:v for k,v in sorted(initial_payments.items()) if v},
                        first_spend=spend, paid=yes['paid'],
                        later_alive=yes['later_alive']-no['later_alive'],
                        later_food=yes['later_food']-no['later_food'])


def evaluate():
    raw = placement.DESIGN.read_bytes()
    d = json.loads(raw)
    cases = []
    for env,seed,regimes,site in product(d['environments'],d['seeds'],
                                       permutations(fiscal.REGIMES),d['focal_sites']):
        runs = {(g,t):replay(d,env,seed,regimes,site,g,t)
                for g,t in product((False,True),repeat=2)}
        openings = {(r['digest'],r['census'],r['actor']) for r in runs.values()}
        if len(openings)!=1:
            raise ArithmeticError('Mismatched opening state, census or incumbent')
        ((digest,census,actor),) = openings
        members = dict(incumbent=[actor],
                       other_initial_focal=[pid for pid,g,_ in census if g==site and pid!=actor],
                       initial_elsewhere=[pid for pid,g,_ in census if g!=site and pid!=actor],
                       all_initial=[pid for pid,_,_ in census])
        if any(runs[g,False]['paid'] or runs[g,True]['paid']!=1 for g in (False,True)):
            raise ArithmeticError('The experiment requires a funded request and an unfunded control')
        close, closed = pair(runs[False,True],runs[False,False],members)
        op, opened = pair(runs[True,True],runs[True,False],members)
        interaction = {pid:difference(op[pid],close[pid]) for pid in close}
        cases.append(dict(environment=env,seed=seed,placement=list(regimes),site=site,
                          opening_sha256=digest,actor=actor,closed=closed,open=opened,
                          interaction={k:measure(interaction,ids) for k,ids in members.items()}))
    return dict(schema='institutional-lab/native-diversion-incidence/v1',
                design_sha256=sha256(raw).hexdigest(),metrics=METRICS,
                food_sign_order=['loss','tie','gain'],cases=cases)


def render(report):
    def row(x):
        return json.dumps(x,sort_keys=True,separators=(',',':'))
    return (row({k:v for k,v in report.items() if k!='cases'})[:-1]+',"cases":[\n'+
            ',\n'.join('  '+row(v) for v in report['cases'])+'\n]}')


if __name__=='__main__':
    print(render(evaluate()))
