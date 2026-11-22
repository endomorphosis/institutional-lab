"""Read-only, phase-scoped native migration ledger replay."""
from collections import Counter
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from institutional_lab.settled_diversion_exit import SETUP
from validation.native_diversion_exit.assay import OnsetWorld, TICKS

SOURCE = Path(__file__).resolve().parents[1]/'native_diversion_exit/report.json'


def snapshot(w):
    if any(p.society != w.groups[p.group]['society'] for p in w.people.values() if p.alive):
        raise ArithmeticError('Living identity has mismatched group and society')
    stable = {
        'people_except_residence_and_food': [(p.pid, {k: v for k, v in vars(p).items()
                                               if k not in ('group', 'society', 'food')})
                                              for p in w.people.values()],
        'bonds': sorted(w.pairs),
        'claim_books': [[b.group, [[s.slot_id, str(s.fraction), s.founder, s.beneficiary, s.succession_anchor]
                                     for s in b.slots]] for b in w.claim_books],
        'localized_accounts': sorted((k, v) for k, v in w._accounts().items()
                                     if not k.startswith('person:') and k != 'sink:migration'),
        'sites': w.groups,
    }
    # Hash immediately; no live structures are retained.
    return dict(stable={k: _digest(v) for k, v in stable.items()},
                people={p.pid: (p.group, p.age, p.alive, p.food, tuple(p.parents))
                        for p in w.people.values()},
                bonds=stable['bonds'], claims=stable['claim_books'],
                offices=list(w.executives), sink=w.outflows['migration'],
                counts=[(s['migration_in'], s['migration_out']) for s in w.societies])


def crossing_edges(edges, presence):
    return sorted([list(edge) for edge in edges
                   if all(i in presence and presence[i][2] for i in edge)
                   and presence[edge[0]][0] != presence[edge[1]][0]])


class Observer(OnsetWorld):
    def _migration_phase(self):
        before = snapshot(self)
        households = {tuple(h): site for site in range(len(self.groups)) for h in self.households(site)}
        e0, j0 = len(self.mechanism_events), len(self.adapter_ledger.events)
        result = super()._migration_phase()
        after = snapshot(self)
        if before['stable'] != after['stable']:
            raise ArithmeticError('Migration rewrote claims, relations, accounts, or sites')
        original, finish = before['people'], after['people']
        routes, pay, moved, rows = Counter(), Counter(), {}, []
        for m in self.mechanism_events[e0:]:
            if m['event'] != 'migration_committed':
                continue
            a, b, h = m['origin'], m['destination'], m['household']
            if a == b or tuple(h) not in households or households[tuple(h)] != a or set(h) & moved.keys():
                raise ArithmeticError('Invalid or repeated household crossing')
            routes[a, b] += len(h)
            moved.update((p, b) for p in h)
            charges = dict(m['payment_sources'])
            if set(charges)-set(h) or len(charges) != len(m['payment_sources']) or m['public_resources_moved'] != 0:
                raise ArithmeticError('Invalid fee member or public asset transfer')
            fee = sum(charges.values())
            if (fee != m['food_cost'] or fee != sum(original[p][1] >= self.config.maturity for p in h)
                    * self.config.movement_fee_per_adult):
                raise ArithmeticError('Wrong charge total')
            pay.update(charges)
            rows.append(dict(origin=a, destination=b, household=h, fee=fee,
                             members=[[pid, original[pid][3], finish[pid][3], charges.get(pid, 0)]
                                      for pid in h]))
        journal = self.adapter_ledger.events[j0:]
        expected = Counter((f'person:{pid}', 'sink:migration', n)
                           for pid, n in pay.items() if n)
        if (any(j['cause'] != 'migration_cost' for j in journal)
                or Counter((j['source'], j['destination'], j['amount']) for j in journal) != expected
                or after['sink']-before['sink'] != sum(pay.values())):
            raise ArithmeticError('Migration sink and journal do not match paid food')
        if original.keys() != finish.keys() or any(
            finish[p] != (moved.get(p, a), age, alive, food-pay[p], parents)
            for p, (a, age, alive, food, parents) in original.items()
        ):
            raise ArithmeticError('Wrong phase person transition')
        for site, (i, o) in enumerate(before['counts']):
            if after['counts'][site] != (i+sum(n for (_, b), n in routes.items() if b == site),
                                          o+sum(n for (a, _), n in routes.items() if a == site)):
                raise ArithmeticError('Wrong native administrative migration count')
        for site, pid in enumerate(after['offices']):
            if pid is not None and (not finish[pid][2] or finish[pid][0] != site):
                raise ArithmeticError('Office follows a nonresident')
        if moved and any(self.people[p].society != self.people[q].society
                         for p, contacts in self.political_contacts.items() for q in contacts):
            raise ArithmeticError('Cross-site political cache after migration')
        parents = [(pid, parent) for pid, p in original.items() for parent in p[4]]
        detached_claims = [[g, slot, beneficiary] for g, slots in before['claims']
                           for slot, _, _, beneficiary, _ in slots
                           if beneficiary in moved and moved[beneficiary] != g]
        newly = [[g, slot, pid] for g, slot, pid in detached_claims if original[pid][0] == g]
        if not moved and before['offices'] != after['offices']:
            raise ArithmeticError('No-household phase unexpectedly changes office')
        self.ledger_windows.append(dict(t=self.tick, moves=rows, sink=[before['sink'], after['sink']],
             counters=[before['counts'], after['counts']], offices=[before['offices'], after['offices']],
             stable=[_digest(s['stable']) for s in (before, after)],
             original_pairs=before['bonds'], crosssite_claims_of_movers=detached_claims,
             newly_nonresident_mover_claims=newly,
             mover_claim_slots=[[g, slot, beneficiary] for g, slots in before['claims']
                                for slot, _, _, beneficiary, _ in slots if beneficiary in moved],
             parent_links=[crossing_edges(parents, s) for s in (original, finish)],
             pair_links=[crossing_edges(before['bonds'], s) for s in (original, finish)],
             maturity=self.config.maturity,
             opening_people=[[pid, *info] for pid, info in sorted(original.items())]))
        return result


def replay(seed, env, arm):
    w = Observer(seed=seed, regimes=REGIMES, config=IntegratedConfig(
        **dict(SETUP, environment=env, audit_effective=False, exit_enabled=True)))
    w.ledger_windows, w.requested = [], arm['request']
    for p in arm['ticks']:
        w.step()
        t = w.ledger_windows[-1]
        if dict(t=t['t'], flow=[[m['origin'], m['destination'], m['household']] for m in t['moves']],
                food=t['sink'][1]-t['sink'][0],
                survivors=sorted(r.pid for r in w.people.values() if r.alive)) != {
                    k: p[k] for k in ('t', 'flow', 'food', 'survivors')}:
            raise ArithmeticError('Source time, flow, cost or survivor mismatch')
    if ([t['t'] for t in w.ledger_windows] != list(TICKS) or w.onset_pre_sha != arm['onset_pre_sha']
        or w.onset_actor != arm['actor'] or _digest(_rng_states(w)) != arm['endpoint_rng_sha']):
        raise ArithmeticError('Source trajectory mismatch')
    return w.ledger_windows


def evaluate():
    source = json.loads(SOURCE.read_text())
    states = []
    for s in source['states']:
        arms = s['conditions'][0]['arms']
        states.append(dict(seed=s['seed'], environment=s['environment'],
                           arms=[replay(s['seed'], s['environment'], arms[i]) for i in (1, 3)]))
    ticks = [t for s in states for arm in s['arms'] for t in arm]
    moves = [m for t in ticks for m in t['moves']]
    summary = dict(phase_windows=len(ticks), moving_windows=sum(bool(t['moves']) for t in ticks),
                   households=len(moves), person_crossings=sum(len(m['household']) for m in moves),
                   movement_fee=sum(m['fee'] for m in moves),
                   new_crosssite_parents=sum(len({tuple(p) for p in t['parent_links'][1]}
                                                 -{tuple(p) for p in t['parent_links'][0]}) for t in ticks),
                   new_crosssite_pairs=sum(len({tuple(p) for p in t['pair_links'][1]}
                                               -{tuple(p) for p in t['pair_links'][0]}) for t in ticks),
                   migration_windows_with_office_changes=sum(a != b for a, b in (t['offices'] for t in ticks)),
                   nonresident_mover_claim_slot_observations=sum(len(t['crosssite_claims_of_movers']) for t in ticks),
                   newly_nonresident_claim_slot_observations=sum(len(t['newly_nonresident_mover_claims']) for t in ticks))
    return dict(schema='institutional-lab/native-route-ledger/v1', states=states, summary=summary)


def render(data):
    return ('{"schema":'+json.dumps(data['schema'])+',"summary":'+json.dumps(data['summary'], sort_keys=True)
            +',"states":[\n'+',\n'.join(json.dumps(s, sort_keys=True, separators=(',', ':'))
                                         for s in data['states'])+'\n]}')


if __name__ == '__main__':
    print(render(evaluate()))
