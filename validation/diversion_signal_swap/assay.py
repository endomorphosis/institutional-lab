"""Cross contemporaneous native stock observations with physical settlement state."""
from pathlib import Path
import json

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import OnsetWorld

SOURCE = Path(__file__).resolve().parents[1] / 'native_diversion_exit/report.json'


def pair_rows(own, other):
    def keyed(rows):
        d = {(r['tick'],r['pid']):r for r in rows}
        if len(d)!=len(rows):
            raise ArithmeticError('Duplicate observation key')
        return d

    a,b=keyed(own),keyed(other)
    if a.keys()!=b.keys():
        raise ArithmeticError('Different observation support')
    paired=[]
    for k,r in a.items():
        s=b[k]
        # Validate all fields other than the only swapped field.
        if ({n:v for n,v in r.items() if n!='stock_change'}
                != {n:v for n,v in s.items() if n!='stock_change'}):
            raise ArithmeticError('Changed non-stock attributes')
        if type(s['stock_change']) is not int or r['scope']!='decision_before_migration':
            raise ArithmeticError('Non-native decision input')
        paired.append(dict(r, stock_change=s['stock_change']))
    return paired


class Replay(OnsetWorld):
    def _migration_phase(self):
        self.native_decision = [r.copy() for r in self.observations]
        self.physical_sha = _digest(dict(accounts=self._accounts(), persons=[vars(p) for p in self.people.values()],
                                        claim_books=repr(self.claim_books), executives=self.executives,
                                        households=[self.households(i) for i in range(3)],
                                        rng=_rng_states(self), pending_removals=self.pending_removals,
                                        governance_funded=[self.governance_funded(i) for i in range(3)]))
        old = self.observations
        if self.supplied is not None:
            self.observations = pair_rows(old,self.supplied)
        self.used_sha = _digest(self.observations)
        try:
            return super()._migration_phase()
        finally:
            self.observations = old


def run(seed, env, physical, supplied=None):
    w=Replay(seed=seed,regimes=REGIMES,
             config=IntegratedConfig(**dict(SETUP,environment=env,audit_effective=False,exit_enabled=True)))
    w.requested,w.supplied = physical,supplied
    w.step()
    events=[e for e in w.mechanism_events if e['event']=='migration_committed']
    expense=sum(e['food_cost'] for e in events)
    cost=sum(e['amount'] for e in w.adapter_ledger.events if e['cause']=='migration_cost')
    diversion=sum(e['amount'] for e in w.adapter_ledger.events if e['cause']=='executive_diversion')
    if expense != cost or w.outflows['migration'] != expense or diversion!=int(physical):
        raise ArithmeticError('Invalid first stage or ledger')
    moves=[[e['origin'],e['destination'],e['household']] for e in events]
    return dict(flow=moves, expense=expense, physical_sha=w.physical_sha, used_sha=w.used_sha), w.native_decision


def evaluate():
    original = json.loads(SOURCE.read_text())
    states=[]
    for trial in original['states']:
        seed,env=trial['seed'],trial['environment']
        arms=trial['conditions'][0]['arms']
        p0_s0, s0 = run(seed,env,False)
        p1_s1, s1 = run(seed,env,True)
        for d,arm in ((p0_s0,arms[1]),(p1_s1,arms[3])):
            if (d['flow'],d['expense'])!=(arm['ticks'][0]['flow'],arm['ticks'][0]['food']):
                raise ArithmeticError('Factual movement parity failed')
        p0_s1, _ = run(seed,env,False,s1)
        p1_s0, _ = run(seed,env,True,s0)
        if (p0_s0['physical_sha']!=p0_s1['physical_sha'] or p1_s0['physical_sha']!=p1_s1['physical_sha']
                or p0_s0['used_sha']!=p1_s0['used_sha'] or p0_s1['used_sha']!=p1_s1['used_sha']):
            raise ArithmeticError('Unmatched intervention')
        delta=[dict(pid=a['pid'], site=a['group'], executive=a['executive'], claimholder=a['claimholder'], before=a['stock_change'], after=b['stock_change'])
               for a,b in zip(s0,pair_rows(s0,s1),strict=True) if a['stock_change']!=b['stock_change']]
        cells=[p0_s0,p0_s1,p1_s0,p1_s1]
        states.append(dict(seed=seed, environment=env, cells=cells, stock_delta=delta,
                           factual_routes_differ=p0_s0['flow']!=p1_s1['flow'],
                           changes_on_p0_signal=p0_s0['flow']!=p0_s1['flow'],
                           changes_on_p1_signal=p1_s0['flow']!=p1_s1['flow'],
                           changes_at_s0_physical=p0_s0['flow']!=p1_s0['flow'],
                           changes_at_s1_physical=p0_s1['flow']!=p1_s1['flow']))
    return dict(schema='institutional-lab/diversion-onset-signal-swap/v1',
                order=['p0_s0','p0_s1','p1_s0','p1_s1'], states=states)


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2,sort_keys=True))
