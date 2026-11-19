"""Audit-removal contrast for the frozen one-shot extraction/relocation protocol."""
import json
from .settled_diversion_exit import evaluate as run_protocol

COMPONENTS=('executive_stipend','executive_diversion','cash_dividend','resident_rebate')


def receipt_timeline(arm,executive):
    rows=[]
    for tick in range(1,8):
        events=[r for r in arm['source_cash_events'] if r['tick']==tick and r['destination']==f'person:{executive}']
        components={c:sum(r['amount'] for r in events if r['cause']==c) for c in COMPONENTS}
        if sum(components.values())!=sum(r['amount'] for r in events):raise ArithmeticError('Unclassified fixed executive cash')
        rows.append(dict(tick=tick,components=components,total=sum(components.values())))
    if sum(r['total'] for r in rows)!=arm['total']['original_executive_source_cash']:raise ArithmeticError('Timeline reconciliation failed')
    return rows


def evaluate():
    conditions=[]
    for audit in (False,True):
        protocol=run_protocol(audit_effective=audit)
        arms=protocol['arms'];executive=protocol['executive']
        timelines=[receipt_timeline(a,executive) for a in arms]
        fields=tuple(arms[0]['total'])
        request_effects={str(g):{f:arms[2+g]['total'][f]-arms[g]['total'][f] for f in fields} for g in (0,1)}
        conditions.append(dict(audit_effective=audit,protocol=protocol,fixed_executive_receipt_timelines=timelines,
            request_effect_by_exit_gate=request_effects))
    off,on=(c['protocol'] for c in conditions)
    for i in range(4):
        if off['arms'][i]['onset_settlement']!=on['arms'][i]['onset_settlement']:raise ArithmeticError('Audit changed onset cash')
        if off['arms'][i]['migration_result']!=on['arms'][i]['migration_result']:raise ArithmeticError('Audit changed movement first stage')
    if off['arms'][:2]!=on['arms'][:2]:raise ArithmeticError('No-request audit negative control failed')
    return dict(schema='institutional-lab/settled-audit-factorial/v1',conditions=conditions,
        audit_on_minus_off_exit_request_interaction={f:on['interaction'][f]-off['interaction'][f] for f in on['interaction']},
        scope='Audit effective flag changed only at common prepared onset. No legacy settlement runs in integrated engine; '
              'flag schedules diversion removal, leaving no-request paths identical. Single constructed midtick state, '
              'not automatic exit, natural mediation, optimizing ruler or empirical estimate.')

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
