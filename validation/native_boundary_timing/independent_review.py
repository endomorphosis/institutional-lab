"""Reconcile the retained trace without importing native or shadow code."""

import json
from pathlib import Path

HERE = Path(__file__).parent


def review():
    report = json.loads((HERE/'report.json').read_text())
    native = json.loads((HERE.parent/'native_diversion_exit/report.json').read_text())
    one = json.loads((HERE.parent/'native_outside_signal/report.json').read_text())
    days = range(1, 8)
    calendars = {'opening': [2, 0, 0, 1, 0, 0, 0], 'next': [0, 2, 0, 1, 0, 0, 0]}
    ids = ['shadow_0', 'shadow_1', 'shadow_2']
    assert report['calendars'] == calendars and report['lags'] == [0, 1]
    assert report['thresholds'] == dict(zip(ids, range(3), strict=True))
    counts = {(view, name, lag): [0]*7
              for view in ('all', 'peers') for name in calendars for lag in (0, 1)}
    n = 0
    for state, source, first in zip(report['states'], native['states'], one['states'], strict=True):
        assert (state['seed'], state['environment']) == (source['seed'], source['environment'])
        assert (state['seed'], state['environment']) == (first['seed'], first['environment'])
        for side, ai, score in (('control', 1, 'baseline'), ('requested', 3, 'requested')):
            trace = source['conditions'][0]['arms'][ai]['ticks']
            for actual, expected in zip(state[side]['native'], trace, strict=True):
                assert actual == {k: expected[k] for k in ('t', 'flow', 'food', 'diversion', 'survivors')}
            opening = state[side]['bulletins'][0]
            assert opening['peers'] == first[score]['nonexecutive']
            assert opening['peers']+opening['executives'] == first[score]['all']
        for view in ('all', 'peers'):
            levels = []
            for a, b in zip(state['control']['bulletins'], state['requested']['bulletins'], strict=True):
                if min(a['coverage'], b['coverage']) == 0:
                    levels.append(None)
                else:
                    delta = b['peers']-a['peers']
                    levels.append(delta + (b['executives']-a['executives'] if view == 'all' else 0))
            assert levels == state['offers'][view] and len(levels) == 7
            for name, slots in calendars.items():
                for lag, contrast in enumerate(state['scenarios'][view][name]):
                    for side, direction in (('control', -1), ('requested', 1)):
                        admitted = set()
                        prior = []
                        arm = contrast[side]
                        for j, limit, row in zip(days, slots, arm['windows'], strict=True):
                            vintage = j - lag
                            value = 0 if vintage == 0 else levels[vintage-1]
                            if value is not None and side == 'control':
                                value = 0
                            assert (row['t'], row['vintage'], row['slots'], row['offer']) == (j, vintage, limit, value)
                            outside = [pid for pid in ids if pid not in admitted]
                            assert set(prior) <= set(outside)
                            order = prior + [pid for pid in outside if pid not in prior]
                            winners = []
                            pending = []
                            decisions = {}
                            for pid in order:
                                if value is None:
                                    decision = 'no_bulletin'
                                elif ids.index(pid) > value:
                                    decision = 'withdrawn_offer'
                                elif len(winners) < limit:
                                    decision = 'admitted'
                                    winners.append(pid)
                                elif j == 7:
                                    decision = 'deadline'
                                else:
                                    decision = 'waiting'
                                    pending.append(pid)
                                decisions[pid] = decision
                            assert (row['decisions'], row['admitted'], row['pending']) == (decisions, winners, pending)
                            prior = pending
                            admitted.update(winners)
                            counts[view, name, lag][j-1] += direction*len(winners)
                        assert not prior
                        assert arm['spending'] == len(admitted)
                        assert arm['inside'] == [p for p in ids if p in admitted]
                        n += 1
    assert n == 128
    for (view, name, lag), per_day in counts.items():
        assert report['summary'][view][name][lag] == dict(by_window=per_day, total_delta=sum(per_day))
    print('128 shadow runs and 112 native arm-windows independently reconciled')


if __name__ == '__main__':
    review()
