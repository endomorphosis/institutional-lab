"""Balance physical site, initial regime and the placement of both rivals."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import json

from validation.native_diversion_incentives import assay as fiscal
from validation.native_incumbent_stock import assay as stock

DESIGN = Path(__file__).with_name('design.json')


def replay(d, env, seed, placement, site, gate, request):
    w = stock.Observer(seed=seed, regimes=placement, config=fiscal.IntegratedConfig(
        **dict(fiscal.SETUP, environment=env, exit_enabled=gate, audit_effective=d['audit_effective'],
               distribution_cash_limit=d['distribution_cash_limit'])))
    w.focal_site = site
    w.protected, w.request, w.cash = d['protect_claim_block'], request, Counter()
    w.actor_rows, w.prior_focal, w.other_journal = [], 0, Counter()
    for _ in range(d['horizon']):
        w.step()
    cols = tuple(zip(*w.actor_rows, strict=True))
    result = [sum(c) for c in cols[:4]] + [c[-1] for c in cols[4:]]
    if result[4] - w.opening_stock[0] != sum(result[:3]) - result[3]:
        raise ArithmeticError('Fixed incumbent balance does not telescope')
    return (w.opening, w.actor, w.opening_stock), w.first[2], result


def delta(a, b):
    return [x-y for x,y in zip(a,b,strict=True)]


def summarize(cases):
    result = dict(n=len(cases),
                  first_stage=[sum(c[arm]['paid'] for c in cases) for arm in ('closed','open')])
    for label in ('closed','open','open_minus_closed'):
        rows = [c[label]['delta'] if label!='open_minus_closed' else c[label] for c in cases]
        result[label] = dict(totals=list(map(sum,zip(*rows,strict=True))),
                             food_signs=[sum((r[4]>0)-(r[4]<0)==k for r in rows)
                                         for k in (-1,0,1)])
    return result


def evaluate():
    raw = DESIGN.read_bytes()
    d = json.loads(raw)
    cases = []
    for env,seed,placement,site in product(d['environments'],d['seeds'],
                                          permutations(fiscal.REGIMES),d['focal_sites']):
        runs = {(g,t):replay(d,env,seed,placement,site,g,t)
                for g,t in product((False,True),repeat=2)}
        openings = {r[0] for r in runs.values()}
        if len(openings)!=1:
            raise ArithmeticError('Opening state or initial incumbent differed between arms')
        ((digest,actor,(food,alive)),) = openings
        if not alive:
            raise ArithmeticError('Focal incumbent not alive at opening')
        record = dict(environment=env,seed=seed,placement=list(placement),site=site,
                      initial_regime=placement[site],opening_sha256=digest,actor=actor,opening_food=food)
        for gate, label in ((False,'closed'),(True,'open')):
            _,z,no = runs[gate,False]
            _,paid,yes = runs[gate,True]
            if z or paid not in (0,1):
                raise ArithmeticError('Invalid first-stage diversion')
            effect = delta(yes,no)
            if not paid and any(effect):
                raise ArithmeticError('Unfunded request changed a measured outcome')
            record[label] = dict(no=no,request=yes,paid=paid,delta=effect)
        record['open_minus_closed'] = delta(record['open']['delta'],record['closed']['delta'])
        cases.append(record)
    by_regime_site = [dict(regime=r,site=i,**summarize([c for c in cases
                      if (c['initial_regime'],c['site'])==(r,i)]))
                      for r,i in product(fiscal.REGIMES,d['focal_sites'])]
    return dict(schema='institutional-lab/native-diversion-placement/v1',
                design_sha256=sha256(raw).hexdigest(),columns=stock.MEASURES,
                sign_order=['loss','tie','gain'],gate_order=['closed','open'],
                pooled=summarize(cases),by_regime_site=by_regime_site,cases=cases)


def render(result):
    def row(x):
        return json.dumps(x,sort_keys=True,separators=(',',':'))
    head = row({k:v for k,v in result.items() if k not in ('cases','by_regime_site')})[:-1]
    return (head+',"by_regime_site":[\n'+',\n'.join('  '+row(v) for v in result['by_regime_site'])+
            '\n],"cases":[\n'+',\n'.join('  '+row(v) for v in result['cases'])+'\n]}')


if __name__=='__main__':
    print(render(evaluate()))
