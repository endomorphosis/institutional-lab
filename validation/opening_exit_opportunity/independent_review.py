"""Independent score/roster reconstruction from the plain engine's phase inputs."""
from collections import defaultdict
from fractions import Fraction
from itertools import product

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from .assay import run, summarize


def review(*, seed, environment, ticks=12, exit_enabled=True):
    world = IntegratedSocietyWorld(seed=seed, config=IntegratedConfig(
        **dict(SETTINGS, horizon=ticks, exit_enabled=exit_enabled, environment=environment)),
        regimes=REGIMES)
    original = world._migration_phase
    expected = {}

    def capture():
        # No observer methods, household helper, class helper, or score helper.
        living = {p.pid: p for p in world.people.values() if p.alive}
        adults = {pid: p.group for pid, p in living.items() if p.age >= world.config.maturity}
        households = {pid: [pid] for pid in adults}
        for pid, person in sorted(living.items()):
            if pid in adults:
                continue
            parents = [p for p in person.parents if p in adults and adults[p] == person.group]
            if parents:
                households[min(parents)].append(pid)
        owners = {slot.beneficiary for book in world.claim_books for slot in book.slots}
        officers = {s['controller'] for s in world.societies}
        bins = defaultdict(list)
        for row in world.observations:
            if world.tick - 11 <= row['tick'] <= world.tick:
                key = row['group'], bool(row['claimholder']), bool(row['executive'])
                bins[key].append(4 * row['consumption'] + row['stock_change'])
        for (guardian, ids), dest in product(households.items(), range(len(world.groups))):
            origin = adults[guardian]
            if origin == dest:
                continue
            bins_by_person = [(bins[origin, p in owners, p in officers],
                               bins[dest, p in owners, p in officers]) for p in ids]
            if all(x and y for x, y in bins_by_person):
                margin = sum(3 * (Fraction(sum(y), len(y)) - Fraction(sum(x), len(x)))
                             for x, y in bins_by_person) - Fraction(world.config.movement_fee_per_adult, 4)
            else:
                margin = None
            expected[world.tick, tuple(ids), origin, dest] = [margin, None]
        return original()

    world._migration_phase = capture
    for _ in range(ticks):
        world.step()
    for e in world.mechanism_events:
        if e['event'] in ('migration_rejected', 'migration_committed'):
            key = e['tick'], tuple(e['household']), e['origin'], e['destination']
            if expected[key][1] is not None:
                raise ArithmeticError('Unexpected duplicate migration request')
            expected[key][1] = e['reason']

    result = run(seed=seed, environment=environment, ticks=ticks, exit_enabled=exit_enabled)
    observed = {(r['tick'], tuple(r['household']), r['origin'], r['destination']):
                [None if r['margin'] is None else Fraction(r['margin']), r['request']]
                for r in result['rows']}
    if expected != observed or len(observed) != len(result['rows']):
        raise ArithmeticError('Independent phase reconstruction differs')
    cohort = {ids[0] for t, ids, _, _ in expected if t == 1}
    if cohort != set(result['opening_adults']):
        raise ArithmeticError('Opening adult cohort differs')
    pos_phases = {(t, ids[0]) for (t, ids, _, _), (m, _) in expected.items()
                  if ids[0] in cohort and m is not None and m > 0}
    commit_phases = {(t, ids[0]) for (t, ids, _, _), (_, r) in expected.items()
                     if ids[0] in cohort and r == 'accepted'}
    movers = {p for _, p in commit_phases}
    unique_unmoved = {p for _, p in pos_phases} - movers
    summary = summarize(result['rows'], cohort, result['survivors'])
    if (len(pos_phases - commit_phases) != summary['positive_adult_phases_without_commit']
            or len(unique_unmoved) != summary['unique_positive_adults_never_moved']
            or len(movers) != summary['unique_adults_ever_moved']):
        raise ArithmeticError('Independent distinct-ID aggregation differs')
    return len(expected)


if __name__ == '__main__':
    print(sum(review(seed=s, environment=e) for e in ('abundant', 'constrained') for s in (0, 1)),
          'opening candidate records independently reproduced')
