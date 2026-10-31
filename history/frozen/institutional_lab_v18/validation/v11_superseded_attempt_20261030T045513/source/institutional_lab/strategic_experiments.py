"""Frozen-design, seed-block experiments for bounded strategic societies.

These are finite-run synthetic interventions, not tests of human populations,
optimal play, evolutionarily stable strategies, or real political superiority.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path

from .conflict_experiments import (
    _compact_run, _integer, _regime_comparisons, regime_rotations, summarize_runs,
)
from .multilevel import ECOLOGIES
from .stress_experiments import paired_summary

SCHEMA = 'institutional-lab/strategic-experiments/v1'
PANELS = ('mechanisms', 'institutions', 'sensitivity')


def mechanism_scenarios():
    """Single mechanism interventions plus historical and peaceful controls."""
    return (
        ('reference', {}),
        ('legacy_v05', {}),
        ('disabled_v06', {'strategic_enabled': False}),
        ('armed_peace', {'raids_enabled': False, 'theft_probability': 0.}),
        ('demilitarized', {'raids_enabled': False, 'theft_probability': 0.,
                          'defense_investment': 0}),
        ('no_defense', {'defense_investment': 0}),
        ('no_opportunity_cost', {'opportunity_cost_weight': 0.}),
        ('no_authorization', {'institutional_authorization': False}),
        ('no_treaties', {'treaty_mode': 'none'}),
        ('cheap_talk', {'treaty_mode': 'cheap_talk'}),
        ('no_policy_learning', {'policy_learning': False}),
        ('no_ideology_preferences', {'ideology_preferences_enabled': False}),
        ('no_credit', {'credit_enabled': False}),
    )


def institution_scenarios():
    names = {'reference', 'legacy_v05', 'armed_peace', 'no_authorization',
             'no_treaties', 'cheap_talk'}
    return tuple(row for row in mechanism_scenarios() if row[0] in names)


def sensitivity_scenarios():
    """Prespecified bounds; none is selected for yielding a desired winner."""
    return (
        ('reference', {}),
        ('noise_free_signals', {'intelligence_noise': 0.}),
        ('noisy_signals', {'intelligence_noise': 1.}),
        ('half_opportunity_cost', {'opportunity_cost_weight': .5}),
        ('double_opportunity_cost', {'opportunity_cost_weight': 2.}),
        ('no_casualties', {'casualty_probability': 0.}),
        ('no_raid_fee', {'raid_cost': 0}),
        ('short_treaty_valuation', {'security_horizon': 1}),
        ('long_treaty_valuation', {'security_horizon': 5}),
        ('low_productivity', {'defection_temptation': 3}),
        ('high_productivity', {'defection_temptation': 7}),
        ('high_loot_opportunity', {'raid_loot_cap': 36}),
        ('high_loot_no_authorization', {'raid_loot_cap': 36, 'institutional_authorization': False}),
        ('high_loot_no_treaties', {'raid_loot_cap': 36, 'treaty_mode': 'none'}),
        ('high_loot_cheap_talk', {'raid_loot_cap': 36, 'treaty_mode': 'cheap_talk'}),
        ('high_loot_no_policy_learning', {'raid_loot_cap': 36, 'policy_learning': False}),
    )


def design(panel='mechanisms'):
    menus = dict(mechanisms=mechanism_scenarios, institutions=institution_scenarios,
                 sensitivity=sensitivity_scenarios)
    if panel not in menus:
        raise ValueError('unknown strategic experiment panel')
    return [dict(condition_id=f'{environment}/{name}', environment=environment,
                 scenario=name, engine='v05' if name == 'legacy_v05' else 'v06',
                 overrides=dict(overrides))
            for environment in ECOLOGIES for name, overrides in menus[panel]()]


def source_provenance():
    """Pin all inherited simulation, analysis, generation and protocol sources."""
    root = Path(__file__).resolve().parents[1]
    names = ('institutional_lab/strategic.py', 'institutional_lab/conflict.py',
             'institutional_lab/multilevel.py', 'institutional_lab/strategic_experiments.py',
             'institutional_lab/conflict_experiments.py', 'institutional_lab/stress_experiments.py',
             'examples/generate_strategic.py', 'docs/STRATEGIC_EXPERIMENTS.md',
             'validation/v06_experiment_verification.py')
    files = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}
    canonical = json.dumps(files, sort_keys=True, separators=(',', ':')).encode()
    return dict(files_sha256=files, combined_sha256=hashlib.sha256(canonical).hexdigest())


def _trajectory_diagnostics(result):
    """Define endpoints even at extinction; summarize paths without pseudoreplication."""
    horizon = result['config']['horizon']
    founders = (3 * result['config']['groups_per_society'] *
                result['config']['founders_per_group'])
    by_tick = defaultdict(list)
    for row in result['group_trajectories']:
        by_tick[row['tick']].append(row)
    groups = set(range(len(result['groups'])))
    if set(by_tick) != set(range(1, horizon + 1)):
        raise ValueError('full post-tick history required for trajectory diagnostics')
    for rows in by_tick.values():
        if len(rows) != len(groups) or {row['group'] for row in rows} != groups:
            raise ValueError('every group must appear once in each trajectory tick')
    trajectory = [dict(tick=tick,
        population=sum(row['population'] for row in rows),
        biomass=sum(row['biomass'] for row in rows),
        private_food=sum(row['private_food'] for row in rows),
        harvest=sum(row['harvest'] for row in rows),
        cumulative_own_harvest=sum(row['own_harvest'] for row in rows),
        cumulative_raid_loot=sum(row['raid_loot_in'] for row in rows))
        for tick, rows in sorted(by_tick.items())]
    attacks = [event for event in result['conflict_events'] if event['event'] == 'raid']
    cutoff = (horizon + 1) // 2
    first = [event for event in attacks if event['tick'] <= cutoff]
    second = [event for event in attacks if event['tick'] > cutoff]
    final = trajectory[-1]
    metrics = dict(
        population_time_per_founder=sum(row['population'] for row in trajectory) / founders,
        minimum_population=min(row['population'] for row in trajectory),
        extinct_by_horizon=int(final['population'] == 0),
        surviving_societies=sum(s['population'] > 0 for s in result['societies']),
        first_half_raids=len(first), second_half_raids=len(second),
        first_half_loot=sum(event['food'] for event in first),
        second_half_loot=sum(event['food'] for event in second),
        conflict_and_survival=int(bool(second) and final['population'] > 0),
        final_private_food=final['private_food'])
    return metrics, trajectory


def _distribution_and_agency(result):
    """Private resources and consent, measured without assigning welfare weights."""
    foods = sorted(person['food'] for person in result['individuals'] if person['alive'])
    total, n = sum(foods), len(foods)
    if any(type(food) is not int or food < 0 for food in foods):
        raise ValueError('private food distribution requires nonnegative integer holdings')
    # Empty populations are undefined, not perfectly equal. Among living people,
    # all-zero holdings are equality at destitution, explicitly not good welfare.
    gini = (sum((2 * i - n - 1) * food for i, food in enumerate(foods, 1)) / (n * total)
            if total else 0. if n else None)
    metrics = dict(final_private_food_gini=gini,
                   final_private_food_per_living_person=total / n if n else None,
                   final_private_food_top_quintile_share=(sum(foods[-math.ceil(n / 5):]) / total
                                                          if total else None))
    agency = dict(private_levy_food=0, nonvoter_levy_food=0,
                  dissenting_voter_levy_food=0, approving_voter_levy_food=0,
                  treasury_funding_food=0, raid_rejected_institution_only=0,
                  raid_rejected_soldiers_only=0, raid_rejected_both=0)
    latest_funding_decision = {}
    for event in result.get('strategic_events', []):
        if event['event'] == 'decision' and 'funding' in event:
            latest_funding_decision[event['society']] = event
        elif event['event'] == 'funding':
            decision = latest_funding_decision.get(event['society'])
            plan = {key: event[key] for key in ('society', 'bank', 'private', 'amount')}
            if (decision is None or not decision['authorized'] or decision['tick'] != event['tick']
                    or decision['funding'] != plan):
                raise ValueError('funding event has no matching authorized decision')
            ballots = {ballot['pid']: ballot['approve'] for ballot in decision['ballots']}
            for pid, amount in event['private'].items():
                agency['private_levy_food'] += amount
                category = ('nonvoter' if pid not in ballots else
                            'approving_voter' if ballots[pid] else 'dissenting_voter')
                agency[category + '_levy_food'] += amount
            agency['treasury_funding_food'] += event['bank']
        elif event['event'] == 'work_choice':
            authorized, volunteers = event['authorized'], event['volunteers']
            if authorized and volunteers:
                raise ValueError('work rejection event has both approvals')
            category = ('institution_only' if volunteers else
                        'soldiers_only' if authorized else 'both')
            agency['raid_rejected_' + category] += 1
    if sum(agency[key + '_levy_food'] for key in
           ('nonvoter', 'dissenting_voter', 'approving_voter')) != agency['private_levy_food']:
        raise RuntimeError('private levy categorization does not conserve payments')
    if sum(agency[key] for key in ('raid_rejected_institution_only',
            'raid_rejected_soldiers_only', 'raid_rejected_both')) != result.get(
                'strategic_metrics', {}).get('raid_rejected', 0):
        raise RuntimeError('raid rejection event/counter mismatch')
    metrics.update({'agency.' + key: value for key, value in agency.items()})
    return metrics, dict(Counter(foods))


def _job(job):
    from .conflict import ConflictConfig, run as run_v05
    from .strategic import StrategicConfig, run as run_v06
    cell, seed, rotation, horizon, panel = job
    common = dict(horizon=horizon, environment=cell['environment'], trace=True,
                  defection_temptation=5, exit_probability=0., institutional_learning=0.,
                  institutional_mutation=0.)
    options = common | cell['overrides']
    config = ConflictConfig(**options) if cell['engine'] == 'v05' else StrategicConfig(**options)
    regimes = regime_rotations()[rotation] if panel == 'institutions' else ('resident_vote',) * 3
    result = (run_v05 if cell['engine'] == 'v05' else run_v06)(
        seed=seed, config=config, regimes=regimes)
    row = _compact_run(result, cell, rotation)
    row['engine'] = cell['engine']
    row['model'] = result['model']
    row['strategic_metrics'] = result.get('strategic_metrics', {})
    row['metrics'].update({'strategic.' + name: value
                           for name, value in row['strategic_metrics'].items()
                           if isinstance(value, (int, float)) and not isinstance(value, bool)})
    diagnostics, trajectory = _trajectory_diagnostics(result)
    row['metrics'].update(diagnostics)
    row['world_trajectory'] = trajectory
    distribution, histogram = _distribution_and_agency(result)
    row['metrics'].update(distribution)
    row['private_food_histogram'] = histogram
    if seed == 0 and rotation == 0:
        row['exemplar'] = {key: result[key] for key in (
            'group_trajectories', 'conflict_events', 'strategic_events',
            'strategic_trajectories', 'policy_history', 'treaties', 'credits', 'conflict_policy')
            if key in result}
    # Compact nonexemplars retain full config, outcomes, ledgers and world paths;
    # individual histories and repeated site trace rows are unnecessary here.
    row.pop('trajectory', None)
    return row


def _normalize_absent_layer_metrics(runs):
    """Disabled mechanisms have zero event counts, not missing observations."""
    strategic_names = {key for row in runs for key in row['strategic_metrics']}
    outflows = {key for row in runs for key in row['metrics'] if key.startswith('outflow.')}
    for row in runs:
        if row['engine'] == 'v05':
            row['strategic_metrics'] = dict.fromkeys(strategic_names, 0)
            row['metrics'].update({'strategic.' + key: 0 for key in strategic_names})
        for name in outflows:
            row['metrics'].setdefault(name, 0)


def planned_contrasts(blocks, panel):
    specifications = {
        'mechanisms': (
            ('new_layer_minus_legacy', {'reference': 1, 'legacy_v05': -1}),
            ('disabled_layer_minus_legacy', {'disabled_v06': 1, 'legacy_v05': -1}),
            ('escrow_minus_cheap_talk', {'reference': 1, 'cheap_talk': -1}),
            ('cheap_talk_minus_no_treaties', {'cheap_talk': 1, 'no_treaties': -1}),
            ('armed_peace_minus_demilitarized', {'armed_peace': 1, 'demilitarized': -1}),
        ),
        'institutions': (
            ('escrow_minus_cheap_talk', {'reference': 1, 'cheap_talk': -1}),
            ('authorization_minus_bypass', {'reference': 1, 'no_authorization': -1}),
        ),
        'sensitivity': (
            ('noisy_minus_noise_free_signals', {'noisy_signals': 1,
                                                 'noise_free_signals': -1}),
            ('high_minus_low_productivity', {'high_productivity': 1, 'low_productivity': -1}),
            ('long_minus_short_treaty_valuation', {'long_treaty_valuation': 1, 'short_treaty_valuation': -1}),
            ('high_loot_authorization_minus_bypass', {'high_loot_opportunity': 1,
                                                      'high_loot_no_authorization': -1}),
            ('high_loot_escrow_minus_no_treaties', {'high_loot_opportunity': 1,
                                                   'high_loot_no_treaties': -1}),
            ('high_loot_escrow_minus_cheap_talk', {'high_loot_opportunity': 1,
                                                   'high_loot_cheap_talk': -1}),
            ('high_loot_learning_minus_fixed', {'high_loot_opportunity': 1,
                                                  'high_loot_no_policy_learning': -1}),
        ),
    }[panel]
    index = {(row['condition_id'], row['seed']): row['metrics'] for row in blocks}
    seeds = sorted({row['seed'] for row in blocks})
    metrics = sorted({metric for row in blocks for metric in row['metrics']})
    rows = []
    for environment in ECOLOGIES:
        for name, weights in specifications:
            for metric in metrics:
                values = []
                for seed in seeds:
                    terms = [(weight, index[(environment + '/' + scenario, seed)].get(metric))
                             for scenario, weight in weights.items()]
                    if all(isinstance(value, (int, float)) and not isinstance(value, bool)
                           and math.isfinite(value) for _, value in terms):
                        values.append(sum(weight * value for weight, value in terms))
                stats = paired_summary(values) if values else dict(
                    seed_blocks=0, mean_difference=None, sample_sd=None, approximate_t95=None)
                rows.append(dict(environment=environment, contrast=name, metric=metric,
                    scenario_weights=weights, missing_seed_blocks=len(seeds)-len(values), **stats))
    return rows


def activation_checks(runs, cells):
    """Report actual actions and fail on observed activity in disabled controls."""
    expected_zero = {
        'armed_peace': ('conflict.raids', 'conflict.theft_attempts', 'conflict.combat_deaths'),
        'demilitarized': ('conflict.raids', 'conflict.theft_attempts',
                         'conflict.combat_deaths', 'conflict.defense_spending'),
        'no_defense': ('conflict.defense_spending',),
        'no_casualties': ('conflict.combat_deaths',),
        'no_treaties': ('strategic.treaty_proposals', 'strategic.treaties_signed',
                       'strategic.treaty_breaches', 'strategic.treaty_escrow_posted'),
        'cheap_talk': ('strategic.treaty_escrow_posted', 'strategic.treaty_escrow_returned',
                      'strategic.treaty_escrow_forfeited'),
        'no_policy_learning': ('strategic.policy_updates', 'strategic.policy_copies'),
        'no_credit': ('strategic.credit_issued', 'strategic.credit_food',
                      'strategic.credit_repaid', 'strategic.credit_defaulted'),
    }
    expected_zero.update({'high_loot_' + name: values for name, values in list(expected_zero.items())})
    measured = sorted({key for row in runs for key in row['metrics']
                       if key.startswith(('conflict.', 'strategic.'))})
    rows = []
    for cell in cells:
        selected = [r for r in runs if r['condition_id'] == cell['condition_id']]
        for metric in measured:
            values = [r['metrics'].get(metric) for r in selected]
            if any(value is None for value in values):
                raise ValueError('activation counter missing: ' + metric)
            zero_expected = metric in expected_zero.get(cell['scenario'], ()) or (
                cell['scenario'] in ('disabled_v06', 'legacy_v05') and metric.startswith('strategic.'))
            total = sum(values)
            if zero_expected and total != 0:
                raise RuntimeError(f"disabled mechanism activated: {cell['condition_id']} {metric}")
            rows.append(dict(condition_id=cell['condition_id'], metric=metric,
                total=total, nonzero_world_runs=sum(value != 0 for value in values),
                measure_kind='forecast_sum_not_action' if '.forecast_' in metric else 'mechanism_counter',
                world_runs=len(values), zero_control_expected=zero_expected,
                status='disabled_as_expected' if zero_expected else 'observed' if total else 'not_observed'))
    return rows


def _baseline_parity(runs):
    """The disabled extension must match the actual legacy engine at every seed."""
    index = {(row['condition_id'], row['seed'], row['rotation']): row for row in runs}
    checked = 0
    for row in runs:
        if not row['condition_id'].endswith('/disabled_v06'):
            continue
        legacy = index[(row['condition_id'].replace('/disabled_v06', '/legacy_v05'),
                        row['seed'], row['rotation'])]
        for field in ('initial_state_hash', 'initial_identity_hash', 'ledger',
                      'conflict_metrics', 'group_conflict', 'societies', 'groups', 'world_trajectory'):
            if row[field] != legacy[field]:
                raise RuntimeError('disabled layer breaks legacy parity: ' + field)
        checked += 1
    return dict(matched_worlds=checked, exact_legacy_outcomes=True if checked else None)


def run_panel(*, panel='mechanisms', seeds=12, horizon=30, workers=1):
    from concurrent.futures import ProcessPoolExecutor
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon'), (workers, 'workers')):
        _integer(value, name)
    cells = design(panel)
    provenance = source_provenance()
    rotations = 3 if panel == 'institutions' else 1
    jobs = [(cell, seed, rotation, horizon, panel) for cell in cells
            for seed in range(seeds) for rotation in range(rotations)]
    if workers == 1:
        runs = [_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            runs = list(pool.map(_job, jobs, chunksize=3))
    if source_provenance() != provenance:
        raise RuntimeError('source or frozen protocol changed during run; discard and rerun')
    if any(row['ledger']['balance'] != 0 for row in runs):
        raise RuntimeError('nonzero resource ledger balance')
    parity = _baseline_parity(runs)
    _normalize_absent_layer_metrics(runs)
    metrics = tuple(sorted({key for row in runs for key in row['metrics']}))
    summary = summarize_runs(runs, design_rows=cells, rotations=rotations, metrics=metrics)
    report = dict(schema=SCHEMA, panel=panel, provenance=provenance, design=cells,
        design_sha256=hashlib.sha256(json.dumps(cells, sort_keys=True).encode()).hexdigest(),
        independent_seeds=seeds, horizon=horizon, rotations=rotations,
        regime_assignments=regime_rotations() if panel == 'institutions' else [('resident_vote',) * 3],
        world_runs=len(runs), metrics=metrics, runs=runs, legacy_parity=parity,
        activation_checks=activation_checks(runs, cells),
        planned_contrasts=planned_contrasts(summary['seed_blocks'], panel), **summary,
        limits=[
            'Synthetic finite-run learned behavior, not empirical estimates, Nash optimality or an ESS certificate',
            'Initial seeds are independent blocks; sites, individuals, ticks and assignment rotations are not replicates',
            'Same initial physical state does not synchronize later random draws after treatment paths diverge',
            'No significance-based outcome filtering; extinct sites and inactive mechanisms are retained',
            'Preference archetypes are stipulated utility hypotheses, not semantic human doctrines or ethnic traits',
            'Zero-cost and noise-free-signal bounds are diagnostics rather than realistic policy recommendations',
            'Scarcity floors can mask differences at the endpoint; cumulative outcomes and trajectories remain available',
        ])
    if panel == 'institutions':
        report['initial_regime_comparisons'] = _regime_comparisons(summary['seed_blocks'])
    return report
