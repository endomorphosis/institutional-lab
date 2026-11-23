"""Reconstruct the financing contrast from raw receipts and migration events."""
from collections import Counter
import json
from pathlib import Path

from .assay import run


def verify():
    path = Path(__file__).with_name('report.json')
    saved = json.loads(path.read_text())
    totals = Counter()
    for case in saved['cases']:
        phases = run(case['seed'], case['environment'])
        local = Counter()
        for p in phases:
            a, b = p['external'], p['treasury']
            outside_credits = Counter()
            domestic_credits = Counter()
            domestic_debits = Counter()
            for row in a['journal']['events']:
                if row['source'] != 'outside_readiness':
                    raise ArithmeticError('The matched grant is not externally funded')
                outside_credits[row['destination']] += row['amount']
            for row in b['journal']['events']:
                bank = int(row['source'].removeprefix('bank:'))
                domestic_debits[bank] += row['amount']
                domestic_credits[row['destination']] += row['amount']
            bank_loss = {i:x-y for i,(x,y) in enumerate(zip(a['banks'], b['banks'])) if x != y}
            if (outside_credits != domestic_credits or bank_loss != domestic_debits
                    or sum(domestic_debits.values()) != sum(domestic_credits.values())):
                raise ArithmeticError('Double-entry receipt totals differ')
            local['food'] += sum(domestic_debits.values())
            local['funded_phases'] += bool(domestic_debits)
            for idx in domestic_debits:
                local['bank_'+str(idx)] += domestic_debits[idx]

            def commits(o):
                return {i:r['destination'] for r in o['requests']
                        if r['event'] == 'migration_committed' for i in r['household']}

            base, left, right = (commits(o) for o in (p['baseline'], a['outcome'], b['outcome']))
            local.update(dict(none=len(base), external=len(left), treasury=len(right)))
            local['lost'] += len(left.keys() - right.keys())
            local['added'] += len(right.keys() - left.keys())
            local['rerouted'] += sum(left[i] != right[i] for i in left.keys() & right.keys())
            ext_routes = {(tuple(r['household']),r['destination']) for r in a['outcome']['requests']
                          if r['event'] == 'migration_committed'}
            local['blocked'] += sum((tuple(r['household']),r['destination']) in ext_routes
                                    and r['reason'] == 'admission:current_public_liquidity'
                                    for r in b['outcome']['requests'])
        s = case['summary']
        if any(s['arm_totals'][a]['person_moves'] != local[a] for a in ('none','treasury','external')):
            raise ArithmeticError('Case move counts differ')
        totals.update(local)
    s = saved['summary']
    expected = s['person_transitions']['treasury_vs_external']
    if ({k: totals[k] for k in ['lost','added','rerouted']}
            != {k: expected[k+'_people'] for k in ['lost','added','rerouted']}
            or totals['blocked'] != s['external_commit_routes_rejected_public_liquidity_under_treasury']
            or totals['funded_phases'] != s['phases_with_payment']
            or any(totals['bank_'+str(i)] != s['paid_food_by_site'][str(i)] for i in range(3))):
        raise ArithmeticError('Retained financing contrast does not reproduce')
    return dict(totals)


if __name__ == '__main__':
    print(json.dumps(verify(), sort_keys=True))
