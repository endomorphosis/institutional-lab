"""Independently replay identities, ranks, and slots from the retained designs."""
import json
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
IDS = ('shadow_0', 'shadow_1', 'shadow_2')


def model(vintages, lag, slots, starts, keep):
    pending = []
    admitted = set()
    ticks = []
    for i, space in enumerate(slots):
        vintage = i+1-lag
        offer = vintages[vintage-1] if vintage else 0
        available = [p for p in IDS if p not in admitted and starts[p] <= i+1]
        if offer is None:
            prior = list(pending)
            pending = prior if keep and i < 6 else []
            decisions = dict.fromkeys(available, 'no_bulletin')
            if keep:
                decisions.update({p: 'priority_held' if i < 6 else 'deadline_no_bulletin' for p in prior})
            winners = []
        else:
            candidates = pending + [p for p in available if p not in pending]
            eligible = [p for p in candidates if IDS.index(p) <= offer]
            winners = eligible[:space]
            blocked = eligible[space:]
            decisions = {p: ('admitted' if p in winners else ('deadline' if i == 6 else 'waiting')
                             if p in blocked else 'withdrawn_offer') for p in candidates}
            pending = blocked if i < 6 else []
        admitted.update(winners)
        ticks.append(dict(t=i+1, vintage=vintage, offer=offer, slots=space, decisions=decisions,
                          admitted=winners, pending=pending))
    assert not pending
    return dict(windows=ticks, inside=[p for p in IDS if p in admitted], spending=len(admitted))


def condensed(arm):
    return dict(by_window=[w['admitted'] for w in arm['windows']],
                inside=arm['inside'], spending=arm['spending'])


def review():
    data = json.loads((HERE/'report.json').read_text())
    source = json.loads((HERE.parent/'native_boundary_timing/report.json').read_text())
    assert data['rosters'] == {'simultaneous': dict.fromkeys(IDS, 1),
                               'staggered': dict(zip(IDS, (3, 1, 1), strict=True))}
    keys = list(product(('all', 'peers'), ('opening', 'next'), (0, 1),
                        ('control', 'requested'), ('simultaneous', 'staggered')))
    for record, old in zip(data['native'], source['states'], strict=True):
        assert (record['seed'], record['environment']) == (old['seed'], old['environment'])
        for o, (s, c, lag, side, roster) in zip(record['outcomes'], keys, strict=True):
            assert (o['signal'], o['calendar'], o['lag'], o['arm'], o['roster']) == (s, c, lag, side, roster)
            values = old['offers'][s]
            if side == 'control':
                values = [None if x is None else 0 for x in values]
            if None in values:
                assert all(v is None for v in values[values.index(None):])
            for p, keep in (('reset', False), ('retain', True)):
                w = model(values, lag, source['calendars'][c], data['rosters'][roster], keep)
                assert o[p] == condensed(w)
            assert o['retain'] == o['reset']

    keys = product((False, True), (False, True), (1, 2), ('simultaneous', 'staggered'))
    changes = []
    for f, (outage, sustained, permits, roster) in zip(data['fixture'], keys, strict=True):
        assert set(f) == {'outage', 'sustained', 'recovery_slots', 'roster', 'offers', 'slots', 'reset', 'retain'}
        assert (f['outage'], f['sustained'], f['recovery_slots'], f['roster']) == (outage, sustained, permits, roster)
        assert f['offers'] == [1, None if outage else 1, 1, int(sustained), 0, 0, 0]
        assert f['slots'] == [0, 0, permits, 1, 0, 0, 0]
        for p, keep in (('reset', False), ('retain', True)):
            assert f[p] == model(f['offers'], 0, f['slots'], data['rosters'][roster], keep)
        if f['retain']['inside'] != f['reset']['inside']:
            changes.append((outage, sustained, permits, roster))
            assert f['retain']['inside'] == ['shadow_0', 'shadow_1']
            assert f['reset']['inside'] == ['shadow_0']
    assert changes == [(True, False, 1, 'staggered')]
    assert data['summary'] == {
        'native': dict(contrasts=256, terminal_identity_changes=0, terminal_count_changes=0),
        'fixture': dict(contrasts=16, terminal_identity_changes=1, terminal_count_changes=1),
    }
    print('256 native-input contrasts and 16 recovery fixtures independently reconciled')


if __name__ == '__main__':
    review()
