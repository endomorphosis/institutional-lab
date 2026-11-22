"""Positive extraction first stages with native, observation-driven migration."""
from collections import Counter
from itertools import product
from pathlib import Path
import json

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP

DESIGN = Path(__file__).with_name('design.json')
CELLS = [(False,False),(False,True),(True,False),(True,True)]
TICKS = range(1,8)


class OnsetWorld(IntegratedSocietyWorld):
    def _tax_and_settle(self):
        if self.tick != 1:
            return super()._tax_and_settle()
        self.onset_actor = self.executives[0]
        quiet = self.mechanism_actions
        self.onset_pre_sha = _digest(dict(
            persons=[vars(p) for p in self.people.values()], claims=repr(self.claim_books),
            cash=self._accounts(), rng=_rng_states(self), executives=self.executives,
            events=self.mechanism_events, observations=self.observations))
        try:
            self.set_actions([{'divert':self.requested and self.onset_actor is not None,
                               'divert_actor':self.onset_actor},{},{}])
            return super()._tax_and_settle()
        finally:
            self.mechanism_actions = quiet


def opening(seed, environment, audit, request, gate):
    config = IntegratedConfig(**dict(SETUP,environment=environment,audit_effective=audit,
                                    exit_enabled=gate))
    w = OnsetWorld(seed=seed, config=config, regimes=REGIMES)
    w.requested = request
    fixed = {p.pid for p in w.people.values() if p.alive}
    by_tick = []
    for t in TICKS:
        mark = len(w.mechanism_events)
        mark_journal = len(w.adapter_ledger.events)
        mark_obs = len(w.observations)
        before = w.outflows['migration']
        w.step()
        events = w.mechanism_events[mark:]
        journal = w.adapter_ledger.events[mark_journal:]
        rows = w.observations[mark_obs:]
        if (any(r['tick']!=t or r['scope']!='final_after_migration' or r['pid'] not in fixed for r in rows)
                or len({r['pid'] for r in rows})!=len(rows)):
            raise ArithmeticError('Not a native fixed-cohort observation')
        moved = [e for e in events if e['event']=='migration_committed']
        cost = sum(e['food_cost'] for e in moved)
        if (w.outflows['migration']-before!=cost
                or cost!=sum(r['amount'] for r in journal if r['cause']=='migration_cost')):
            raise ArithmeticError('Native movement accounting mismatch')
        flow = [[e['origin'],e['destination'],e['household']] for e in moved]
        ids = [pid for _,_,h in flow for pid in h]
        if len(set(ids))!=len(ids) or any(w.people[p].group!=b for _,b,h in flow for p in h):
            raise ArithmeticError('Invalid one-phase movement')
        source_receipts = [r for r in journal if r['source']=='bank:0']
        diversion = sum(r['amount'] for r in source_receipts if r['cause']=='executive_diversion')
        if diversion not in (0,int(request and t==1)):
            raise ArithmeticError('Unassigned diversion')
        actor = w.onset_actor
        by_tick.append(dict(t=t, flow=flow, food=cost, diversion=diversion,
                            receipts=sum(r['amount'] for r in source_receipts
                                         if r['destination']==f'person:{actor}'),
                            applications=dict(Counter(e['reason'] for e in events
                                if e['event'] in ('migration_no_application','migration_rejected'))),
                            audit_removed=[e['pid'] for e in events
                                if e['event']=='audit_removal' and e['group']==0],
                            meals=sum(r['consumption'] for r in rows),
                            survivors=sorted(p for p in fixed if w.people[p].alive)))
    return dict(request=request, gate=gate, actor=w.onset_actor, onset_pre_sha=w.onset_pre_sha,
                endpoint_rng_sha=_digest(_rng_states(w)), ticks=by_tick)


def compare(control, requested):
    def ids(r, select):
        return {pid for a,b,h in r['flow'] if select(a,b) for pid in h}
    def count(r, select):
        return sum(len(h) for a,b,h in r['flow'] if select(a,b))
    out, incoming = (lambda a,b:a==0),(lambda a,b:b==0)
    return [dict(
        t=b['t'],
        out_delta=count(b,out)-count(a,out), in_delta=count(b,incoming)-count(a,incoming),
        source_exit_only_request=sorted(ids(b,out)-ids(a,out)),
        source_exit_only_control=sorted(ids(a,out)-ids(b,out)),
        meal_delta=b['meals']-a['meals'],
        survival_delta=len(b['survivors'])-len(a['survivors']),
        receipt_delta=b['receipts']-a['receipts'])
        for a,b in zip(control['ticks'],requested['ticks'],strict=True)]


def evaluate():
    design=json.loads(DESIGN.read_text())
    if design['ticks']!=list(TICKS) or design['focal_site']!=0 or design['audits']!=[False,True] or [
            tuple(x) for x in design['request_and_exit_cells']]!=CELLS:
        raise ArithmeticError('Frozen settings mismatch')
    states = []
    for env, seed in product(design['environments'],design['seeds']):
        conditions = []
        for audit in design['audits']:
            arms = [opening(seed,env,audit,request,gate) for request,gate in CELLS]
            if len({a['onset_pre_sha'] for a in arms}) != 1:
                raise ArithmeticError('Unmatched onset')
            if any(t['flow'] for i in (0,2) for t in arms[i]['ticks']):
                raise ArithmeticError('Closed exit saw moves')
            conditions.append(dict(audit=audit,arms=arms,
                                   open_request_contrast=compare(arms[1],arms[3]),
                                   closed_request_contrast=compare(arms[0],arms[2])))
        off,on=conditions
        if off['arms'][:2]!=on['arms'][:2]:
            raise ArithmeticError('Audit negative control changed behavior')
        for i in (2,3):
            l,r=off['arms'][i],on['arms'][i]
            if l['onset_pre_sha']!=r['onset_pre_sha'] or l['ticks'][0]!=r['ticks'][0]:
                raise ArithmeticError('Audit affected the initial response before removal')
        states.append(dict(environment=env,seed=seed,conditions=conditions))
    return dict(schema='institutional-lab/native-diversion-exit/v1',states=states)


def render(r):
    return '{"schema":'+json.dumps(r['schema'])+',"states":[\n'+',\n'.join(
        json.dumps(s,sort_keys=True,separators=(',',':')) for s in r['states'])+'\n]}'


if __name__=='__main__':
    print(render(evaluate()))
