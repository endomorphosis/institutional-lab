"""Reconcile source routes, cash rows, group counters and crossing edges."""
from collections import Counter, defaultdict
import json
from pathlib import Path

HERE = Path(__file__).parent


def review():
    got = json.loads((HERE/'report.json').read_text())
    base = json.loads((HERE.parent/'native_diversion_exit/report.json').read_text())
    summary = Counter()
    for row, old in zip(got['states'], base['states'], strict=True):
        assert (row['seed'],row['environment']) == (old['seed'],old['environment'])
        for phase, ix in zip(row['arms'], (1,3), strict=True):
            pinned = old['conditions'][0]['arms'][ix]['ticks']
            for t, frozen in zip(phase, pinned, strict=True):
                assert t['t'] == frozen['t']
                summary['phase_windows'] += 1
                people = {p: (site, age, is_alive, food, parents)
                          for p, site, age, is_alive, food, parents in t['opening_people']}
                assert len(people) == len(t['opening_people'])
                assert sorted(p for p,x in people.items() if x[2]) == frozen['survivors']
                expect = defaultdict(list)
                for kid, (site, age, living, _, parents) in people.items():
                    if living and age < t['maturity']:
                        guardians = sorted(p for p in parents if people[p][2] and people[p][0] == site
                                           and people[p][1] >= t['maturity'])
                        if guardians:
                            expect[guardians[0]].append(kid)
                assignments, ins, outs = {}, Counter(), Counter()
                cost = 0
                assert [[m['origin'],m['destination'],m['household']] for m in t['moves']] == frozen['flow']
                for move in t['moves']:
                    o, d, h = (move[k] for k in ('origin','destination','household'))
                    assert o != d and all(0 <= s < 3 for s in (o,d))
                    assert h == [h[0]]+sorted(expect[h[0]])
                    assert people[h[0]][1] >= t['maturity']
                    assert all(p not in assignments and people[p][0] == o and people[p][2] for p in h)
                    assignments.update((p,d) for p in h)
                    assert h == [m[0] for m in move['members']]
                    for p, before, after, charged in move['members']:
                        assert before == people[p][3] and charged >= 0 and after >= 2
                        assert before == after+charged
                    assert move['fee'] == sum(m[3] for m in move['members'])
                    cost += move['fee']
                    ins[d] += len(h)
                    outs[o] += len(h)
                assert cost == t['sink'][1]-t['sink'][0] == frozen['food']
                for s, ((in0, out0), (in1, out1)) in enumerate(zip(*t['counters'], strict=True)):
                    assert (in1-in0,out1-out0) == (ins[s],outs[s])
                close_site = {p: assignments.get(p,r[0]) for p,r in people.items()}
                for site, pid in enumerate(t['offices'][1]):
                    if pid is not None:
                        assert people[pid][2] and close_site[pid] == site
                assert t['stable'][0] == t['stable'][1] and len(t['stable'][0]) == 64
                claims = [c for c in t['mover_claim_slots'] if close_site[c[2]] != c[0]]
                assert claims == t['crosssite_claims_of_movers']
                newly = [c for c in claims if people[c[2]][0] == c[0]]
                assert newly == t['newly_nonresident_mover_claims']
                summary['newly_nonresident_claim_slot_observations'] += len(newly)
                assert all(p in assignments for _,_,p in t['mover_claim_slots'])

                def links(edges, close):
                    def site(p):
                        return close_site[p] if close else people[p][0]
                    return sorted([list(edge) for edge in edges if all(people[p][2] for p in edge)
                                   and site(edge[0]) != site(edge[1])])

                parents = [(p,q) for p,r in people.items() for q in r[4]]
                for k, edges, dest in (('parent_links',parents,'new_crosssite_parents'),
                                       ('pair_links',t['original_pairs'],'new_crosssite_pairs')):
                    before, after = (links(edges, close) for close in (False,True))
                    assert t[k] == [before,after]
                    summary[dest] += len(set(map(tuple,after))-set(map(tuple,before)))
                summary['nonresident_mover_claim_slot_observations'] += len(claims)
                summary['migration_windows_with_office_changes'] += t['offices'][1]!=t['offices'][0]
                summary['movement_fee'] += cost
                summary['moving_windows'] += bool(t['moves'])
                summary['households'] += len(t['moves'])
                summary['person_crossings'] += len(assignments)
    assert dict(summary) == got['summary']
    print('112 phase ledgers and 504 household crossings independently reconciled')


if __name__ == '__main__':
    review()
