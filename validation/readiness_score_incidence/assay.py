"""Join the reviewed readiness factorial to common pre-intervention score strata."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.migration_readiness_factorial import ARMS, compact
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest

from validation.opening_exit_opportunity.assay import classify, opening_rows


ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / 'validation/migration_readiness_factorial/report.json'
STRATA = ('strict_advantage', 'no_strict_advantage', 'incomplete_comparisons')
OUTCOMES = ('stay_both', 'added', 'lost', 'rerouted', 'same_move')


def score_index(rows):
    by_household = defaultdict(list)
    destinations = {}
    for r in rows:
        key = tuple(r['household']), r['origin']
        by_household[key].append(r)
        dest = key, r['destination']
        if dest in destinations:
            raise ArithmeticError('Duplicate opening candidate')
        m = r['margin']
        destinations[dest] = ('missing' if m is None else
                              'positive' if Fraction(m) > 0 else 'nonpositive')
    return {key: classify(rs) for key, rs in by_household.items()}, destinations


def move_index(outcome, known):
    moves = {}
    for e in outcome['moves']:
        key = tuple(e['household']), e['origin']
        dest = e['destination']
        if key in moves or (key, dest) not in known:
            raise ArithmeticError('Duplicate or out-of-roster commitment')
        moves[key] = dest
    return moves


def incidence(strata, routes, baseline, treated):
    """One mutually exclusive outcome per opening household, counted once."""
    transitions = {s: Counter({x: 0 for x in OUTCOMES}) for s in STRATA}
    selected = {x: Counter() for x in ('added', 'lost', 'rerouted_to')}
    for key, label in strata.items():
        before, after = baseline.get(key), treated.get(key)
        if before is None and after is None:
            status = 'stay_both'
        elif before is None:
            status = 'added'
            selected['added'][routes[key, after]] += 1
        elif after is None:
            status = 'lost'
            selected['lost'][routes[key, before]] += 1
        elif before != after:
            status = 'rerouted'
            selected['rerouted_to'][routes[key, after]] += 1
        else:
            status = 'same_move'
        transitions[label][status] += 1
    if (sum(t['added'] - t['lost'] for t in transitions.values()) != len(treated) - len(baseline)
            or sum(sum(t.values()) for t in transitions.values()) != len(strata)):
        raise ArithmeticError('Invalid incidence reconciliation')
    return transitions, selected


class OpeningJoinWorld(IntegratedSocietyWorld):
    """Replay the unmodified baseline and validate the source join at every phase."""
    def __init__(self, *args, reference, **kwargs):
        super().__init__(*args, **kwargs)
        self.reference_phases = reference
        self.score_phases = []

    def _migration_phase(self):
        strata, routes = score_index(opening_rows(self))
        p = self.reference_phases[self.tick - 1]
        if p['tick'] != self.tick or tuple(tuple(a['toggles']) for a in p['arms']) != ARMS:
            raise ArithmeticError('Readiness reference phase is misaligned')
        start = len(self.mechanism_events)
        result = super()._migration_phase()
        if compact(self, start) != p['arms'][0]['outcome']:
            raise ArithmeticError('Archived baseline phase does not match live replay')
        baseline = move_index(p['arms'][0]['outcome'], routes)
        arms = []
        for a in p['arms']:
            treated = move_index(a['outcome'], routes)
            arms.append(incidence(strata, routes, baseline, treated))
        self.score_phases.append(arms)
        return result


def summarize_phases(phases):
    results = []
    for i, toggles in enumerate(ARMS):
        transitions = {s: Counter({x: 0 for x in OUTCOMES}) for s in STRATA}
        route_counts = {x: Counter({k: 0 for k in ('positive', 'nonpositive', 'missing')})
                        for x in ('added', 'lost', 'rerouted_to')}
        for p in phases:
            by_stratum, by_route = p[i]
            for s in STRATA:
                transitions[s].update(by_stratum[s])
            for attr in route_counts:
                route_counts[attr].update(by_route[attr])
        results.append(dict(toggles=list(toggles),
                            by_opening_score={s: dict(t) for s, t in transitions.items()},
                            selected_destination_evidence={s: dict(t) for s, t in route_counts.items()}))
    return results


def evaluate():
    ref = json.loads(REFERENCE.read_text())
    if (ref['schema'] != 'institutional-lab/migration-readiness-factorial/v1'
            or ref['settings'] != SETTINGS or ref['regimes'] != list(REGIMES) or ref['ticks'] != 12):
        raise ArithmeticError('Unexpected readiness reference schema or design')
    design = [(s, e) for e in ('abundant', 'constrained') for s in (0, 1)]
    if [(c['seed'], c['environment']) for c in ref['cases']] != design:
        raise ArithmeticError('Unexpected readiness case order')
    phases = []
    for case in ref['cases']:
        world = OpeningJoinWorld(seed=case['seed'], reference=case['phases'],
                                 config=IntegratedConfig(**dict(SETTINGS, horizon=12,
                                 environment=case['environment'], exit_enabled=True)), regimes=REGIMES)
        for _ in range(12):
            world.step()
        if _digest(world.observations) != case['baseline_observation_sha256']:
            raise ArithmeticError('Archived baseline observations do not match live replay')
        phases.extend(world.score_phases)
    return dict(schema='institutional-lab/readiness-score-incidence/v1', phase_count=len(phases),
                toggle_order=['capacity', 'public', 'private'],
                reference_sha256=_digest(ref), arms=summarize_phases(phases),
                scope='Frozen pre-intervention household-phase strata on 48 baseline openings; '
                      'branches terminate after one phase. Added, lost and rerouted are gross '
                      'household-phase outcomes, not distinct people. Not observed willingness, '
                      'a financed policy, an enduring effect or an empirical estimate.')


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
