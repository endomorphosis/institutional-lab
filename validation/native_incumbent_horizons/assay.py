"""Fixed cap-five diversion test on disjoint seeds and repeated horizons."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

from validation.native_incumbent_stock import assay as stock
from validation.native_diversion_incentives import assay as fiscal

DESIGN = Path(__file__).with_name('design.json')


def replay(design, seed, env, gate, request):
    w = stock.Observer(seed=seed, regimes=fiscal.REGIMES, config=fiscal.IntegratedConfig(
        **dict(fiscal.SETUP, environment=env, exit_enabled=gate,
               distribution_cash_limit=design['distribution_cash_limit'],
               audit_effective=design['audit_effective'])))
    w.protected, w.request, w.cash = design['protect_claim_block'], request, Counter()
    w.actor_rows, w.prior_focal, w.other_journal = [], 0, Counter()
    endpoints, cumulative = [], [0]*4
    for tick in range(1, max(design['horizons'])+1):
        w.step()
        row = w.actor_rows[-1]
        for i in range(4):
            cumulative[i] += row[i]
        if tick in design['horizons']:
            snapshot = cumulative + list(row[4:])
            if snapshot[4] != w.opening_stock[0] + sum(snapshot[:3]) - snapshot[3]:
                raise ArithmeticError('Endpoint did not telescope')
            endpoints.append(snapshot)
    return [w.actor, w.opening, w.opening_stock[0]], w.first[2], endpoints


def subtract(a, b):
    return [x-y for x,y in zip(a,b,strict=True)]


def summarize(rows):
    return dict(total=list(map(sum, zip(*rows, strict=True))),
                focal_signs=[sum((x[0]>0)-(x[0]<0)==k for x in rows) for k in (-1,0,1)],
                food_signs=[sum((x[4]>0)-(x[4]<0)==k for x in rows) for k in (-1,0,1)],
                fiscal_loss_stock_gain=sum(x[0]<0<x[4] for x in rows))


def evaluate():
    raw = DESIGN.read_bytes()
    d = json.loads(raw)
    h, pairs = d['horizons'], []
    for env,seed in product(d['environments'],d['seeds']):
        arms = {(g,r):replay(d,seed,env,g,r) for g,r in product(d['gates'],(False,True))}
        opened, closed = {}, {}
        for gate, results in ((False,closed),(True,opened)):
            no, yes = arms[gate,False], arms[gate,True]
            if no[0]!=yes[0] or no[0]!=arms[False,False][0] or no[1]!=0 or yes[1] not in (0,1):
                raise ArithmeticError('Unmatched opening or invalid first stage')
            delta = [subtract(a,b) for a,b in zip(yes[2],no[2],strict=True)]
            if not yes[1] and any(any(row) for row in delta):
                raise ArithmeticError('Unfunded request changed a measured outcome')
            results.update(paid=yes[1], no=no[2], request=yes[2], delta=delta)
        actor,digest,food = arms[False,False][0]
        interactions = [subtract(a,b) for a,b in zip(opened['delta'],closed['delta'],strict=True)]
        pairs.append(dict(seed=seed,env=env,actor=actor,opening=digest,opening_food=food,
                          open=opened,closed=closed,open_minus_closed=interactions))

    summaries = []
    for env in ['pooled', *d['environments']]:
        sample = [p for p in pairs if env=='pooled' or p['env']==env]
        scopes = {name:[p[name]['delta'] for p in sample] for name in ('open','closed')}
        scopes['open_minus_closed'] = [p['open_minus_closed'] for p in sample]
        summaries.append(dict(environment=env,starts=len(sample),
                              first_stage={name:sum(p[name]['paid'] for p in sample) for name in ('open','closed')},
                              horizons=[dict(tick=tick, **{k:summarize([v[i] for v in rows])
                                                          for k,rows in scopes.items()}) for i,tick in enumerate(h)]))
    return dict(schema='institutional-lab/native-incumbent-horizons/v1',
                design_sha256=sha256(raw).hexdigest(),columns=d['outcomes'],sign_order=['loss','tie','gain'],
                horizons=h,summaries=summaries,pairs=pairs)


def render(report):
    row = lambda x: json.dumps(x,sort_keys=True,separators=(',',':'))
    header = row({k:v for k,v in report.items() if k not in ('pairs','summaries')})[:-1]
    return (header+',"summaries":[\n'+',\n'.join('  '+row(v) for v in report['summaries'])+
            '\n],"pairs":[\n'+',\n'.join('  '+row(v) for v in report['pairs'])+'\n]}')


if __name__ == '__main__':
    print(render(evaluate()))
