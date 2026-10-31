"""Prespecified, matched finite-horizon conflict/ecology experiments.

A seed, not a person, site, tick, or assignment rotation, is the analysis unit.
These synthetic intervention contrasts are not empirical estimates or ESS tests.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from .stress_experiments import paired_summary
from .multilevel import ECOLOGIES, REGIMES


SCHEMA = 'institutional-lab/conflict-experiments/v1'
WORLD_METRICS = ('population', 'births', 'deaths', 'group_extinctions',
                 'biomass', 'harvest', 'food_consumed', 'maintenance_need',
                 'nutrition_fraction', 'extraction_shortfall')


def _integer(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(name + ' must be a positive integer')
    return value


def source_provenance():
    """Hash the engine, inherited engine, runner and statistics implementation."""
    root = Path(__file__).resolve().parent
    names = ('conflict.py', 'multilevel.py', 'conflict_experiments.py',
             'stress_experiments.py')
    files = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
             for name in names}
    canonical = json.dumps(files, sort_keys=True, separators=(',', ':')).encode()
    return {'files_sha256': files,
            'combined_sha256': hashlib.sha256(canonical).hexdigest()}


def mechanism_scenarios():
    """One-factor ablations plus explicit demilitarized and identity controls.

    The joint demilitarized intervention intentionally removes attacks and defense;
    separate no-theft, no-raid and no-defense arms identify their component effects.
    Weights for the three identity-focus arms all sum to one.
    """
    return (
        ('reference', {}),
        ('disabled_v04', {'conflict_enabled': False}),
        ('armed_peace', {'theft_probability': 0., 'raid_probability': 0.}),
        ('demilitarized', {'theft_probability': 0., 'raid_probability': 0.,
                          'defense_investment': 0}),
        ('no_theft', {'theft_probability': 0.}),
        ('no_raids', {'raid_probability': 0.}),
        ('no_defense', {'defense_investment': 0}),
        ('no_attack_costs', {'theft_cost': 0, 'raid_cost': 0}),
        ('no_casualties', {'casualty_probability': 0.}),
        ('no_identity_bias', {'ancestry_bias': 0., 'ideology_bias': 0.,
                              'organization_bias': 0.}),
        ('no_identity_preferences', {'ingroup_aid_bias': 0., 'outgroup_hostility': 0.}),
        ('aligned_identities', {'identity_alignment': 'aligned'}),
        ('hostility_enabled', {'outgroup_hostility': 1.}),
        ('aligned_hostility', {'identity_alignment': 'aligned', 'outgroup_hostility': 1.}),
        ('ancestry_focused', {'ancestry_bias': 1., 'ideology_bias': 0.,
                              'organization_bias': 0.}),
        ('ideology_focused', {'ancestry_bias': 0., 'ideology_bias': 1.,
                              'organization_bias': 0.}),
        ('organization_focused', {'ancestry_bias': 0., 'ideology_bias': 0.,
                                  'organization_bias': 1.}),
        ('unverified_badges', {'verification_probability': 0.}),
        ('verified_badges', {'verification_probability': 1.}),
        ('all_recipients_screening', {'verification_probability': 1.,
                                      'verification_scope': 'all_recipients'}),
        ('no_spoofing', {'badge_spoof_probability': 0.}),
    )


def institution_scenarios():
    selected = {'reference', 'disabled_v04', 'demilitarized', 'verified_badges'}
    return tuple(row for row in mechanism_scenarios() if row[0] in selected)


def ecology_scenarios():
    """Roles are experimental work allocations, never ancestry or genetic types.

    All arms retain the same physical founders. The supply-removal control makes
    producers cease harvest; it is an artificial dependence diagnostic, not an
    assertion that real populations behave that way.
    """
    return (
        ('reference', {}),
        ('no_raids', {'raid_probability_by_society': (0., 0., 0.)}),
        ('productive_raider', {'harvest_participation_by_society': (1., 1., 1.)}),
        ('productive_no_raids', {'harvest_participation_by_society': (1., 1., 1.),
                                 'raid_probability_by_society': (0., 0., 0.)}),
        ('prey_production_disabled', {'harvest_participation_by_society': (0., 0., 0.)}),
        ('no_defense', {'defense_investment': 0}),
        ('no_casualties', {'casualty_probability': 0.}),
        ('no_attack_costs', {'raid_cost': 0}),
    )


def role_rotation(values, rotation):
    """Rotate an explicit three-site behavioral treatment, not a biological role."""
    if len(values) != 3 or type(rotation) is not int or rotation not in (0, 1, 2):
        raise ValueError('three site values and rotation 0, 1 or 2 required')
    return tuple(values[-rotation:] + values[:-rotation]) if rotation else tuple(values)


def regime_rotations():
    return tuple(REGIMES[i:] + REGIMES[:i] for i in range(len(REGIMES)))


def design(panel='mechanisms'):
    if panel == 'mechanisms':
        scenarios = mechanism_scenarios()
    elif panel == 'institutions':
        scenarios = institution_scenarios()
    elif panel == 'ecology':
        scenarios = ecology_scenarios()
    else:
        raise ValueError('unknown conflict experiment panel')
    return [dict(condition_id=f'{environment}/{name}', environment=environment,
                 scenario=name, overrides=dict(overrides))
            for environment in ECOLOGIES for name, overrides in scenarios]


def _mean_complete(values):
    return mean(values) if all(isinstance(v, (int, float)) and not isinstance(v, bool)
                              and math.isfinite(v) for v in values) else None


def summarize_runs(runs, *, design_rows, rotations, metrics):
    """Check a complete matched design before aggregating within each seed.

    Missing metric values drop the *entire* corresponding seed from that contrast,
    and the count remains explicit. Extinct populations remain zero, never missing.
    The available seed set must match across all conditions.
    """
    conditions = {row['condition_id']: row for row in design_rows}
    if len(conditions) != len(design_rows) or not conditions:
        raise ValueError('design conditions must be nonempty and unique')
    grouped = defaultdict(list)
    for row in runs:
        if row['condition_id'] not in conditions:
            raise ValueError('unexpected condition')
        grouped[(row['condition_id'], row['seed'])].append(row)
    if not grouped:
        raise ValueError('no runs')
    seed_sets = {c: {seed for condition, seed in grouped if condition == c}
                 for c in conditions}
    seeds = next(iter(seed_sets.values()))
    if not seeds or any(s != seeds for s in seed_sets.values()):
        raise ValueError('all conditions require identical nonempty seed sets')
    hashes = defaultdict(set)
    blocks = []
    for (condition, seed), rows in sorted(grouped.items()):
        if len(rows) != rotations or {r['rotation'] for r in rows} != set(range(rotations)):
            raise ValueError('each condition/seed requires every unique rotation')
        environment = conditions[condition]['environment']
        hashes[(environment, seed)].update(r['initial_state_hash'] for r in rows)
        values = {metric: _mean_complete([r['metrics'].get(metric) for r in rows])
                  for metric in metrics}
        blocks.append(dict(condition_id=condition, seed=seed, metrics=values))
    if any(len(h) != 1 for h in hashes.values()):
        raise ValueError('matched conditions/rotations require identical initial physical state')
    by_key = {(b['condition_id'], b['seed']): b['metrics'] for b in blocks}
    contrasts = []
    for condition, cell in conditions.items():
        reference = cell['environment'] + '/reference'
        if reference not in conditions:
            raise ValueError('each environment requires a reference condition')
        if condition == reference:
            continue
        for metric in metrics:
            values = []
            for seed in sorted(seeds):
                a, b = by_key[(condition, seed)][metric], by_key[(reference, seed)][metric]
                if a is not None and b is not None:
                    values.append(a - b)
            summary = paired_summary(values) if values else dict(
                seed_blocks=0, mean_difference=None, sample_sd=None, approximate_t95=None)
            contrasts.append(dict(condition_id=condition, reference=reference, metric=metric,
                direction='condition minus reference', missing_seed_blocks=len(seeds)-len(values),
                **summary))
    levels = []
    for condition in conditions:
        selected = [b for b in blocks if b['condition_id'] == condition]
        levels.append(dict(condition_id=condition, metrics={metric: dict(
            mean=_mean_complete([b['metrics'][metric] for b in selected]),
            missing_seed_blocks=sum(b['metrics'][metric] is None for b in selected))
            for metric in metrics}))
    return dict(seed_blocks=blocks, paired_comparisons=contrasts, condition_means=levels,
        analysis_unit='one independent seed; sites, ticks and assignment rotations are not replicates',
        uncertainty_scope='descriptive model seed variation; no multiple-testing correction or empirical inference')


def _compact_run(result, cell, rotation):
    societies = result['societies']
    metrics = dict(population=result['final_population'],
        births=sum(s['births'] for s in societies),
        deaths=sum(s['deaths'] for s in societies),
        group_extinctions=sum(s['group_extinctions'] for s in societies),
        biomass=sum(g['biomass'] for g in result['groups']),
        harvest=sum(s['food_supply_generated'] for s in societies),
        food_consumed=sum(s['food_consumed'] for s in societies),
        maintenance_need=sum(s['maintenance_need'] for s in societies),
        extraction_shortfall=sum(s['extraction_shortfall'] for s in societies))
    metrics['nutrition_fraction'] = (metrics['food_consumed'] / metrics['maintenance_need']
                                     if metrics['maintenance_need'] else None)
    metrics.update({'conflict.' + name: value
                    for name, value in result['conflict_metrics'].items()
                    if isinstance(value, (int, float)) and not isinstance(value, bool)})
    from .conflict import CONFLICT_OUTFLOWS
    for name in set(result['ledger']['outflows']) | set(CONFLICT_OUTFLOWS):
        metrics['outflow.' + name] = result['ledger']['outflows'].get(name, 0)
    # Intent-to-treat site outcomes, never reclassified by later political copying.
    regime_metrics = {}
    if len({s['initial_regime'] for s in societies}) == 3:
        for society in societies:
            regime = society['initial_regime']
            regime_metrics[regime] = {name: society[name] for name in
                ('population', 'births', 'deaths', 'group_extinctions',
                 'food_supply_generated', 'food_consumed', 'maintenance_need')}
            for name, value in regime_metrics[regime].items():
                metrics[f'regime.{regime}.{name}'] = value
    return dict(condition_id=cell['condition_id'], seed=result['seed'], rotation=rotation,
        initial_state_hash=result['initial_state_hash'],
        initial_identity_hash=result.get('initial_identity_hash'), metrics=metrics,
        regime_metrics=regime_metrics, config=result['config'],
        ledger=result['ledger'], conflict_metrics=result['conflict_metrics'],
        group_conflict=result['group_conflict'], societies=societies, groups=result['groups'],
        trajectory=result.get('trace', []))


def _ecology_diagnostics(result, raider_site):
    """Observed supply, transfer, depletion and demographic paths, not attack counts."""
    sites_by_role = {'raider': {raider_site}, 'producers': set(range(3)) - {raider_site}}
    groups_by_role = {role: {i for i, g in enumerate(result['groups']) if g['society'] in sites}
                      for role, sites in sites_by_role.items()}
    raw = result['group_trajectories']
    by_tick = defaultdict(list)
    for row in raw:
        by_tick[row['tick']].append(row)
    expected_groups = set(range(len(result['groups'])))
    trajectory = []
    sums = ('population', 'biomass', 'private_food', 'harvest', 'own_harvest',
            'raid_loot_in', 'raid_loot_out', 'attack_costs', 'defense_costs', 'casualties')
    for tick, rows in sorted(by_tick.items()):
        if len(rows) != len(expected_groups) or {r['group'] for r in rows} != expected_groups:
            raise ValueError('ecology trace requires every group exactly once per tick')
        item = {'tick': tick}
        for role, groups in groups_by_role.items():
            selected = [r for r in rows if r['group'] in groups]
            item[role] = {name: sum(r[name] for r in selected) for name in sums}
        trajectory.append(item)
    if len(trajectory) != result['config']['horizon']:
        raise ValueError('ecology trace does not span the declared horizon')
    metrics = {}
    founders_per_site = result['config']['groups_per_society'] * result['config']['founders_per_group']
    for role, sites in sites_by_role.items():
        values = [row[role] for row in trajectory]
        final = values[-1]
        half = values[(len(values)-1)//2]
        total_income = final['own_harvest'] + final['raid_loot_in']
        role_metrics = dict(raid_loot_in=final['raid_loot_in'],
            raid_loot_out=final['raid_loot_out'], own_harvest=final['own_harvest'],
            loot_gross_acquisition_fraction=final['raid_loot_in']/total_income if total_income else None,
            first_half_loot=half['raid_loot_in'],
            second_half_loot=final['raid_loot_in']-half['raid_loot_in'],
            population_time_per_founder=sum(v['population'] for v in values)/(len(sites)*founders_per_site),
            minimum_population=min(v['population'] for v in values),
            final_private_food=final['private_food'], casualties=final['casualties'],
            attack_costs=final['attack_costs'], defense_costs=final['defense_costs'],
            extinct_by_horizon=int(final['population'] == 0))
        metrics.update({role + '.' + name: value for name, value in role_metrics.items()})
    extinct_ticks = {role: next((row['tick'] for row in trajectory if row[role]['population'] == 0), None)
                     for role in sites_by_role}
    return metrics, trajectory, extinct_ticks


def _job(job):
    from .conflict import ConflictConfig, run
    cell, seed, rotation, horizon, panel = job
    # High private-foraging output avoids building a nonviable D type into the assay.
    # Political copying and migration are disabled to isolate conflict interventions.
    common = dict(horizon=horizon, environment=cell['environment'], trace=True,
                  defection_temptation=5, exit_probability=0., institutional_learning=0.,
                  institutional_mutation=0.)
    if panel == 'ecology':
        common.update(harvest_participation_by_society=(0., 1., 1.),
                      raid_probability_by_society=(1., 0., 0.),
                      theft_probability_by_society=(0., 0., 0.),
                      interpersonal_enabled=False, aid_probability=0., badge_spoof_probability=0.,
                      verification_probability=0.)
    options = common | cell['overrides']
    if panel == 'ecology':
        for key in ('harvest_participation_by_society', 'raid_probability_by_society',
                    'theft_probability_by_society'):
            options[key] = role_rotation(options[key], rotation)
    config = ConflictConfig(**options)
    regimes = regime_rotations()[rotation] if panel == 'institutions' else ('resident_vote',) * 3
    result = run(seed=seed, config=config, regimes=regimes)
    row = _compact_run(result, cell, rotation)
    if panel == 'ecology':
        row['designated_raider_site'] = rotation
        for label, sites in (('raider', {rotation}), ('producers', set(range(3))-{rotation})):
            societies = [s for s in result['societies'] if s['society'] in sites]
            groups = [g for g in result['groups'] if g['society'] in sites]
            founders = len(sites) * config.groups_per_society * config.founders_per_group
            values = dict(population=sum(s['population'] for s in societies),
                          births=sum(s['births'] for s in societies),
                          deaths=sum(s['deaths'] for s in societies),
                          harvest=sum(s['food_supply_generated'] for s in societies),
                          food_consumed=sum(s['food_consumed'] for s in societies),
                          group_extinctions=sum(s['group_extinctions'] for s in societies),
                          biomass=sum(g['biomass'] for g in groups))
            values.update({name + '_per_founder': value / founders
                           for name, value in list(values.items()) if name != 'biomass'})
            row['metrics'].update({label + '.' + name: value for name, value in values.items()})
        diagnostics, trajectory, extinct_ticks = _ecology_diagnostics(result, rotation)
        row['metrics'].update(diagnostics)
        row['role_trajectory'] = trajectory
        row['role_extinction_ticks'] = extinct_ticks
        if seed == 0 and rotation == 0:
            row['exemplar_group_trajectory'] = result['group_trajectories']
        row['role_assignment'] = dict(
            harvest_participation_by_society=config.harvest_participation_by_society,
            raid_probability_by_society=config.raid_probability_by_society)
    return row


def _regime_comparisons(blocks):
    """Within-world, matched original-regime contrasts, rotations already averaged."""
    rows = []
    grouped = defaultdict(list)
    for block in blocks:
        grouped[block['condition_id']].append(block)
    for condition, values in grouped.items():
        for rival in REGIMES[1:]:
            for metric in ('population', 'births', 'deaths', 'group_extinctions',
                           'food_supply_generated', 'food_consumed', 'maintenance_need'):
                differences = [b['metrics'][f'regime.{rival}.{metric}'] -
                               b['metrics'][f'regime.neo_monarchy.{metric}'] for b in values]
                rows.append(dict(condition_id=condition, metric=metric,
                    contrast=rival + '_minus_neo_monarchy', **paired_summary(differences)))
    return rows


def planned_contrasts(blocks, panel):
    """Within-seed signal-verification and production/predation comparisons."""
    specifications = {
        'mechanisms': (
            ('verified_minus_unverified', {'verified_badges': 1, 'unverified_badges': -1}),
            ('universal_screening_minus_badge_verification',
                {'all_recipients_screening': 1, 'verified_badges': -1}),
            ('alignment_under_hostility', {'aligned_hostility': 1, 'hostility_enabled': -1}),
            ('alignment_by_hostility_interaction', {'aligned_hostility': 1,
                'hostility_enabled': -1, 'aligned_identities': -1, 'reference': 1}),
        ),
        'ecology': (
            ('raid_access_unproductive', {'reference': 1, 'no_raids': -1}),
            ('raid_access_productive', {'productive_raider': 1, 'productive_no_raids': -1}),
            ('raid_by_production_interaction', {'productive_raider': 1,
                'productive_no_raids': -1, 'reference': -1, 'no_raids': 1}),
        ),
    }.get(panel, ())
    rows = []
    index = {(row['condition_id'], row['seed']): row['metrics'] for row in blocks}
    seeds = sorted({row['seed'] for row in blocks})
    metrics = sorted({key for row in blocks for key in row['metrics']})
    for environment in ECOLOGIES:
        for name, weights in specifications:
            for metric in metrics:
                values = []
                for seed in seeds:
                    terms = [(weight, index[(environment + '/' + scenario, seed)].get(metric))
                             for scenario, weight in weights.items()]
                    if all(value is not None for _, value in terms):
                        values.append(sum(weight * value for weight, value in terms))
                stats = paired_summary(values) if values else dict(
                    seed_blocks=0, mean_difference=None, sample_sd=None, approximate_t95=None)
                rows.append(dict(environment=environment, contrast=name, metric=metric,
                    scenario_weights=weights, missing_seed_blocks=len(seeds)-len(values), **stats))
    return rows


def activation_checks(runs, design_rows):
    """Audit observed actions; a configured probability is not evidence of use."""
    expected_zero = {
        'disabled_v04': ('theft_attempts', 'raids', 'aid_transfers', 'defense_spending',
                         'verification_checks', 'spoofed_badges', 'combat_deaths'),
        'armed_peace': ('theft_attempts', 'raids', 'combat_deaths'),
        'demilitarized': ('theft_attempts', 'raids', 'defense_spending', 'combat_deaths'),
        'no_theft': ('theft_attempts',), 'no_raids': ('raids',),
        'productive_no_raids': ('raids',),
        'no_defense': ('defense_spending',), 'no_casualties': ('combat_deaths',),
        'unverified_badges': ('verification_checks',), 'no_spoofing': ('spoofed_badges',),
    }
    measured = ('aid_transfers', 'aid_food', 'theft_attempts', 'theft_successes',
                'stolen_food', 'raid_opportunities', 'raids', 'raid_successes',
                'raid_loot', 'combat_deaths', 'defense_spending', 'verification_checks',
                'verification_rejections', 'spoofed_badges', 'spoof_aid_food',
                'conflict_work_displacement')
    rows = []
    for cell in design_rows:
        selected = [r for r in runs if r['condition_id'] == cell['condition_id']]
        for metric in measured:
            values = [r['conflict_metrics'][metric] for r in selected]
            zero_expected = metric in expected_zero.get(cell['scenario'], ())
            total = sum(values)
            if zero_expected and total != 0:
                raise RuntimeError(f"disabled mechanism activated: {cell['condition_id']} {metric}")
            rows.append(dict(condition_id=cell['condition_id'], metric=metric,
                total=total, nonzero_world_runs=sum(v != 0 for v in values),
                world_runs=len(values), zero_control_expected=zero_expected,
                status='disabled_as_expected' if zero_expected else 'observed' if total else 'not_observed'))
    return rows


def run_panel(*, panel='mechanisms', seeds=12, horizon=30, workers=1):
    """Run every prespecified condition; no filtering by favorable outcomes."""
    from concurrent.futures import ProcessPoolExecutor
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon'), (workers, 'workers')):
        _integer(value, name)
    cells = design(panel)
    provenance = source_provenance()
    rotations = 3 if panel in ('institutions', 'ecology') else 1
    jobs = [(cell, seed, rotation, horizon, panel) for cell in cells
            for seed in range(seeds) for rotation in range(rotations)]
    if workers == 1:
        runs = [_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            runs = list(pool.map(_job, jobs, chunksize=3))
    if source_provenance() != provenance:
        raise RuntimeError('engine or analysis source changed during run; discard and rerun')
    if any(row['ledger']['balance'] != 0 for row in runs):
        raise RuntimeError('nonzero resource ledger balance')
    metrics = tuple(sorted({metric for row in runs for metric in row['metrics']}))
    summary = summarize_runs(runs, design_rows=cells, rotations=rotations, metrics=metrics)
    activations = activation_checks(runs, cells)
    report = dict(schema=SCHEMA, panel=panel, provenance=provenance, design=cells,
        independent_seeds=seeds, horizon=horizon, rotations=rotations,
        regime_assignments=regime_rotations() if panel == 'institutions' else [('resident_vote',)*3],
        world_runs=len(runs), metrics=metrics, runs=runs, activation_checks=activations,
        planned_contrasts=planned_contrasts(summary['seed_blocks'], panel), **summary,
        limits=[
            'Finite-horizon synthetic mechanism experiment, not empirical disproof or an ESS certificate',
            'Ancestry-like labels, ideology, organizations and badges are distinct social traits, not human races or genetic types',
            'Same seed and initial physical state do not guarantee identical subsequent random events after paths diverge',
            'No selection of favorable conditions; all prespecified cells and extinct sites are retained',
            'Zero-cost ablations are diagnostics, not plausible institutions or recommended policies',
            'Potential prey depletion and predator dependence require production/loot/population trajectories, not attack counts alone',
        ])
    if panel == 'institutions':
        report['initial_regime_comparisons'] = _regime_comparisons(summary['seed_blocks'])
    return report
