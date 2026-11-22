"""Read food budgets and terminal state rather than the assay's observation rows."""
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
import json

from institutional_lab import settled_diversion_exit as engine
from institutional_lab.integrated_society import IntegratedSocietyWorld


def check(report):
    source_step = IntegratedSocietyWorld.step
    source_care = IntegratedSocietyWorld._dependent_care
    reviewed = 0
    for opening in report['openings']:
        if opening['seed'] not in (410, 417) or opening['status'] != 'ran':
            continue
        ready = engine.prepare(seed=opening['seed'], environment=opening['environment'])
        live = {p.pid:p.group for p in ready[0].people.values() if p.alive}
        assert ready[2] == (opening['focal'],)
        for condition in opening['outcomes']:
            raw = []
            premeal = {}

            def record_care(world):
                source_care(world)
                premeal.update({pid:min(2,p.food) for pid,p in world.people.items() if p.alive})

            def record_step(world):
                premeal.clear()
                alive = {p.pid for p in world.people.values() if p.alive}
                source_step(world)
                assert all(world.people[pid].nutrition == m for pid,m in premeal.items())
                raw.append((alive, premeal.copy(),
                            {pid:(p.alive, p.food) for pid,p in world.people.items()}))

            with patch.object(IntegratedSocietyWorld,'step',record_step), \
                    patch.object(IntegratedSocietyWorld,'_dependent_care',record_care):
                records=engine._evaluate(audit_effective=condition['audit'],
                                         prepared=ready, require_first_stages=False)
            assert len(raw)==24
            person_values=[]
            for i,(arm, result) in enumerate(zip(condition['arms'],records['arms'],strict=True)):
                assert arm['diversion'] == result['onset_settlement']['source_diversion']
                assert arm['movement_food'] == result['migration_food_cost']
                assert arm['move'] == result['migration_result']['accepted']
                assert arm['before_gate'] == result['after_settlement_sha256']
                assert arm['exec_cash'] == result['total']['original_executive_source_cash']
                chunk = raw[i*6:i*6+6]
                terminal = chunk[-1][2]
                assert arm['no_survival'] == sorted(pid for pid in live if not terminal[pid][0])
                vs = {}
                for d in ('1','19/20'):
                    v = {}
                    for pid in live:
                        alive, food = terminal[pid]
                        x = Fraction(food,4) if alive else Fraction(0)
                        for j, (_,meals,_) in enumerate(reversed(chunk)):
                            x = meals.get(pid,0) + x*(Fraction(d) if j else 1)
                        v[pid] = x
                    vs[d] = v
                person_values.append(vs)
                for name, ids in (
                        ('all',set(live)), ('source',{pid for pid in live if live[pid]==0}),
                        ('focal',{opening['focal']})):
                    obs = arm['metrics'][name]
                    assert obs['n'] == len(ids)
                    assert obs['meals'] == sum(m.get(pid,0) for _,m,_ in chunk for pid in ids)
                    assert obs['full_meals'] == sum(m.get(pid,0)==2 for _,m,_ in chunk for pid in ids)
                    assert obs['survivors'] == sum(terminal[pid][0] for pid in ids)
                    assert obs['terminal_food'] == sum(terminal[pid][1] for pid in ids if terminal[pid][0])
                    assert obs['living_openings'] == sum(len(starters & ids) for starters,_,_ in chunk)
                    for d in vs:
                        assert Fraction(obs[f'value_{d}']) == sum(vs[d][pid] for pid in ids)
                reviewed += 1
            for i, pair in enumerate(condition['pairs']):
                closed, opened = person_values[i*2:i*2+2]
                for d in closed:
                    delta = [opened[d][pid] - closed[d][pid] for pid in live]
                    assert sum(delta) == Fraction(pair['value_change'][d])
                    assert pair['values'][d] == dict(
                        gain=len([v for v in delta if v>0]), tie=delta.count(0),
                        loss=len([v for v in delta if v<0]))
    assert reviewed == 32
    return reviewed


if __name__=='__main__':
    path=Path(__file__).with_name('report.json')
    print(f"{check(json.loads(path.read_text()))} independent raw panel arms verified.")
