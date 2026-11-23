"""Follow the original focal incumbent's food through every replay tick."""
from collections import Counter
from itertools import product
import json

from validation.native_diversion_incentives import assay as fiscal


MEASURES = ('focal_cash', 'other_adapter', 'nonjournal_nonmeal',
            'meals', 'final_food', 'alive')


def signed_entries(events, pid):
    account = f'person:{pid}'
    for e in events:
        if e['destination'] == account:
            yield e, e['amount']
        elif e['source'] == account:
            yield e, -e['amount']


def net_for(events, pid):
    return sum(amount for _, amount in signed_entries(events, pid))


def classify(e, site=0):
    if ((e['source'] == f'bank:{site}' and e['cause'] in fiscal.ACTOR_CREDITS)
            or (e['destination'] == f'bank:{site}' and e['cause'] == 'explicit_private_tax')):
        return 'focal_cash'
    return e['cause']


class Observer(fiscal.Observer):
    def step(self):
        before = {pid: (p.food, p.alive) for pid, p in self.people.items()}
        j0, o0 = len(self.adapter_ledger.events), len(self.observations)
        super().step()
        pid = self.actor
        food, started_alive = before[pid]
        person = self.people[pid]
        events = self.adapter_ledger.events
        pre = net_for(events[j0:self.pre_cursor], pid)
        post = net_for(events[self.pre_cursor:], pid)
        journal = pre + post
        focal = self.cash['selected_net'] - self.prior_focal
        measured = Counter()
        for event, amount in signed_entries(events[j0:], pid):
            measured[classify(event,self.focal_site)] += amount
        if measured.pop('focal_cash', 0) != focal or sum(measured.values()) != journal-focal:
            raise ArithmeticError('Whole-tick journal decomposition disagrees with focal observer')
        self.other_journal.update(measured)
        o = [r for r in self.observations[o0:] if r['pid'] == pid]
        meals = self._tick_actual_consumption.get(pid, 0)
        if person.food - self.pre_food != post:
            raise ArithmeticError('Unjournaled post-inherited incumbent food change')
        if started_alive:
            if len(o) != 1 or o[0]['consumption'] != meals or o[0]['stock_change'] != person.food-food:
                raise ArithmeticError('Endpoint disagrees with the native person observation')
        elif o or person.alive or meals or journal or person.food != food:
            raise ArithmeticError('Dead incumbent acquired a new observation or food flow')
        if not person.alive and person.food:
            raise ArithmeticError('Dead incumbent retains a nonzero private food stock')
        # Inherited net balance only: do not infer gross harvest, family
        # support, legacy politics or estate transfers from this difference.
        residual = self.pre_food - food - pre + meals
        row = (focal, journal-focal, residual, meals, person.food, int(person.alive))
        if self.actor_rows and self.actor_rows[-1][4] != food:
            raise ArithmeticError('Noncontiguous stock observation')
        self.actor_rows.append(row)
        self.prior_focal += focal
        if len(self.actor_rows) == 1:
            self.opening_stock = food, started_alive

    def _tax_and_settle(self):
        pid = self.executives[self.focal_site] if self.tick == 1 else self.actor
        if pid is None:
            raise ArithmeticError('Fixture requires a pre-settlement focal incumbent')
        self.pre_food = self.people[pid].food
        self.pre_cursor = len(self.adapter_ledger.events)
        return super()._tax_and_settle()


def replay(seed, env, cap, gate, protected, request):
    w = Observer(seed=seed, regimes=fiscal.REGIMES, config=fiscal.IntegratedConfig(
        **dict(fiscal.SETUP, environment=env, audit_effective=False, exit_enabled=gate,
               distribution_cash_limit=cap)))
    w.protected, w.request, w.cash = protected, request, Counter()
    w.actor_rows, w.prior_focal, w.other_journal = [], 0, Counter()
    for _ in fiscal.TICKS:
        w.step()
    rows = list(zip(*w.actor_rows, strict=True))
    totals = tuple(map(sum, rows[:4])) + tuple(r[-1] for r in rows[4:])
    if totals[4] - w.opening_stock[0] != sum(totals[:3]) - totals[3]:
        raise ArithmeticError('Run-level private stock did not telescope')
    return (w.opening, w.actor, w.opening_stock), totals, w.other_journal


def evaluate():
    design = json.loads(fiscal.DESIGN.read_text())
    cells = []
    for cap, gate, protected in product(fiscal.CAPS, design['gates'], (False, True)):
        pairs, journal = [], Counter()
        for env, seed in product(design['environments'], design['seeds']):
            no, yes = [replay(seed, env, cap, gate, protected, request)
                       for request in (False, True)]
            if no[0] != yes[0]:
                raise ArithmeticError('Actor or opening state is not matched')
            digest, pid, opening_stock = no[0]
            if not opening_stock[1]:
                raise ArithmeticError('Selected first incumbent must be alive at opening')
            delta = [b-a for a, b in zip(no[1], yes[1], strict=True)]
            journal.update(yes[2])
            journal.subtract(no[2])
            pairs.append(dict(env=env, seed=seed, pid=pid, opening=digest,
                              opening_food=opening_stock[0], no=no[1], request=yes[1], delta=delta))
        aggregate = list(map(sum, zip(*(p['delta'] for p in pairs), strict=True)))
        cells.append(dict(cap=cap, gate=gate, protected=protected, pairs=pairs, aggregate=aggregate,
                          other_adapter_delta_by_cause={k:v for k,v in journal.items() if v}))
    return dict(schema='institutional-lab/native-incumbent-stock/v1',
                columns=MEASURES, cells=cells)


def render(report):
    return fiscal.render(report)


if __name__ == '__main__':
    print(render(evaluate()))
