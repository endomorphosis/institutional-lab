"""Test when a published native signal can meet a separate admission window."""
import json
from pathlib import Path

from institutional_lab.boundary_mobility import OUTSIDE, Person, World
from institutional_lab.boundary_waitlist import Application, Queue, advance_waitlist
from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import OnsetWorld, TICKS

SOURCE = Path(__file__).resolve().parents[1] / 'native_diversion_exit/report.json'
CALENDARS = {'opening': [2, 0, 0, 1, 0, 0, 0], 'next': [0, 2, 0, 1, 0, 0, 0]}
THRESHOLDS = {f'shadow_{i}': i for i in range(3)}


class Observer(OnsetWorld):
    def _observation_snapshot(self, start, *, final):
        rows = super()._observation_snapshot(start, final=final)
        if not final:
            if self.tick in self.bulletins:
                raise ArithmeticError('Duplicate native observation window')
            focal = [r for r in rows if r['group'] == 0]
            if (any(r['tick'] != self.tick or r['scope'] != 'decision_before_migration'
                                 for r in rows)
                    or len({r['pid'] for r in rows}) != len(rows)):
                raise ArithmeticError('Invalid native observation support')
            # Store only the two role totals, coverage and opening-cohort identity hash.
            self.bulletins[self.tick] = dict(
                peers=sum(r['stock_change'] for r in focal if not r['executive']),
                executives=sum(r['stock_change'] for r in focal if r['executive']),
                coverage=len(focal), support_sha=_digest(sorted(r['pid'] for r in focal)))
        return rows


def replay(seed, env, arm):
    w = Observer(seed=seed, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment=env, audit_effective=False, exit_enabled=True)))
    w.requested, w.bulletins = arm['request'], {}
    expected = arm['ticks']
    if [r['t'] for r in expected] != list(TICKS):
        raise ArithmeticError('Unexpected source horizon')
    native = []
    for pinned in expected:
        events, entries, spent = len(w.mechanism_events), len(w.adapter_ledger.events), w.outflows['migration']
        w.step()
        moves = [r for r in w.mechanism_events[events:] if r['event'] == 'migration_committed']
        journal = w.adapter_ledger.events[entries:]
        line = dict(t=w.tick, flow=[[r['origin'], r['destination'], r['household']] for r in moves],
                    food=sum(r['food_cost'] for r in moves),
                    diversion=sum(r['amount'] for r in journal if r['cause'] == 'executive_diversion'),
                    survivors=sorted(p.pid for p in w.people.values() if p.alive))
        if (any(pinned[key] != val for key, val in line.items())
                or w.outflows['migration'] - spent != line['food']
                or sum(r['amount'] for r in journal if r['cause'] == 'migration_cost') != line['food']):
            raise ArithmeticError('Native replay moved, charged or survived differently')
        native.append(line)
    if (w.onset_pre_sha != arm['onset_pre_sha'] or w.onset_actor != arm['actor']
            or _digest(_rng_states(w)) != arm['endpoint_rng_sha'] or sorted(w.bulletins) != list(TICKS)):
        raise ArithmeticError('Native onset, actor, observation clock or endpoint RNG differs')
    return dict(native=native, bulletins=[w.bulletins[t] for t in TICKS])


def shadow(offers, lag, appointments, *, starts=None, retain_on_missing=False):
    """Release vintage t-lag; a common zero bulletin exists before the opening."""
    if (type(lag) is not int or lag not in (0, 1) or len(offers) != len(TICKS)
            or any(o is not None and type(o) is not int for o in offers) or len(appointments) != len(TICKS)
            or any(type(n) is not int or n < 0 for n in appointments)):
        raise ValueError('Invalid bulletin clock or appointment calendar')
    if starts is None:
        starts = dict.fromkeys(THRESHOLDS, 1)
    if (set(starts) != set(THRESHOLDS)
            or any(type(t) is not int or t not in TICKS for t in starts.values())
            or type(retain_on_missing) is not bool):
        raise ValueError('Invalid application availability or outage policy')
    world = World(tuple(Person(pid, OUTSIDE, 2) for pid in THRESHOLDS))
    queue = Queue()
    windows = []
    for t, slots in zip(TICKS, appointments, strict=True):
        vintage = t-lag
        offer = offers[vintage-1] if vintage else 0
        available = tuple(p.id for p in world.people if p.site == OUTSIDE and starts[p.id] <= t)
        if offer is None:
            # Neither policy can use the appointment or accept a new filing.
            decisions = dict.fromkeys(available, 'no_bulletin')
            retained = ()
            if retain_on_missing:
                retained = tuple(a for a in queue.pending if t < a.last_window)
                decisions.update((a.person, 'priority_held' if t < a.last_window else 'deadline_no_bulletin')
                                 for a in queue.pending)
            queue = Queue(t, retained)
            windows.append(dict(t=t, vintage=vintage, offer=None, slots=slots,
                                decisions=decisions, admitted=[], pending=[a.person for a in retained]))
            continue
        pending = {a.person for a in queue.pending}
        submitted = tuple(Application(pid, 'focal', TICKS[-1], THRESHOLDS[pid])
                          for pid in available if pid not in pending)
        occupied = sum(p.site == 'focal' for p in world.people)
        world, queue, events, decisions = advance_waitlist(
            world, {'focal': occupied+slots, 'neighbor_a': 0, 'neighbor_b': 0}, queue,
            {'focal': offer, 'neighbor_a': 0, 'neighbor_b': 0}, submitted=submitted)
        windows.append(dict(t=t, vintage=vintage, offer=offer, slots=slots,
                            decisions=decisions, admitted=[e['id'] for e in events if e['result'] == 'admitted'],
                            pending=[a.person for a in queue.pending]))
    if queue.pending:
        raise ArithmeticError('Application escaped the study horizon')
    return dict(windows=windows, inside=[p.id for p in world.people if p.site == 'focal'],
                spending=world.spending)


def evaluate():
    source = json.loads(SOURCE.read_text())
    states = []
    for cell in source['states']:
        seed, env = cell['seed'], cell['environment']
        arms = cell['conditions'][0]['arms']
        if cell['conditions'][0]['audit'] or [(a['request'], a['gate']) for a in (arms[1], arms[3])] != [
                (False, True), (True, True)]:
            raise ArithmeticError('Wrong native replay arms')
        c, q = (replay(seed, env, arms[i]) for i in (1, 3))
        matched = list(zip(c['bulletins'], q['bulletins'], strict=True))
        valid = [x['coverage'] > 0 and y['coverage'] > 0 for x, y in matched]
        scores = lambda row, mode: row['peers'] + (row['executives'] if mode == 'all' else 0)
        offers = {mode: [scores(y, mode)-scores(x, mode) if ok else None
                         for (x, y), ok in zip(matched, valid, strict=True)]
                  for mode in ('all', 'peers')}
        reference = [0 if ok else None for ok in valid]
        scenarios = {mode: {label: [dict(control=shadow(reference, lag, calendar),
                                         requested=shadow(values, lag, calendar)) for lag in (0, 1)]
                            for label, calendar in CALENDARS.items()}
                     for mode, values in offers.items()}
        states.append(dict(seed=seed, environment=env, control=c, requested=q,
                           offers=offers, scenarios=scenarios))

    summary = {}
    for mode in ('all', 'peers'):
        summary[mode] = {}
        for label in CALENDARS:
            runs = [s['scenarios'][mode][label] for s in states]
            summary[mode][label] = [
                dict(total_delta=sum(len(r[lag]['requested']['inside'])-len(r[lag]['control']['inside']) for r in runs),
                     by_window=[sum(len(r[lag]['requested']['windows'][j]['admitted'])
                                    -len(r[lag]['control']['windows'][j]['admitted']) for r in runs)
                                for j in range(len(TICKS))])
                for lag in (0, 1)]
    return dict(schema='institutional-lab/native-boundary-timing/v1', calendars=CALENDARS,
                thresholds=THRESHOLDS, lags=[0, 1], summary=summary, states=states)


def render(report):
    head = json.dumps({k: v for k, v in report.items() if k != 'states'},
                      sort_keys=True, indent=2).removesuffix('\n}')
    return head+',\n  "states": [\n'+',\n'.join(
        '    '+json.dumps(r, sort_keys=True, separators=(',', ':')) for r in report['states'])+'\n  ]\n}'


if __name__ == '__main__':
    print(render(evaluate()))
