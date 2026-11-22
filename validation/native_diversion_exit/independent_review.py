"""Verify event-coded movement against observed location changes at the native phase."""
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import json

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.settled_diversion_exit import SETUP


def check(report):
    native_settle = IntegratedSocietyWorld._tax_and_settle
    native_migrate = IntegratedSocietyWorld._migration_phase
    count = 0
    for state in report['states']:
        if state['seed'] not in (521,523):
            continue
        for condition in state['conditions']:
            for arm in condition['arms']:
                w=IntegratedSocietyWorld(seed=state['seed'],regimes=REGIMES,
                    config=IntegratedConfig(**dict(SETUP, environment=state['environment'],
                                                   audit_effective=condition['audit'],exit_enabled=arm['gate'])))
                physical = []

                def settle_once(world):
                    if world.tick == 1:
                        actor=world.executives[0]
                        assert actor==arm['actor']
                        world.set_actions([{'divert':arm['request'] and actor is not None}, {}, {}])
                        native_settle(world)
                        world.set_actions([{}, {}, {}])
                    else:
                        native_settle(world)

                def follow_locations(world):
                    at = {p.pid:p.group for p in world.people.values() if p.alive}
                    paid_before = world.outflows['migration']
                    returned = native_migrate(world)
                    transitions = {p.pid:(at[p.pid],p.group) for p in world.people.values()
                                   if p.alive and p.group!=at[p.pid]}
                    assert all(row['accepted'] == (row['reason']=='accepted') for row in returned)
                    physical.append((transitions,world.outflows['migration']-paid_before))

                with patch.object(IntegratedSocietyWorld,'_tax_and_settle',settle_once), \
                        patch.object(IntegratedSocietyWorld,'_migration_phase',follow_locations):
                    for t in arm['ticks']:
                        w.step()
                        flow, cost = physical[-1]
                        assert flow == {p:(a,b) for a,b,h in t['flow'] for p in h}
                        assert t['food']==cost
                        assert sorted(p.pid for p in w.people.values() if p.alive)==t['survivors']
                        journal = Counter()
                        for e in w.adapter_ledger.events:
                            if e['tick']==w.tick and e['source']=='bank:0':
                                journal[(e['destination'], e['cause'])]+=e['amount']
                        recipient=f"person:{arm['actor']}"
                        assert sum(n for (_,cause),n in journal.items()
                                   if cause=='executive_diversion')==t['diversion']
                        assert sum(n for (dest,_),n in journal.items() if dest==recipient)==t['receipts']
                count += 1
    assert count == 32
    return count


if __name__=='__main__':
    report=json.loads(Path(__file__).with_name('report.json').read_text())
    print(f'{check(report)} independent native-phase movement and cash replays verified.')
