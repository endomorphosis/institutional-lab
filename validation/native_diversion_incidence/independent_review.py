"""Replay the raw native world without importing the incidence observer."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
from institutional_lab.integrated_society import IntegratedSocietyWorld, IntegratedConfig
from institutional_lab.settled_diversion_exit import SETUP

class Source(IntegratedSocietyWorld):
    def _tax_and_settle(self):
        if self.tick == 1:
            self.actor = self.executives[self.site]
        actions = [{} for _ in self.societies]
        actions[self.site] = {
            'rebate': 1, 'protect_claim_block': False,
            'divert': self.tick == 1 and self.request,
            'divert_actor': self.actor if self.tick == 1 else None,
        }
        self.set_actions(actions)
        return super()._tax_and_settle()

def raw(case, gate, request):
    w = Source(seed=case['seed'], regimes=tuple(case['placement']), config=IntegratedConfig(
        **dict(SETUP, environment=case['environment'], exit_enabled=gate,
               audit_effective=False, distribution_cash_limit=5)))
    w.site, w.request = case['site'], request
    initial = {p.pid:p.group for p in w.living()}
    meals = Counter()
    for _ in range(7):
        w.step()
        meals.update(w._tick_actual_consumption)
    journal = Counter()
    for e in w.adapter_ledger.events:
        if e['tick'] == 1 and e['source'] == f'bank:{w.site}':
            journal[e['cause'],e['destination']] += e['amount']
    assert w.actor == case['actor']
    endpoint = {i:(w.people[i].food, meals[i], int(w.people[i].alive)) for i in initial}
    entrants = [p for p in w.living() if p.pid not in initial]
    return (initial, endpoint, journal, len(entrants), sum(p.food for p in entrants))

def stats(values, ids):
    values = [values[i] for i in ids]
    return dict(n=len(ids),totals=[sum(v[j] for v in values) for j in range(3)],
                food_signs=[sum(f(v[0]) for v in values)
                for f in (lambda x:x<0,lambda x:x==0,lambda x:x>0)])

def diff(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))

def main():
    cases = json.loads(Path(__file__).with_name('report.json').read_text())['cases']
    for case in cases:
        runs = {(g,r):raw(case,g,r) for g,r in product((False,True),repeat=2)}
        initial = runs[False,False][0]
        assert all(r[0] == initial for r in runs.values())
        actor, site = case['actor'], case['site']
        cohorts = dict(incumbent=[actor],all_initial=list(initial),
                       other_initial_focal=[i for i,g in initial.items() if g==site and i!=actor],
                       initial_elsewhere=[i for i,g in initial.items() if g!=site and i!=actor])
        effects = {}
        for g,k in ((False,'closed'),(True,'open')):
            y,n = runs[g,True],runs[g,False]
            effects[g] = {i:diff(y[1][i],n[1][i]) for i in initial}
            for name, ids in cohorts.items():
                assert stats(effects[g],ids) == case[k]['cohorts'][name], (case,k,name)
            y[2].subtract(n[2])
            assert {k:v for k,v in y[2].items() if v} == {('executive_diversion',f'person:{actor}'): 1}
            assert diff(y[3:],n[3:]) == (case[k]['later_alive'],case[k]['later_food']) == (0,0)
        interaction = {i:diff(effects[True][i],effects[False][i]) for i in initial}
        for name, ids in cohorts.items():
            assert stats(interaction,ids) == case['interaction'][name]
    print('Independent raw-world replay: 72 fixed censuses, 288 paths; all cohort outcomes, cash incidence and participant sign counts reproduced.')


if __name__ == '__main__':
    main()
