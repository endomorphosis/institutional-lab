"""Prospective fixed-cell readout of the constructed settlement/exit assay."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import json

from institutional_lab.settled_diversion_exit import MissingOnsetActors, _evaluate, prepare
from validation.settled_resident_exit.assay import (
    ARM_KEYS, DISCOUNTS, TERMINAL_WEIGHT, TICKS, differences, measures, movers_and_stayers, resident_rows,
)

DESIGN = Path(__file__).with_name('design.json')


def source_resident_metrics(rows, focal):
    return {k:measures(v) for k,v in [
        ('all', rows), ('source', [r for r in rows if r['baseline_site'] == 0]),
        ('focal', [r for r in rows if r['pid'] == focal])]}


def evaluate_opening(seed, environment, audits):
    try:
        prepared = prepare(seed=seed, environment=environment)
    except MissingOnsetActors:
        return dict(seed=seed, environment=environment, status='missing_onset_actors', outcomes=[])
    out = []
    for audit in audits:
        baseline = {}
        protocol = _evaluate(audit_effective=audit, resident_records=baseline, prepared=prepared,
                             require_first_stages=False)
        pairs = []
        arms = []
        cohort_rows = []
        focal, = protocol['household']
        for (request, gate), r, obs in zip(ARM_KEYS, protocol['arms'], baseline['arms'], strict=True):
            if (r['request'],r['exit_gate']) != (request,gate):
                raise ArithmeticError('Wrong arm order')
            paid = r['onset_settlement']['source_diversion']
            move = r['migration_result']
            if paid not in (0,int(request)) or r['migration_food_cost'] != int(move['accepted']):
                raise ArithmeticError('Invalid realized first stage')
            if r['total']['source_diversion'] != paid:
                raise ArithmeticError('Follow-up diversion was not disabled')
            cohort = list(resident_rows(obs,baseline['baseline']))
            cohort_rows.append(cohort)
            arms.append(dict(request=request, gate=gate, diversion=paid, move=move['accepted'],
                             move_reason=move['reason'], movement_food=r['migration_food_cost'],
                             before_gate=r['after_settlement_sha256'],
                             final_rng=r['history'][-1]['closing_rng_sha256'],
                             no_survival=[p['pid'] for p in cohort if not p['terminal_alive']],
                             metrics=source_resident_metrics(cohort,focal),
                             exec_cash=r['total']['original_executive_source_cash']))
        full = ([a['diversion'] for a in arms]==[0,0,1,1]
                and [a['move'] for a in arms]==[False,True,False,True])
        for offset in (0,2):
            a,b=arms[offset:offset+2]
            ca,cb=cohort_rows[offset:offset+2]
            pairs.append(dict(
                request=a['request'], values=movers_and_stayers(ca,cb),
                value_change={d:str(Fraction(b['metrics']['all'][f'value_{d}'])
                                    - Fraction(a['metrics']['all'][f'value_{d}'])) for d in DISCOUNTS},
                meal_change=b['metrics']['all']['meals']-a['metrics']['all']['meals'],
                survival_change=len(a['no_survival'])-len(b['no_survival']),
                survival_ids_changed=a['no_survival'] != b['no_survival']))
        out.append(dict(audit=audit, full_stage=full, arms=arms, pairs=pairs,
                        interactions={
                            g:differences([a['metrics'][g] for a in arms])['interaction']
                            for g in arms[0]['metrics']},
                        executive_cash_interaction=arms[3]['exec_cash']-arms[2]['exec_cash']
                            -arms[1]['exec_cash']+arms[0]['exec_cash']))
    return dict(seed=seed, environment=environment, status='ran', outcomes=out,
                focal=focal)


def summarize(openings, environments):
    result = []
    for env, stage in product(environments, (False,True)):
        outcomes = [o for a in openings if a['environment']==env for o in a['outcomes']
                    if o['full_stage'] is stage]
        pairs = [p for o in outcomes for p in o['pairs']]
        values = {}
        for d in DISCOUNTS:
            values[d] = dict(positive=sum(Fraction(p['value_change'][d])>0 for p in pairs),
                             zero=sum(Fraction(p['value_change'][d])==0 for p in pairs),
                             negative=sum(Fraction(p['value_change'][d])<0 for p in pairs),
                             aggregate_gain_with_losses=sum(Fraction(p['value_change'][d])>0
                                                            and p['values'][d]['loss']>0 for p in pairs))
        result.append(dict(environment=env, full_stage=stage, audit_conditions=len(outcomes),
                           comparisons=len(pairs), values=values,
                           equal_survivors_changed_ids=sum(p['survival_change']==0
                                                          and p['survival_ids_changed'] for p in pairs)))
    return result


def evaluate():
    design=json.loads(DESIGN.read_text())
    if (tuple(design['followup_ticks'])!=TICKS or tuple(design['discounts'])!=DISCOUNTS
            or Fraction(design['terminal_value_weight'])!=TERMINAL_WEIGHT
            or [design['source'],design['destination']]!=[0,1]
            or tuple(map(tuple,design['request_and_exit_cells']))!=ARM_KEYS
            or design['audits']!=[False,True]):
        raise ArithmeticError('Design differs from implementation')
    openings = [evaluate_opening(s,e,design['audits'])
                for e,s in product(design['environments'],design['seeds'])]
    return dict(schema='institutional-lab/settled-resident-panel/v1', openings=openings,
                summary=summarize(openings,design['environments']))


def render(report):
    # One line per state keeps the panel compact while separating distinct cases.
    return ('{\n  "schema": ' + json.dumps(report['schema']) + ',\n  "openings": [\n'
            + ',\n'.join('    ' + json.dumps(o, sort_keys=True, separators=(',', ':')) for o in report['openings'])
            + '\n  ],\n  "summary": ' + json.dumps(report['summary'], indent=2, sort_keys=True)
            + '\n}')


if __name__=='__main__':
    print(render(evaluate()))
