"""Show why event counting cannot stand in for endpoint measurement."""
import json
from itertools import product

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.open_endpoint_observer import observe
from institutional_lab.settled_diversion_exit import SETUP


def outcome(environment, seed):
    w=IntegratedSocietyWorld(seed=seed,regimes=REGIMES,
        config=IntegratedConfig(**dict(SETUP,environment=environment,exit_enabled=True)))
    start={str(p.pid):str(p.group) for p in w.people.values() if p.alive}
    for _ in range(7):
        w.step()
    finish={str(p.pid):str(p.group) for p in w.people.values() if p.alive}
    projected=observe(('0','1','2'),start.items(),finish.items(),unit_kind='simulated_person')
    # Independent per-person audit: reconstruct trajectories by replaying committed
    # paths in event order and compare the terminal location while alive.
    locations=start.copy()
    visits={pid:0 for pid in start}
    events=0
    for e in w.mechanism_events:
        if e['event']!='migration_committed':
            continue
        for pid in map(str,e['household']):
            if locations[pid]!=str(e['origin']):
                raise ArithmeticError('Broken move history')
            locations[pid]=str(e['destination'])
            visits[pid]+=1
            events+=1
    if any(locations[pid]!=site for pid,site in finish.items()):
        raise ArithmeticError('Terminal location disagrees with event replay')
    endpoint_moves=sum(row['domestic_out'] for row in projected['counties'].values())
    if endpoint_moves!=sum(start[pid]!=finish[pid] for pid in finish):
        raise ArithmeticError('Endpoint observer comparison failed')
    return dict(environment=environment,seed=seed,begin=len(start),matched=len(finish),
                person_move_events=events,distinct_movers=sum(v>0 for v in visits.values()),
                matched_location_changes=endpoint_moves,
                completed_returners=sum(visits[pid]>0 and start[pid]==finish[pid] for pid in finish),
                unmatched_people_moved=sum(visits[pid]>0 for pid in start if pid not in finish))


def evaluate():
    return [outcome(env,seed) for env,seed in product(('abundant','constrained'),range(520,524))]


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2,sort_keys=True))
