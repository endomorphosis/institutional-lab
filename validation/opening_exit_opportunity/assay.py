"""Separate phase-opening score evidence from migration requests and moves."""
from collections import Counter
from fractions import Fraction as F
import json

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states


def opening_rows(world):
    """Read frozen inputs before the engine's first migration request."""
    cache = {}
    for origin in range(len(world.groups)):
        for household in world.households(origin):
            classes = [world._migration_class(pid) for pid in household]
            for group in range(len(world.groups)):
                for category in classes:
                    if (group, category) not in cache:
                        cache[group, category] = world.migration_score(group, category)
            cost = sum(world.people[p].age >= world.config.maturity
                       for p in household) * world._movement_fee()
            threshold = F(cost, 4)
            source = [cache[origin, category] for category in classes]
            for target in range(len(world.groups)):
                if target == origin:
                    continue
                dest = [cache[target, category] for category in classes]
                margin = (None if any(s is None for s in source + dest) else
                          12 * sum(b['score'] - a['score'] for a, b in zip(source, dest))
                          - threshold)
                yield dict(tick=world.tick, household=list(household), origin=origin,
                           destination=target, margin=None if margin is None else str(margin),
                           request=None)


def classify(rows):
    if not rows:
        return 'no_other_site'
    margins = [None if r['margin'] is None else F(r['margin']) for r in rows]
    if any(m is not None and m > 0 for m in margins):
        return 'strict_advantage'
    return 'incomplete_comparisons' if None in margins else 'no_strict_advantage'


class OpportunityWorld(IntegratedSocietyWorld):
    """Instrument exactly the inherited integrated household phase."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.opportunities = []
        self.opening_adults = None

    def _migration_phase(self):
        if self.opening_adults is None:
            self.opening_adults = {p.pid: p.group for p in self.living()
                                   if p.age >= self.config.maturity}
        rows = list(opening_rows(self))
        keyed = {(tuple(r['household']), r['destination']): r for r in rows}
        start = len(self.mechanism_events)
        result = super()._migration_phase()
        for e in self.mechanism_events[start:]:
            if e['event'] not in ('migration_committed', 'migration_rejected'):
                continue
            r = keyed[tuple(e['household']), e['destination']]
            if (r['request'] is not None or e['origin'] != r['origin']
                    or e['tick'] != r['tick']):
                raise ArithmeticError('Migration journal does not match opening roster')
            r['request'] = e['reason']
        self.opportunities.extend(rows)
        return result


def summarize(rows, cohort, survivors):
    groups = {}
    for r in rows:
        groups.setdefault((r['tick'], r['household'][0]), []).append(r)
    evidence = Counter({k: 0 for k in ('strict_advantage', 'no_strict_advantage',
                                        'incomplete_comparisons', 'no_other_site')})
    request_matrix = {k: Counter() for k in ('strict_advantage', 'no_strict_advantage', 'unknown')}
    requested, positive, moved, both = set(), set(), set(), set()
    positive_without_commit = 0
    adult_phases = 0
    for (_, pid), candidates in groups.items():
        if pid not in cohort:
            continue
        adult_phases += 1
        label = classify(candidates)
        evidence[label] += 1
        had_positive = label == 'strict_advantage'
        committed = any(r['request'] == 'accepted' for r in candidates)
        if had_positive:
            positive.add(pid)
            positive_without_commit += not committed
        if committed:
            moved.add(pid)
            if had_positive:
                both.add(pid)
        for r in candidates:
            if r['request'] is not None:
                requested.add(pid)
                margin = r['margin']
                bucket = ('unknown' if margin is None else
                          'strict_advantage' if F(margin) > 0 else 'no_strict_advantage')
                request_matrix[bucket][r['request']] += 1
    return dict(opening_adults=len(cohort), opening_adults_alive_at_close=len(cohort & survivors),
                observed_adult_phases=adult_phases, phases_by_opening_evidence=dict(evidence),
                positive_adult_phases_without_commit=positive_without_commit,
                unique_adults_ever_requested=len(requested),
                unique_adults_ever_positive=len(positive), unique_adults_ever_moved=len(moved),
                unique_positive_adults_never_moved=len(positive - moved),
                unique_movers_positive_in_a_commit_phase=len(both),
                requests_by_opening_destination_evidence={
                    k: dict(sorted(v.items())) for k, v in request_matrix.items()})


def run(*, seed, environment, ticks=12, exit_enabled=True, control=False):
    if (type(seed) is not int or type(ticks) is not int or not 1 <= ticks <= 24
            or type(exit_enabled) is not bool or type(control) is not bool
            or environment not in ('abundant', 'constrained')):
        raise ValueError('Require integer seed/horizon, retained environment and boolean flags')
    cfg = IntegratedConfig(**dict(SETTINGS, environment=environment, horizon=ticks,
                                  exit_enabled=exit_enabled))
    world = OpportunityWorld(seed=seed, config=cfg, regimes=REGIMES)
    other = IntegratedSocietyWorld(seed=seed, config=cfg, regimes=REGIMES) if control else None
    for _ in range(ticks):
        world.step()
        if other is not None:
            other.step()
            if _rng_states(world) != _rng_states(other) or world.report() != other.report():
                raise ArithmeticError('Observer altered the simulation path')
    return dict(seed=seed, environment=environment, ticks=ticks, exit_enabled=exit_enabled,
                engine_report_sha256=_digest(world.report()),
                rng_sha256=_digest(_rng_states(world)),
                opening_adults=world.opening_adults, survivors={p.pid for p in world.living()},
                rows=world.opportunities)


def evaluate():
    cases = []
    for env in ('abundant', 'constrained'):
        for seed in (0, 1):
            result = run(seed=seed, environment=env, control=True)
            rows = result.pop('rows')
            cohort = set(result.pop('opening_adults'))
            survivors = result.pop('survivors')
            cases.append(dict(result, candidate_trace_sha256=_digest(rows),
                              summary=summarize(rows, cohort, survivors)))
    return dict(schema='institutional-lab/opening-exit-opportunity/v1', cases=cases,
                scope='Synthetic fixed first-phase adults. Phase-opening matched-score advantage '
                      'is not stated willingness. Requests are engine actions, not distinct people. '
                      'The observer neither changes path nor assigns counterfactual cause.')


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
