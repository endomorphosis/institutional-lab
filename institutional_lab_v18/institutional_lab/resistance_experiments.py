"""Predeclared, matched-seed internal-resistance mechanism pilot.

This is a bounded synthetic study, not a test of genetic political ideology,
an equilibrium calculation, or an empirical ranking of governments.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from .coevolution_experiments import (
    _complete_mean, _numeric, _world_metrics, institution_summary,
    paired_statistics, summarize_blocks as _summarize_blocks,
)
from .conflict_experiments import _integer, regime_rotations
from .multilevel import ECOLOGIES, REGIMES

SCHEMA = 'institutional-lab/resistance-experiments/v1'
FREEZE_SCHEMA = 'institutional-lab/resistance-design-freeze/v1'
PANELS = ('extraction', 'collective_action', 'institutions')
DEFAULT_SEEDS = 8
DEFAULT_HORIZON = 60
PRIMARY_METRICS = (
    'population_time_per_founder', 'extinct_by_horizon',
    'nutrition_fraction', 'final_private_food_bottom_quintile_mean',
    'resistance.extracted_food', 'resistance.grievance_exposure',
    'resistance.participants', 'resistance.failed_replacements',
    'resistance.successful_replacements',
)
HYPOTHESES = (
    'Extraction and favoritism have separately identified effects and an interaction; realized transfers and grievance, not only configured caps, test activation.',
    'Cross-group coordination and paid security capacity have separate effects and an interaction; collective action need not be monotone because participation is individually costly and pivotal.',
    'Cheap, costly and blocked exit may change welfare, grievance and mobilization differently; no regime-specific bonus or expected political winner is imposed.',
    'Disabled resistance, disabled horizontal political-norm learning and disabled inherited genetic expression are separate controls; no political ideology is genetically encoded.',
    'Successful replacement, leader turnover, constitutional change and post-replacement welfare are different outcomes; no replacement is not proof of consent or stability.',
    'A zero constitutional-voice-preference control removes the stipulated preference for broad franchise without removing expressive resistance; constitutional destinations are not evidence independent of those preferences.',
)


def scenarios(panel):
    if panel == 'extraction':
        return tuple((f'extraction_{extraction}_favoritism_{favoritism}',
                      dict(extraction_cap=cap, extraction_favoritism=bias))
                     for extraction, cap in (('off', 0), ('on', 2))
                     for favoritism, bias in (('off', 0.), ('on', .75)))
    if panel == 'collective_action':
        return tuple((f'coordination_{coordination}_security_{security}',
                      dict(resistance_cross_group=cross, security_capacity=capacity))
                     for coordination, cross in (('local', 0.), ('bridged', 1.))
                     for security, capacity in (('off', 0), ('on', 3)))
    if panel == 'institutions':
        return (
            ('reference', {}),
            ('cheap_exit', dict(exit_probability=.1, exit_cost=0)),
            ('costly_exit', dict(exit_probability=.1, exit_cost=4)),
            ('resistance_disabled', dict(resistance_enabled=False)),
            ('political_social_learning_off', dict(resistance_social_learning=0.)),
            ('zero_voice_preference', dict(constitutional_voice_weight=0.)),
            ('genetic_expression_off', dict(genetic_strength=0., trait_genetic_weight=0.)),
        )
    raise ValueError('unknown resistance experiment panel')


def design(panel='extraction'):
    return [dict(condition_id=f'{environment}/{name}', environment=environment,
                 scenario=name, overrides=dict(overrides), matching_family='common')
            for environment in ECOLOGIES for name, overrides in scenarios(panel)]


def configuration(cell, horizon):
    from .resistance import ResistanceConfig
    return ResistanceConfig(**(dict(environment=cell['environment'], horizon=horizon,
        trace=True, defection_temptation=5, exit_probability=0.,
        institutional_learning=0., institutional_mutation=0.) | cell['overrides']))


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def source_provenance():
    root = Path(__file__).resolve().parents[1]
    names = (
        'institutional_lab/resistance.py', 'institutional_lab/coevolution.py',
        'institutional_lab/strategic.py', 'institutional_lab/conflict.py',
        'institutional_lab/multilevel.py', 'institutional_lab/resistance_experiments.py',
        'institutional_lab/coevolution_experiments.py',
        'institutional_lab/strategic_experiments.py',
        'institutional_lab/conflict_experiments.py',
        'institutional_lab/stress_experiments.py', 'docs/RESISTANCE_EXPERIMENTS.md',
    )
    files = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}
    return dict(files_sha256=files, combined_sha256=_digest(files))


def contrasts(panel):
    """Linear contrasts; factorial interactions are differences-in-differences."""
    if panel == 'extraction':
        a, b, c, d = [name for name, _ in scenarios(panel)]
        return (
            ('extraction_main', {a: -.5, b: -.5, c: .5, d: .5}),
            ('favoritism_main', {a: -.5, b: .5, c: -.5, d: .5}),
            ('extraction_x_favoritism', {a: 1., b: -1., c: -1., d: 1.}),
            ('extraction_when_favoritism_off', {c: 1., a: -1.}),
            ('extraction_when_favoritism_on', {d: 1., b: -1.}),
            ('favoritism_when_extraction_on', {d: 1., c: -1.}),
        )
    if panel == 'collective_action':
        a, b, c, d = [name for name, _ in scenarios(panel)]
        return (
            ('cross_group_coordination_main', {a: -.5, b: -.5, c: .5, d: .5}),
            ('security_capacity_main', {a: -.5, b: .5, c: -.5, d: .5}),
            ('coordination_x_security', {a: 1., b: -1., c: -1., d: 1.}),
            ('coordination_without_security', {c: 1., a: -1.}),
            ('coordination_with_security', {d: 1., b: -1.}),
        )
    if panel == 'institutions':
        return tuple((name + '_minus_' + baseline, {name: 1., baseline: -1.})
            for name, baseline in (('cheap_exit', 'reference'), ('costly_exit', 'cheap_exit'),
                                  ('resistance_disabled', 'reference'),
                                  ('political_social_learning_off', 'reference'),
                                  ('zero_voice_preference', 'reference'),
                                  ('genetic_expression_off', 'reference')))
    raise ValueError('unknown resistance experiment panel')


def summarize_blocks(runs, cells, rotations=3):
    summary = _summarize_blocks(runs, cells, rotations)
    hashes = defaultdict(set)
    environments = {cell['condition_id']: cell['environment'] for cell in cells}
    for row in runs:
        value = row.get('initial_political_hash')
        if not isinstance(value, str) or not value:
            raise ValueError('missing initial political-state matching hash')
        hashes[(environments[row['condition_id']], row['seed'])].add(value)
    if any(len(values) != 1 for values in hashes.values()):
        raise ValueError('initial political states must match before interventions')
    return summary


def planned_comparisons(blocks, panel):
    index = {(block['condition_id'], block['seed']): block['metrics'] for block in blocks}
    seeds = sorted({block['seed'] for block in blocks})
    metrics = sorted({key for block in blocks for key in block['metrics']})
    rows = []
    for environment in ECOLOGIES:
        for name, weights in contrasts(panel):
            for metric in metrics:
                values = []
                for seed in seeds:
                    terms = [(weight, index[(environment + '/' + scenario, seed)].get(metric))
                             for scenario, weight in weights.items()]
                    values.append(sum(w * value for w, value in terms)
                                  if all(_numeric(value) for _, value in terms) else None)
                rows.append(dict(environment=environment, contrast=name, weights=weights,
                    metric=metric, prespecified_primary=metric in PRIMARY_METRICS,
                    **paired_statistics(values, len(seeds))))
    return rows


def _bottom_food(people):
    foods = sorted(person['food'] for person in people if person['alive'])
    return mean(foods[:math.ceil(len(foods) / 5)]) if foods else None


def event_metrics(events):
    """Recount observations independently of engine counters (no invented events)."""
    metrics = dict.fromkeys((
        'extraction_decisions', 'extraction_food', 'targeted_extraction_food',
        'concession_food', 'security_wages', 'repression_spending', 'security_contracts',
        'security_refusals', 'participation_opportunities', 'participations',
        'participation_food', 'free_riders', 'coalition_attempts', 'coalition_wins',
        'replacements', 'regime_changes', 'elite_captures', 'transition_food',
        'transition_blocked', 'repression_fines', 'political_births', 'political_deaths',
        'positive_incentive_opportunities', 'unfunded_positive_incentives',
        'affordable_opportunities', 'security_offers', 'concession_decisions',
        'security_decisions', 'no_response_decisions', 'taxpayer_opportunities',
        'positive_taxpayer_payments', 'inherited_leader_changes',
        'inherited_regime_changes', 'extraction_nonvoter_food',
        'extraction_voter_food', 'postreplacement_extraction_food'), 0)
    metrics.update(horizontal_norm_change_l1=0., peer_grievance_change_l1=0.,
                   political_learning_observations=0, social_contact_observations=0,
                   within_group_contact_observations=0, cross_group_contact_observations=0)
    replaced = set()
    for event in events:
        kind = event['event']
        if kind == 'extraction':
            plan = event['plan']
            if sum(plan['payments'].values()) != plan['total'] or sum(plan['receipts'].values()) != plan['total']:
                raise ValueError('extraction payments/receipts do not conserve transfers')
            metrics['extraction_decisions'] += 1
            metrics['extraction_food'] += plan['total']
            metrics['targeted_extraction_food'] += sum(plan['discrimination'].values())
            metrics['taxpayer_opportunities'] += len(plan['payments'])
            metrics['positive_taxpayer_payments'] += sum(value > 0 for value in plan['payments'].values())
            voters = {str(ballot['pid']) for ballot in event['ballots']}
            for pid, amount in plan['payments'].items():
                metrics['extraction_voter_food' if str(pid) in voters else 'extraction_nonvoter_food'] += amount
            if event['society'] in replaced:
                metrics['postreplacement_extraction_food'] += plan['total']
        elif kind == 'participation':
            for key in ('p_join', 'p_abstain', 'marginal_pivotality', 'benefit', 'expressive', 'cost', 'expected_sanction', 'net'):
                if not _numeric(event[key]):
                    raise ValueError('nonfinite participation input: ' + key)
            marginal = event['p_join'] - event['p_abstain']
            if not 0 <= event['p_abstain'] <= event['p_join'] <= 1 + 1e-10 or not math.isclose(
                    event['marginal_pivotality'], max(0., marginal), abs_tol=1e-10):
                raise ValueError('participation must price marginal pivotality')
            expected = event['marginal_pivotality'] * event['benefit'] + event['expressive'] - event['cost'] - event['expected_sanction']
            if not math.isclose(event['net'], expected, abs_tol=1e-10):
                raise ValueError('participation net utility does not match marginal incentive')
            if event['joined'] != (event['affordable'] and event['net'] > 0):
                raise ValueError('participation event is not its declared funded decision')
            metrics['participation_opportunities'] += 1
            metrics['positive_incentive_opportunities'] += int(event['net'] > 0)
            metrics['unfunded_positive_incentives'] += int(event['net'] > 0 and not event['affordable'])
            metrics['affordable_opportunities'] += int(event['affordable'])
            metrics['participations'] += int(event['joined'])
            metrics['participation_food'] += event['cost'] if event['joined'] else 0
            metrics['free_riders'] += int(not event['joined'] and event['affordable'] and event['benefit'] > 0)
        elif kind == 'security_offer':
            metrics['security_offers'] += 1
            metrics['security_refusals'] += int(not event['willing'])
        elif kind == 'ruler_response':
            choice = event['selected']
            if choice['kind'] == 'security':
                metrics['security_decisions'] += 1
                metrics['security_contracts'] += len(choice['guards'])
                # The event records the total funded purchase, not split rates.
            elif choice['kind'] == 'concession':
                metrics['concession_decisions'] += 1
                metrics['concession_food'] += choice['amount']
                if sum(choice['transfers'].values()) != choice['amount']:
                    raise ValueError('concession transfer mismatch')
            elif choice['kind'] == 'none':
                metrics['no_response_decisions'] += 1
            else:
                raise ValueError('unknown ruler response')
            if sum(choice['funding'].values()) != choice.get('amount', 0):
                raise ValueError('ruler response lacks matching payment')
        elif kind == 'coalition_contest':
            if not event['participants'] or event['installed'] and not event['won']:
                raise ValueError('invalid funded coalition contest')
            metrics['coalition_attempts'] += 1
            metrics['coalition_wins'] += int(event['won'])
        elif kind == 'replacement':
            metrics['transition_food'] += event['transition_paid']
            if event['installed']:
                metrics['replacements'] += 1
                metrics['regime_changes'] += int(event['regime_changed'])
                metrics['elite_captures'] += int(event['elite_capture'])
                replaced.add(event['society'])
            else:
                metrics['transition_blocked'] += 1
        elif kind == 'repression_fine':
            metrics['repression_fines'] += event['amount']
        elif kind == 'political_birth':
            metrics['political_births'] += 1
        elif kind == 'political_death':
            metrics['political_deaths'] += 1
        elif kind == 'inherited_governance_change':
            metrics['inherited_leader_changes'] += int(event['old_controller'] != event['controller'])
            metrics['inherited_regime_changes'] += int(event['old_regime'] != event['regime'])
        elif kind == 'grievance_learning':
            rate = event['social_learning_rate']
            norm_expected = (1 - rate) * event['norm_before'] + rate * event['peer_norm']
            grievance_expected = (1 - rate) * event['experienced_grievance'] + rate * event['peer_grievance']
            if not math.isclose(event['resistance_norm'], norm_expected, abs_tol=1e-10) or not math.isclose(
                    event['grievance'], grievance_expected, abs_tol=1e-10):
                raise ValueError('political social learning event does not match separate peer channels')
            metrics['horizontal_norm_change_l1'] += abs(event['resistance_norm'] - event['norm_before'])
            metrics['peer_grievance_change_l1'] += abs(event['grievance'] - event['experienced_grievance'])
            metrics['political_learning_observations'] += 1
            metrics['social_contact_observations'] += len(event['contacts'])
            if len(event['contacts']) != len(event['contact_groups']) or event['within_group_contacts'] + event['cross_group_contacts'] != len(event['contacts']):
                raise ValueError('contact exposure denominator mismatch')
            cross = sum(group != event['own_group'] for group in event['contact_groups'])
            if cross != event['cross_group_contacts']:
                raise ValueError('cross-group contact classification mismatch')
            metrics['within_group_contact_observations'] += event['within_group_contacts']
            metrics['cross_group_contact_observations'] += cross
        else:
            raise ValueError('unrecognized political event: ' + kind)
    return metrics


def resistance_diagnostics(result):
    """Event audit and post-political observations; extinction never means consent."""
    config = result['config']
    events = result['resistance_events']
    counts = event_metrics(events)
    if not counts['replacements'] <= counts['coalition_wins'] <= counts['coalition_attempts']:
        raise ValueError('replacement, victory and attempt counts are inconsistent')
    joined = defaultdict(list)
    contests = {}
    replacements = {}
    for event in events:
        if type(event['tick']) is not int or not 1 <= event['tick'] <= config['horizon']:
            raise ValueError('political event outside recorded horizon')
        if 'society' in event and event['society'] not in range(3):
            raise ValueError('unknown political event society')
        key = (event['tick'], event.get('society'))
        if event['event'] == 'participation' and event['joined']:
            joined[key].append(event['pid'])
        elif event['event'] == 'coalition_contest':
            if key in contests:
                raise ValueError('duplicate coalition contest')
            contests[key] = event
        elif event['event'] == 'replacement':
            if key in replacements:
                raise ValueError('duplicate replacement event')
            replacements[key] = event
    if set(joined) != set(contests):
        raise ValueError('funded participation lacks corresponding coalition contest')
    for key, event in contests.items():
        if sorted(joined[key]) != sorted(event['participants']):
            raise ValueError('coalition membership differs from funded participants')
        replacement = replacements.get(key)
        if event['won'] != (replacement is not None) or event['installed'] != bool(replacement and replacement['installed']):
            raise ValueError('contest and replacement records disagree')
    if set(replacements) - set(contests):
        raise ValueError('replacement event has no observed contest')
    counts['security_wages'] = counts['security_contracts'] * config['security_wage']
    counts['repression_spending'] = counts['security_contracts'] * config['repression_cost']
    if any(counts[name] != value for name, value in result['resistance_metrics'].items()):
        raise ValueError('political event/counter mismatch')
    for bucket, name in (('political_organization', 'participation_food'),
                         ('political_repression', 'repression_spending'),
                         ('political_transition', 'transition_food')):
        if result['ledger']['outflows'].get(bucket, 0) != counts[name]:
            raise ValueError('political event/outflow mismatch')
    active = config['resistance_enabled']
    path = result['resistance_trajectories']
    expected = {(tick, society) for tick in range(1, config['horizon'] + 1) for society in range(3)}
    if active and (len(path) != len(expected) or {(row['tick'], row['society']) for row in path} != expected):
        raise ValueError('every society and tick needs a post-political snapshot')
    if not active and (path or events or any(result['resistance_metrics'].values())):
        raise ValueError('disabled resistance layer emitted active events')
    for row in path:
        if not _numeric(row['population']) or row['population'] < 0:
            raise ValueError('invalid political exposure population')
        for name in ('grievance_mean', 'resistance_norm_mean'):
            value = row[name]
            if (row['population'] == 0 and value is not None) or (row['population'] and
                    (not _numeric(value) or not 0 <= value <= 1)):
                raise ValueError('resident political mean must be null exactly at extinction')
    measures = {'resistance.' + name: value for name, value in counts.items()}
    measures.update({
        'resistance.extracted_food': counts['extraction_food'],
        'resistance.participants': counts['participations'],
        'resistance.successful_replacements': counts['replacements'],
        'resistance.failed_replacements': counts['coalition_attempts'] - counts['replacements'],
        'resistance.active_resident_ticks': sum(row['population'] for row in path),
        'resistance.active_adult_ticks': sum(row['adults'] for row in path),
        'resistance.occupied_society_ticks': sum(row['population'] > 0 for row in path),
        'resistance.grievance_exposure': (sum(row['population'] * row['grievance_mean']
            for row in path if row['population']) if active else None),
        'resistance.political_measurement_enabled': int(active),
        'resistance.demographic_deaths_recorded': counts['political_deaths'],
    })
    final = [row for row in path if row['tick'] == config['horizon']]
    population = sum(row['population'] for row in final)
    measures['resistance.final_grievance_mean'] = (sum(row['population'] * row['grievance_mean']
        for row in final if row['population']) / population if population else None)
    opportunities = counts['participation_opportunities']
    measures['resistance.participation_rate'] = counts['participations'] / opportunities if opportunities else None
    return measures


def postreplacement_diagnostics(result, window=5):
    """Selected-event follow-up; do not call this a causal replacement effect."""
    path = {(row['tick'], row['society']): row for row in result['resistance_trajectories']}
    installed = [event for event in result['resistance_events']
                 if event['event'] == 'replacement' and event['installed']]
    rows = []
    for event in installed:
        tick, society = event['tick'], event['society']
        next_event = min((other['tick'] for other in installed if other['society'] == society and other['tick'] > tick),
                         default=result['config']['horizon'] + 1)
        last_tick = min(tick + window, result['config']['horizon'], next_event - 1)
        baseline = path[(tick, society)]
        followup = [path[(t, society)] for t in range(tick + 1, last_tick + 1)]
        last = followup[-1] if followup else None
        rows.append(dict(society=society, tick=tick, initial_regime=baseline['initial_regime'],
            old_regime=event['old_regime'], regime=event['regime'], controller=event['controller'],
            elite_capture=event['elite_capture'], requested_followup_ticks=window,
            observed_followup_ticks=len(followup), complete_window=len(followup) == window,
            censored_by_next_replacement=next_event <= min(tick + window, result['config']['horizon']),
            inherited_governance_changes=[other for other in result['resistance_events']
                if other['event'] == 'inherited_governance_change' and other['society'] == society
                and tick < other['tick'] <= last_tick],
            installed_leader_retained_occupied_ticks=sum(row['population'] > 0 and
                row.get('controller') == event['controller'] for row in followup),
            installed_regime_retained_occupied_ticks=sum(row['population'] > 0 and
                row.get('regime') == event['regime'] for row in followup),
            interpretation='site-level selected-event window; not the installed ruler causal effect',
            at_replacement=baseline, last_followup=last,
            followup_mean_population=mean(row['population'] for row in followup) if followup else None,
            followup_extraction_food=sum(row['last_extraction'] for row in followup) if followup else None,
            followup_security_person_ticks=sum(row['last_security'] for row in followup) if followup else None,
            followup_concession_food=sum(row['last_concession'] for row in followup) if followup else None,
            followup_food_consumed=(last['food_consumed'] - baseline['food_consumed']) if last else None,
            followup_maintenance_need=(last['maintenance_need'] - baseline['maintenance_need']) if last else None))
    return rows


def _job(job):
    from .resistance import ResistanceWorld
    cell, seed, rotation, horizon = job
    config = configuration(cell, horizon)
    world = ResistanceWorld(seed=seed, config=config, regimes=regime_rotations()[rotation])
    initial_controllers = [society['controller'] for society in world.societies]
    for _ in range(horizon):
        world.step()
    result = world.report()
    ledger = result['ledger']
    if ledger['initial'] + ledger['renewable_input'] - ledger['remaining'] - sum(ledger['outflows'].values()) != 0:
        raise RuntimeError('independent resource ledger identity failed')
    metrics, trajectory, histogram = _world_metrics(result)
    metrics.update(resistance_diagnostics(result))
    metrics['final_private_food_bottom_quintile_mean'] = _bottom_food(result['individuals'])
    for society in result['societies']:
        si, initial = society['society'], society['initial_regime']
        prefix = 'regime.' + initial + '.'
        events = [event for event in result['resistance_events'] if event.get('society') == si]
        counts = event_metrics(events)
        for name in ('extraction_food', 'targeted_extraction_food', 'participations',
                     'participation_opportunities', 'coalition_attempts', 'replacements',
                     'regime_changes', 'elite_captures', 'concession_food', 'security_contracts',
                     'repression_fines', 'extraction_nonvoter_food', 'postreplacement_extraction_food',
                     'inherited_leader_changes'):
            metrics[prefix + name] = counts[name]
        residents = [person for person in result['individuals'] if person['society'] == si]
        metrics[prefix + 'final_private_food_bottom_quintile_mean'] = _bottom_food(residents)
        metrics[prefix + 'nutrition_fraction'] = (society['food_consumed'] / society['maintenance_need']
                                                if society['maintenance_need'] else None)
        metrics[prefix + 'occupied_initial_regime_retained'] = int(society['population'] > 0 and society['regime'] == initial)
        metrics[prefix + 'occupied_initial_leader_retained'] = int(society['population'] > 0 and society['controller'] == initial_controllers[si])
        metrics[prefix + 'inherited_diversion_food'] = society['diversion']
        local_path = [row for row in result['resistance_trajectories'] if row['society'] == si]
        metrics[prefix + 'grievance_exposure'] = (sum(row['population'] * row['grievance_mean']
            for row in local_path if row['population']) if config.resistance_enabled else None)
    for regime in REGIMES:
        metrics['current_regime.' + regime + '.population'] = sum(
            society['population'] for society in result['societies'] if society['regime'] == regime)
        metrics['current_regime.' + regime + '.occupied_sites'] = sum(
            society['population'] > 0 and society['regime'] == regime for society in result['societies'])
    return dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
        initial_state_hash=result['initial_state_hash'], initial_identity_hash=result['initial_identity_hash'],
        initial_trait_hash=result['initial_trait_hash'], initial_political_hash=result['initial_political_hash'],
        initial_controllers=initial_controllers, metrics=metrics, config=result['config'], ledger=ledger,
        societies=result['societies'], groups=result['groups'], world_trajectory=trajectory,
        private_food_histogram=histogram, resistance_events=result['resistance_events'],
        resistance_trajectories=result['resistance_trajectories'],
        postreplacement=postreplacement_diagnostics(result),
        political_states=result['political_states'], initial_political_states=result['initial_political_states'])


def freeze_design(*, seeds=DEFAULT_SEEDS, horizon=DEFAULT_HORIZON, panels=PANELS):
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon')):
        _integer(value, name)
    if not panels or len(set(panels)) != len(panels) or any(panel not in PANELS for panel in panels):
        raise ValueError('nonempty distinct declared panels required')
    designs = {panel: design(panel) for panel in panels}
    payload = dict(schema=FREEZE_SCHEMA,
        frozen_utc=datetime.now(timezone.utc).isoformat(), provenance=source_provenance(),
        seed_ids=list(range(seeds)), horizon=horizon, panels=list(panels),
        regime_assignments=regime_rotations(), designs=designs,
        configurations={panel: {cell['condition_id']: asdict(configuration(cell, horizon))
                               for cell in cells} for panel, cells in designs.items()},
        hypotheses=list(HYPOTHESES), primary_metrics=list(PRIMARY_METRICS),
        planned_contrasts={panel: contrasts(panel) for panel in panels},
        world_runs=sum(len(cells) * seeds * 3 for cells in designs.values()))
    return payload | dict(freeze_sha256=_digest(payload))


def validate_freeze(freeze):
    if freeze.get('schema') != FREEZE_SCHEMA:
        raise ValueError('unsupported frozen design')
    if freeze.get('freeze_sha256') != _digest({k: v for k, v in freeze.items() if k != 'freeze_sha256'}):
        raise ValueError('frozen design content hash mismatch')
    if freeze['provenance'] != source_provenance():
        raise RuntimeError('source differs from frozen design; do not mix outcomes')
    expected = freeze_design(seeds=len(freeze['seed_ids']), horizon=freeze['horizon'], panels=freeze['panels'])
    for name in ('seed_ids', 'horizon', 'panels', 'designs', 'configurations',
                 'hypotheses', 'primary_metrics', 'planned_contrasts', 'regime_assignments', 'world_runs'):
        if _digest(freeze[name]) != _digest(expected[name]):
            raise ValueError('frozen design disagrees with declared protocol: ' + name)
    return True


def activation_checks(runs, cells):
    """Observed denominators and structural zero controls, never a success filter."""
    rows = []
    names = sorted({name for row in runs for name in row['metrics'] if name.startswith('resistance.')})
    for cell in cells:
        selected = [row for row in runs if row['condition_id'] == cell['condition_id']]
        overrides = cell['overrides']
        expected_zero = set()
        if overrides.get('extraction_cap') == 0:
            expected_zero.update(('resistance.extraction_food', 'resistance.targeted_extraction_food'))
        if overrides.get('extraction_favoritism') == 0:
            expected_zero.add('resistance.targeted_extraction_food')
        if overrides.get('security_capacity') == 0:
            expected_zero.update(('resistance.security_contracts', 'resistance.security_wages',
                                  'resistance.repression_spending'))
        if overrides.get('resistance_enabled') is False:
            expected_zero.update(('resistance.extraction_food', 'resistance.participations',
                                  'resistance.replacements', 'resistance.participation_opportunities'))
        if overrides.get('resistance_social_learning') == 0:
            expected_zero.update(('resistance.horizontal_norm_change_l1',
                                  'resistance.peer_grievance_change_l1'))
        for name in names:
            values = [row['metrics'][name] for row in selected]
            finite = [value for value in values if _numeric(value)]
            if name in expected_zero and (len(finite) != len(values) or any(value != 0 for value in finite)):
                raise RuntimeError('disabled mechanism activated: ' + cell['condition_id'] + ' ' + name)
            rows.append(dict(condition_id=cell['condition_id'], metric=name,
                world_runs=len(selected), defined_world_runs=len(finite),
                nonzero_world_runs=sum(value != 0 for value in finite),
                total=sum(finite) if finite else None,
                zero_control_expected=name in expected_zero,
                status='disabled_as_expected' if name in expected_zero else
                       'observed' if any(value != 0 for value in finite) else
                       'not_observed' if finite else 'undefined'))
        if overrides.get('trait_genetic_weight') == 0 and any(
                row['metrics']['coevolution.genetic_expression_l1'] != 0 for row in selected):
            raise RuntimeError('disabled inherited genetic expression activated')
    return rows


def run_panel(*, panel='extraction', seeds=DEFAULT_SEEDS, horizon=DEFAULT_HORIZON,
              workers=1, freeze=None, raw_output_dir=None):
    """Run a complete panel. Only a persisted, validated freeze is preregistered."""
    from concurrent.futures import ProcessPoolExecutor
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon'), (workers, 'workers')):
        _integer(value, name)
    cells = design(panel)
    provenance = source_provenance()
    if freeze is not None:
        validate_freeze(freeze)
        if panel not in freeze['panels'] or len(freeze['seed_ids']) != seeds or freeze['horizon'] != horizon:
            raise ValueError('run request differs from frozen scope')
    # Contiguous ecology/seed groups bound raw-memory use while preserving every
    # scenario and rotation. A seed controls its world, not execution order.
    jobs = [(cell, seed, rotation, horizon) for environment in ECOLOGIES
            for seed in range(seeds) for cell in cells if cell['environment'] == environment
            for rotation in range(3)]
    runs, raw_shards, pending = [], [], []
    cells_by_id = {cell['condition_id']: cell for cell in cells}
    def flush():
        if pending:
            raw_shards.extend(write_raw_shards(dict(panel=panel, provenance=provenance,
                freeze_sha256=freeze['freeze_sha256'] if freeze else None,
                horizon=horizon, world_runs=len(pending), runs=pending), raw_output_dir))
            pending.clear()
    def collect(iterator):
        group = None
        for row in iterator:
            cell = cells_by_id[row['condition_id']]
            if _digest(row['config']) != _digest(asdict(configuration(cell, horizon))):
                raise ValueError('realized world configuration differs from declared intervention')
            if row['ledger']['balance'] != 0:
                raise RuntimeError('resource ledger imbalance')
            if raw_output_dir is None:
                runs.append(row)
                continue
            key = (cell['environment'], row['seed'])
            if group is not None and key != group:
                flush()
            group = key
            pending.append(row)
            runs.append({key: value for key, value in row.items() if key not in (
                'resistance_events', 'resistance_trajectories', 'political_states',
                'initial_political_states')})
        if raw_output_dir is not None:
            flush()
    if workers == 1:
        collect(map(_job, jobs))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            # Avoid eager map's unbounded completed-result backlog while disk
            # compression runs: at most 2*workers full reports are submitted.
            from collections import deque
            queue = deque()
            source = iter(jobs)
            for _ in range(workers * 2):
                job = next(source, None)
                if job is not None:
                    queue.append(pool.submit(_job, job))
            def bounded_results():
                while queue:
                    result = queue.popleft().result()
                    job = next(source, None)
                    if job is not None:
                        queue.append(pool.submit(_job, job))
                    yield result
            collect(bounded_results())
    if source_provenance() != provenance:
        raise RuntimeError('source changed during panel; do not mix outcome versions')
    summary = summarize_blocks(runs, cells)
    return dict(schema=SCHEMA, panel=panel, provenance=provenance, design=cells,
        design_sha256=_digest(cells), freeze_sha256=freeze['freeze_sha256'] if freeze else None,
        study_status='frozen_design' if freeze else 'unfrozen_exploratory',
        independent_seeds=seeds, horizon=horizon, rotations=3, world_runs=len(runs),
        regime_assignments=regime_rotations(), hypotheses=HYPOTHESES,
        primary_metrics=PRIMARY_METRICS, runs=runs, raw_shards=raw_shards,
        raw_storage='streamed ecology/seed shards' if raw_output_dir is not None else 'inline',
        paired_comparisons=planned_comparisons(summary['seed_blocks'], panel),
        activation_checks=activation_checks(runs, cells),
        **institution_summary(summary['seed_blocks']), **summary,
        limits=[
            'Uncalibrated finite-horizon synthetic pilot; no empirical government ranking or ESS certificate',
            'Political grievance and resistance norms are cultural/experiential, not new genetic ideology',
            'Legacy genetic-expression-off bundles old production rerouting and prior bias-expression removal',
            'Political social-learning-off removes peer grievance sharing and norm averaging, not own grievance experience or vertical norms',
            'Seed blocks, not rotations/sites/people/events/ticks, determine uncertainty; approximate t intervals are unadjusted',
            'Initial regimes define intent-to-treat sites; current procedure and current leader are separately reported',
            'Postreplacement windows condition on selected success and are descriptive, not causal effects',
            'No replacement is not consent or stability; extinction is not zero grievance or government equivalence',
            'Internal politics is nonlethal and postproduction; inherited combat deaths are not repression deaths',
            'political_deaths is cultural-record demographic bookkeeping, not an internal political casualty count',
            'Security capacity and cross-group contact opportunities can affect other endogenous mechanisms; no exclusion restriction is asserted',
            'Zero institutional imitation isolates internal replacement from the separate copying mechanism',
        ])


def _write_new(path, data):
    """Never replace a prior pilot, including an interrupted or partial result."""
    with Path(path).open('xb') as handle:
        handle.write(data)


def _json_bytes(value, compact=False):
    return (json.dumps(value, indent=None if compact else 2,
        separators=(',', ':') if compact else None, allow_nan=False) + '\n').encode()


def run_frozen(freeze_path, *, output_dir=None, workers=4):
    """Execute a persisted freeze; refuse overwrites and mixed-source panels."""
    import time
    freeze_path = Path(freeze_path)
    freeze = json.loads(freeze_path.read_text())
    validate_freeze(freeze)
    output_dir = Path(output_dir) if output_dir is not None else freeze_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [output_dir / ('resistance_v08_' + panel + '_summary.json') for panel in freeze['panels']]
    manifest_path = output_dir / 'resistance_v08_artifacts.json'
    if any(path.exists() for path in paths + [manifest_path]) or any(
            list(output_dir.glob('resistance_v08_' + panel + '*.json.gz')) for panel in freeze['panels']):
        raise FileExistsError('outcome artifacts already exist; never overwrite a recorded study')
    artifacts = {freeze_path.name: hashlib.sha256(freeze_path.read_bytes()).hexdigest()}
    shard_manifest = []
    for panel in freeze['panels']:
        start = time.monotonic()
        report = run_panel(panel=panel, seeds=len(freeze['seed_ids']), horizon=freeze['horizon'],
                           workers=workers, freeze=freeze, raw_output_dir=output_dir)
        if report['provenance'] != freeze['provenance']:
            raise RuntimeError('source changed between frozen panels')
        shards = report['raw_shards']
        shard_manifest.extend(shards)
        summary = {key: value for key, value in report.items() if key != 'runs'}
        summary_path = output_dir / f'resistance_v08_{panel}_summary.json'
        _write_new(summary_path, _json_bytes(summary))
        for item in [output_dir / shard['filename'] for shard in shards] + [summary_path]:
            artifacts[item.name] = hashlib.sha256(item.read_bytes()).hexdigest()
        print(json.dumps(dict(panel=panel, world_runs=report['world_runs'],
            seconds=time.monotonic() - start, raw_shards=len(shards),
            compressed_bytes=sum(shard['compressed_bytes'] for shard in shards),
            source_sha256=freeze['provenance']['combined_sha256'])), flush=True)
    manifest = dict(schema='institutional-lab/resistance-artifacts/v1',
        freeze_sha256=freeze['freeze_sha256'], provenance=freeze['provenance'],
        world_runs=freeze['world_runs'], artifacts_sha256=artifacts, raw_shards=shard_manifest)
    _write_new(manifest_path, _json_bytes(manifest))
    return manifest


def write_raw_shards(report, output_dir, max_bytes=17_000_000):
    """Deterministic ecology/seed shards, recursively split only for file size.

    Every world is retained exactly once. The split rule sees byte counts, never
    the sign, significance or political desirability of an outcome.
    """
    if type(max_bytes) is not int or max_bytes < 1:
        raise ValueError('max_bytes must be a positive integer')
    groups = defaultdict(list)
    for row in report['runs']:
        groups[(row['condition_id'].split('/')[0], row['seed'])].append(row)
    manifest = []
    for (environment, seed), rows in sorted(groups.items()):
        rows.sort(key=lambda row: (row['condition_id'], row['rotation']))
        chunks = []
        def split(selected):
            payload = dict(schema='institutional-lab/resistance-raw-shard/v1',
                panel=report['panel'], environment=environment, seed=seed,
                provenance=report['provenance'], freeze_sha256=report['freeze_sha256'],
                horizon=report['horizon'], world_runs=len(selected), runs=selected)
            compressed = gzip.compress(_json_bytes(payload, compact=True), compresslevel=9, mtime=0)
            if len(compressed) <= max_bytes:
                chunks.append((selected, compressed))
            elif len(selected) > 1:
                middle = len(selected) // 2
                split(selected[:middle])
                split(selected[middle:])
            else:
                raise ValueError('one world exceeds raw-shard size bound; explicit event-file split needed')
        split(rows)
        for part, (selected, compressed) in enumerate(chunks):
            name = f'resistance_v08_{report["panel"]}_{environment}_seed{seed:02d}_part{part:02d}.json.gz'
            _write_new(Path(output_dir) / name, compressed)
            manifest.append(dict(filename=name, panel=report['panel'], environment=environment,
                seed=seed, part=part, world_runs=len(selected), compressed_bytes=len(compressed),
                runs=[dict(condition_id=row['condition_id'], seed=row['seed'], rotation=row['rotation'])
                      for row in selected], sha256=hashlib.sha256(compressed).hexdigest()))
    if sum(shard['world_runs'] for shard in manifest) != report['world_runs']:
        raise RuntimeError('raw sharding lost or duplicated a world')
    return manifest


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--freeze-only', action='store_true')
    action.add_argument('--run-frozen', type=Path)
    parser.add_argument('--output-dir', type=Path, default=None)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seeds', type=int, default=DEFAULT_SEEDS)
    parser.add_argument('--horizon', type=int, default=DEFAULT_HORIZON)
    args = parser.parse_args()
    if min(args.workers, args.seeds, args.horizon) < 1:
        parser.error('workers, seeds and horizon must be positive')
    if args.freeze_only:
        output = args.output_dir or Path(__file__).resolve().parents[1] / 'examples'
        output.mkdir(parents=True, exist_ok=True)
        freeze = freeze_design(seeds=args.seeds, horizon=args.horizon)
        path = output / 'resistance_v08_design.json'
        _write_new(path, _json_bytes(freeze))
        print(json.dumps(dict(freeze=str(path), freeze_sha256=freeze['freeze_sha256'],
                              world_runs=freeze['world_runs'])), flush=True)
    else:
        run_frozen(args.run_frozen, output_dir=args.output_dir, workers=args.workers)


if __name__ == '__main__':
    main()
