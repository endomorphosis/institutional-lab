"""Rebuild stock-signal results with a separate score adapter and real locations."""
from fractions import Fraction
from pathlib import Path
import json

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import OnsetWorld


def review(r):
    checked = 0
    for state in r['states']:
        delta = {p['pid']:p['after']-p['before'] for p in state['stock_delta']}
        for k in (1,2):
            physical = k==2
            expected=state['cells'][k]

            class Independent(OnsetWorld):
                def migration_score(self, site, applicant_class):
                    rows = [r for r in self.observations if r['group']==site and
                            (bool(r['claimholder']),bool(r['executive']))==applicant_class]
                    if not rows:
                        return None
                    # Original rows remain unchanged. Compute the stock contrast only
                    # when the native queue asks for a class's exact decision score.
                    n=len(rows)
                    meals=Fraction(sum(r['consumption'] for r in rows),n)
                    stock=Fraction(sum(r['stock_change']+(-1 if physical else 1)*delta.get(r['pid'],0)
                                       for r in rows),n)
                    return dict(score=meals+stock/4, consumption=meals, accumulation=stock,
                                person_ticks=n,observed_ticks=1,available_window=1)

                def _migration_phase(self):
                    before={p.pid:p.group for p in self.people.values() if p.alive}
                    real=super()._migration_phase()
                    self.transitions={p.pid:(before[p.pid],p.group) for p in self.people.values()
                                      if p.alive and before[p.pid]!=p.group}
                    self.applied=[(v['origin'],v['destination'],v['household'])
                                  for v in real if v['accepted']]
                    return real

            w=Independent(seed=state['seed'],regimes=REGIMES,
                config=IntegratedConfig(**dict(SETUP,environment=state['environment'],
                                               audit_effective=False,exit_enabled=True)))
            w.requested=physical
            w.step()
            want={pid:(origin,dest) for origin,dest,household in expected['flow'] for pid in household}
            assert w.transitions==want
            assert w.applied==[tuple(e) for e in expected['flow']]
            assert w.outflows['migration']==expected['expense']
            checked+=1
    assert checked==16
    return checked


if __name__=='__main__':
    print(f"{review(json.loads(Path(__file__).with_name('report.json').read_text()))}"
          " independent crossed-score replays verified.")
