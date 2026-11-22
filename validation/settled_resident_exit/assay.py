"""Read actual fixed-resident outcomes without changing the retained intervention."""
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.settled_diversion_exit import _evaluate

TICKS = tuple(range(2, 8))
DISCOUNTS = ('1', '19/20')
TERMINAL_WEIGHT = Fraction(1, 4)
ARM_KEYS = ((False, False), (False, True), (True, False), (True, True))
OLD = Path(__file__).resolve().parents[1] / 'settled_audit_factorial/report.json'


def resident_rows(records, baseline):
    terminal = records['terminal']
    if terminal.keys() != baseline.keys():
        raise ArithmeticError('Incomplete terminal cohort')
    meals = {}
    for obs in records['observations']:
        key = obs['pid'], obs['tick']
        amount = obs['consumption']
        if (key[0] not in baseline or key[1] not in TICKS or key in meals
                or obs.get('scope') != 'final_after_migration'
                or type(amount) is not int or not 0 <= amount <= 2):
            raise ArithmeticError('Invalid actual meal observation')
        meals[key] = amount
    for pid, site in sorted(baseline.items()):
        alive, food, final_site = terminal[pid]
        actual = [meals.get((pid, t)) for t in TICKS]
        count = sum(a is not None for a in actual)
        if any(a is None for a in actual[:count]) or count < 1 or (alive and count != len(TICKS)):
            raise ArithmeticError('Missing observations before terminal exit from cohort')
        stock = food if alive else 0
        values = {}
        for d in DISCOUNTS:
            delta = Fraction(d)
            values[d] = str(sum((a or 0) * delta**i for i, a in enumerate(actual))
                            + TERMINAL_WEIGHT * stock * delta**(len(TICKS)-1))
        yield dict(pid=pid, baseline_site=site, living_openings=count, meal_units=actual,
                   terminal_alive=alive, terminal_food=stock, terminal_site=final_site if alive else None,
                   value=values)


def measures(rows):
    return dict(n=len(rows),
                meals=sum(sum(a or 0 for a in r['meal_units']) for r in rows),
                full_meals=sum(sum(a == 2 for a in r['meal_units']) for r in rows),
                living_openings=sum(r['living_openings'] for r in rows),
                survivors=sum(r['terminal_alive'] for r in rows),
                terminal_food=sum(r['terminal_food'] for r in rows),
                **{f'value_{d}':str(sum(Fraction(r['value'][d]) for r in rows)) for d in DISCOUNTS})


def differences(arms):
    a, b, c, d = arms
    out = dict(request_effect_closed={}, request_effect_open={}, interaction={})
    for key in a:
        x = Fraction(c[key]) - Fraction(a[key])
        y = Fraction(d[key]) - Fraction(b[key])
        for name, v in zip(out, (x, y, y-x)):
            out[name][key] = str(v) if key.startswith('value_') else int(v)
    return out


def movers_and_stayers(before, after):
    if [r['pid'] for r in before] != [r['pid'] for r in after]:
        raise ArithmeticError('Unpaired resident outcomes')
    out = {}
    for discount in DISCOUNTS:
        changes = [Fraction(b['value'][discount])-Fraction(a['value'][discount]) for a,b in zip(before,after)]
        out[discount] = dict(gain=sum(d > 0 for d in changes), tie=sum(d == 0 for d in changes),
                             loss=sum(d < 0 for d in changes))
    return out


def evaluate():
    frozen = json.loads(OLD.read_text())['conditions']
    conditions = []
    for audit, legacy in zip((False, True), frozen, strict=True):
        raw = {}
        trial = _evaluate(audit_effective=audit, resident_records=raw)
        if legacy['audit_effective'] is not audit or trial != legacy['protocol']:
            raise ArithmeticError('Retained protocol parity failed')
        baseline = raw['baseline']
        focal, = trial['household']
        predicates = {'all': lambda r: True, 'focal': lambda r: r['pid'] == focal,
                      **{f'baseline_site_{i}': lambda r, site=i: r['baseline_site'] == site
                         for i in range(3)}}
        arms = []
        groups = []
        for (request, gate), arm, obs in zip(ARM_KEYS, trial['arms'], raw['arms'], strict=True):
            if (arm['request'], arm['exit_gate'], arm['onset_settlement']['source_diversion'],
                    arm['migration_result']['accepted'], arm['migration_food_cost']) != (
                    request, gate, int(request), gate, int(gate)):
                raise ArithmeticError('Unexpected intervention first stage')
            rows = list(resident_rows(obs, baseline))
            by_group = {g:[r for r in rows if f(r)] for g,f in predicates.items()}
            groups.append(by_group)
            arms.append(dict(request=request, exit_gate=gate, residents=rows,
                             summaries={g:measures(v) for g,v in by_group.items()},
                             executive_source_cash=arm['total']['original_executive_source_cash']))
        conditions.append(dict(audit_effective=audit, arms=arms,
            contrasts={g:differences([a['summaries'][g] for a in arms]) for g in predicates},
            exit_enabled_value_comparisons=[
                dict(request=request, cohorts={g:movers_and_stayers(groups[i][g],groups[i+1][g])
                                               for g in predicates})
                for request,i in ((False,0),(True,2))]))
    return dict(schema='institutional-lab/settled-resident-exit/v1', ticks=list(TICKS),
                terminal_weight=str(TERMINAL_WEIGHT), focal_household=trial['household'],
                conditions=conditions)


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
