"""Cross-check the final-observation readout against raw premeal budgets and states."""
from fractions import Fraction
import json
from pathlib import Path
from unittest.mock import patch

from institutional_lab import settled_diversion_exit as original
from institutional_lab.integrated_society import IntegratedSocietyWorld


def check(report):
    prepare = original.prepare
    care = IntegratedSocietyWorld._dependent_care
    step = IntegratedSocietyWorld.step

    for outcome in report['conditions']:
        snapshots = []
        baseline = {}
        premeal = {}

        def capture_prepare():
            world, actor, household = prepare()
            baseline.update({p.pid:p.group for p in world.people.values() if p.alive})
            return world, actor, household

        def capture_care(world):
            care(world)
            for pid, p in world.people.items():
                if p.alive:
                    premeal[pid] = min(2, p.food)

        def capture_step(world):
            premeal.clear()
            opening = {p.pid for p in world.people.values() if p.alive}
            step(world)
            if world.__class__ is IntegratedSocietyWorld:
                for pid, meal in premeal.items():
                    assert world.people[pid].nutrition == meal
                snapshots.append((world.tick, opening, premeal.copy(),
                                  {pid:(p.alive,p.food,p.group)
                                   for pid,p in world.people.items()}))

        with patch.object(original, 'prepare', capture_prepare), \
                patch.object(IntegratedSocietyWorld, '_dependent_care', capture_care), \
                patch.object(IntegratedSocietyWorld, 'step', capture_step):
            original.evaluate(audit_effective=outcome['audit_effective'])

        assert len(snapshots) == 24 and len(baseline) == 30
        for i, arm in enumerate(outcome['arms']):
            chunk = snapshots[i*6:i*6+6]
            assert [t for t, *_ in chunk] == list(range(2,8))
            assert set(baseline) == {r['pid'] for r in arm['residents']}
            for row in arm['residents']:
                pid = row['pid']
                assert row['baseline_site'] == baseline[pid]
                assert row['meal_units'] == [meals.get(pid,0) if pid in live else None
                                             for _,live,meals,_ in chunk]
                assert row['living_openings'] == sum(pid in live for _,live,_,_ in chunk)
                alive, stock, site = chunk[-1][3][pid]
                assert (row['terminal_alive'],row['terminal_food'],row['terminal_site']) == (
                    alive, stock if alive else 0, site if alive else None)
                for d, claimed in row['value'].items():
                    # Reverse recursion is independent of the direct sum implementation.
                    value = Fraction(stock if alive else 0, 4)
                    for t, _, meals, _ in reversed(chunk):
                        value = meals.get(pid,0) + (1 if t == 7 else Fraction(d)) * value
                    assert Fraction(claimed) == value


if __name__ == '__main__':
    check(json.loads(Path(__file__).with_name('report.json').read_text()))
    print('Eight independent raw resident timelines and exact values verified.')
