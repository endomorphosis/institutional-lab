"""Matched, seed-block gene/culture/institution competition assays.

Finite introduced-marker outcomes identify only the tested perturbations. They
are not evolutionarily stable strategy certificates or empirical regime rankings.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from .conflict_experiments import _integer, regime_rotations
from .multilevel import ECOLOGIES, REGIMES
from .strategic_experiments import _distribution_and_agency, _trajectory_diagnostics
from .stress_experiments import paired_summary

SCHEMA = 'institutional-lab/coevolution-experiments/v1'
PANELS = ('competition', 'introductions', 'institutions')
DEFAULT_SEEDS = 8
DEFAULT_HORIZON = 90


def competition_scenarios():
    """New bias weight removal is centered; legacy cooperation routes to culture."""
    no_genes = dict(genetic_strength=0., trait_genetic_weight=0.)
    no_learning = dict(attitude_learning=0., cultural_learning=0.,
                       ideology_learning=0., organization_learning=0.,
                       policy_cultural_learning=0.)
    return (('reference', {}), ('zero_genetic_expression', no_genes),
            ('zero_horizontal_cultural_learning', no_learning),
            ('both_zero', no_genes | no_learning),
            ('zero_institutional_imitation', {'institutional_learning': 0.}))


def introduction_scenarios():
    """Same-locus neutral tags, not a world-wide expression-off drift control."""
    return (
        ('neutral_help_marker', dict(channel='genetic', locus='ingroup_help', resident_value=0, value=0)),
        ('rare_help_allele', dict(channel='genetic', locus='ingroup_help', resident_value=0, value=1)),
        ('neutral_high_help_marker', dict(channel='genetic', locus='ingroup_help', resident_value=1, value=1)),
        ('rare_low_help_allele', dict(channel='genetic', locus='ingroup_help', resident_value=1, value=0)),
        ('neutral_hostility_marker', dict(channel='genetic', locus='outgroup_hostility', resident_value=0, value=0)),
        ('rare_hostility_allele', dict(channel='genetic', locus='outgroup_hostility', resident_value=0, value=1)),
        ('neutral_high_hostility_marker', dict(channel='genetic', locus='outgroup_hostility', resident_value=1, value=1)),
        ('rare_low_hostility_allele', dict(channel='genetic', locus='outgroup_hostility', resident_value=1, value=0)),
        ('neutral_cultural_marker', dict(channel='cultural', attitudes=(.5, .5, .5))),
        ('rare_cultural_bias', dict(channel='cultural', attitudes=(.75, .75, .5))),
        ('neutral_reverse_cultural_marker', dict(channel='cultural', attitudes=(.5, .5, .5))),
        ('rare_low_cultural_bias', dict(channel='cultural', attitudes=(.25, .25, .5))),
    )


def institution_scenarios():
    """Exit and institutional incentive proxies, identically applied to all rules."""
    cheap = dict(exit_probability=.1, exit_cost=0)
    return (('reference', {}), ('cheap_exit', cheap),
            ('costly_exit', dict(exit_probability=.1, exit_cost=4)),
            ('short_owner_horizon', cheap | dict(ownership_horizon=.2)),
            ('weak_accountability', cheap | dict(accountability=.1)),
            ('strong_accountability', cheap | dict(accountability=.9)))


def design(panel='competition'):
    if panel not in PANELS:
        raise ValueError('unknown coevolution experiment panel')
    menus = dict(competition=competition_scenarios, introductions=introduction_scenarios,
                 institutions=institution_scenarios)
    scenarios = menus[panel]()
    return [dict(condition_id=f'{environment}/{name}', environment=environment,
                 scenario=name, overrides={} if panel == 'introductions' else dict(values),
                 introduction=dict(values) if panel == 'introductions' else None,
                 matching_family=('common' if panel != 'introductions' else
                     values['locus'] + ':' + str(values['resident_value'])
                     if values['channel'] == 'genetic' else 'cultural:.5'))
            for environment in ECOLOGIES for name, values in scenarios]


def source_provenance():
    root = Path(__file__).resolve().parents[1]
    names = ('institutional_lab/coevolution.py', 'institutional_lab/strategic.py',
             'institutional_lab/conflict.py', 'institutional_lab/multilevel.py',
             'institutional_lab/coevolution_experiments.py',
             'institutional_lab/strategic_experiments.py',
             'institutional_lab/conflict_experiments.py',
             'institutional_lab/stress_experiments.py',
             'examples/generate_coevolution.py', 'docs/COEVOLUTION_EXPERIMENTS.md')
    files = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}
    encoded = json.dumps(files, sort_keys=True, separators=(',', ':')).encode()
    return dict(files_sha256=files, combined_sha256=hashlib.sha256(encoded).hexdigest())


def _numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _complete_mean(values):
    return mean(values) if values and all(_numeric(x) for x in values) else None


def paired_statistics(values, total_seeds):
    finite = [value for value in values if _numeric(value)]
    result = paired_summary(finite) if finite else dict(seed_blocks=0,
        mean_difference=None, sample_sd=None, approximate_t95=None)
    return result | dict(missing_seed_blocks=total_seeds - len(finite))


def summarize_blocks(runs, cells, rotations=3):
    """Validate the crossed matched design before forming independent blocks."""
    conditions = {cell['condition_id']: cell for cell in cells}
    if not conditions or len(conditions) != len(cells):
        raise ValueError('nonempty unique conditions required')
    grouped = defaultdict(list)
    for row in runs:
        if row['condition_id'] not in conditions:
            raise ValueError('unexpected condition')
        if type(row['seed']) is not int or row['seed'] < 0:
            raise ValueError('nonnegative integer seed required')
        if any(value is not None and not _numeric(value) for value in row['metrics'].values()):
            raise ValueError('metrics must be finite numeric values or explicit null')
        grouped[(row['condition_id'], row['seed'])].append(row)
    seeds_by_condition = {condition: {seed for c, seed in grouped if c == condition}
                          for condition in conditions}
    seeds = next(iter(seeds_by_condition.values()))
    if not seeds or any(values != seeds for values in seeds_by_condition.values()):
        raise ValueError('conditions require the same nonempty independent seed set')
    hashes = defaultdict(lambda: defaultdict(set))
    metrics = sorted({key for row in runs for key in row['metrics']})
    blocks = []
    for (condition, seed), rows in sorted(grouped.items()):
        if len(rows) != rotations or {row['rotation'] for row in rows} != set(range(rotations)):
            raise ValueError('one of every assignment rotation required per seed and condition')
        environment = conditions[condition]['environment']
        for row in rows:
            for field in ('initial_state_hash', 'initial_identity_hash', 'initial_trait_hash'):
                value = row.get(field)
                if not isinstance(value, str) or not value:
                    raise ValueError('missing initial-state matching hash: ' + field)
                family = conditions[condition].get('matching_family', 'common') if field == 'initial_trait_hash' else 'common'
                hashes[(environment, seed, family)][field].add(value)
        blocks.append(dict(condition_id=condition, seed=seed,
            metrics={key: _complete_mean([row['metrics'].get(key) for row in rows])
                     for key in metrics}))
    if any(len(values) != 1 for group in hashes.values() for values in group.values()):
        raise ValueError('physical, identity and latent traits must match before interventions')
    levels = [dict(condition_id=condition,
        metrics={key: dict(mean=_complete_mean([b['metrics'][key] for b in blocks
                                              if b['condition_id'] == condition]),
                          missing_seed_blocks=sum(b['metrics'][key] is None for b in blocks
                                                  if b['condition_id'] == condition))
                 for key in metrics}) for condition in conditions]
    return dict(seed_blocks=blocks, condition_means=levels, metrics=metrics,
                independent_seed_ids=sorted(seeds),
                analysis_unit='independent seed; rotations, sites, people and ticks are not replicates')


def planned_comparisons(blocks, panel):
    index = {(block['condition_id'], block['seed']): block['metrics'] for block in blocks}
    seeds = sorted({block['seed'] for block in blocks})
    metrics = sorted({key for block in blocks for key in block['metrics']})
    if panel == 'competition':
        pairs = [(name, 'reference') for name, _ in competition_scenarios() if name != 'reference']
    elif panel == 'introductions':
        pairs = [('rare_help_allele', 'neutral_help_marker'),
                 ('rare_low_help_allele', 'neutral_high_help_marker'),
                 ('rare_hostility_allele', 'neutral_hostility_marker'),
                 ('rare_low_hostility_allele', 'neutral_high_hostility_marker'),
                 ('rare_cultural_bias', 'neutral_cultural_marker'),
                 ('rare_low_cultural_bias', 'neutral_reverse_cultural_marker')]
    elif panel == 'institutions':
        pairs = [('cheap_exit', 'reference'), ('costly_exit', 'cheap_exit'),
                 ('short_owner_horizon', 'cheap_exit'),
                 ('weak_accountability', 'cheap_exit'), ('strong_accountability', 'cheap_exit'),
                 ('strong_accountability', 'weak_accountability')]
    else:
        raise ValueError('unknown panel')
    rows = []
    for environment in ECOLOGIES:
        for treatment, baseline in pairs:
            for metric in metrics:
                values = []
                for seed in seeds:
                    a = index[(environment + '/' + treatment, seed)].get(metric)
                    b = index[(environment + '/' + baseline, seed)].get(metric)
                    values.append(a - b if _numeric(a) and _numeric(b) else None)
                rows.append(dict(environment=environment, treatment=treatment, baseline=baseline,
                    metric=metric, direction='treatment minus matched baseline',
                    **paired_statistics(values, len(seeds))))
    return rows


def institution_summary(blocks):
    """Intent-to-treat site outcomes, not survivors reclassified by copied rule."""
    conditions = sorted({block['condition_id'] for block in blocks})
    metrics = sorted({key.split('.', 2)[2] for block in blocks for key in block['metrics']
                      if key.startswith('regime.')})
    levels, contrasts = [], []
    for condition in conditions:
        selected = [block for block in blocks if block['condition_id'] == condition]
        for metric in metrics:
            for regime in REGIMES:
                values = [block['metrics'].get(f'regime.{regime}.{metric}') for block in selected]
                levels.append(dict(condition_id=condition, initial_regime=regime, metric=metric,
                    mean=_complete_mean(values), missing_seed_blocks=sum(v is None for v in values)))
            for rival in REGIMES[1:]:
                values = []
                for block in selected:
                    a = block['metrics'].get(f'regime.{rival}.{metric}')
                    b = block['metrics'].get(f'regime.neo_monarchy.{metric}')
                    values.append(a - b if _numeric(a) and _numeric(b) else None)
                contrasts.append(dict(condition_id=condition, metric=metric,
                    contrast=rival + '_minus_neo_monarchy', **paired_statistics(values, len(selected))))
    return dict(initial_regime_levels=levels, initial_regime_comparisons=contrasts)


def activation_checks(runs, cells):
    expected = {
        'zero_genetic_expression': ('coevolution.genetic_expression_l1',),
        'zero_horizontal_cultural_learning': ('coevolution.cultural_copies', 'strategic.policy_copies'),
        'both_zero': ('coevolution.genetic_expression_l1', 'coevolution.cultural_copies', 'strategic.policy_copies'),
        'zero_institutional_imitation': ('institutional_adoptions',),
    }
    names = sorted({key for row in runs for key in row['metrics']
                    if key.startswith(('coevolution.', 'conflict.', 'strategic.'))} |
                   {'institutional_adoptions'})
    rows = []
    for cell in cells:
        selected = [row for row in runs if row['condition_id'] == cell['condition_id']]
        for name in names:
            values = [row['metrics'].get(name) for row in selected]
            if not all(_numeric(value) for value in values):
                raise ValueError('missing or invalid activation metric: ' + name)
            zero_expected = name in expected.get(cell['scenario'], ())
            if zero_expected and any(value != 0 for value in values):
                raise RuntimeError('disabled channel activated: ' + cell['condition_id'] + ' ' + name)
            total = sum(values)
            rows.append(dict(condition_id=cell['condition_id'], metric=name, total=total,
                world_runs=len(selected), nonzero_world_runs=sum(value != 0 for value in values),
                zero_control_expected=zero_expected,
                status='disabled_as_expected' if zero_expected else 'observed' if total else 'not_observed'))
    return rows


def _world_metrics(result):
    societies = result['societies']
    metrics = {'population': result['final_population']}
    for name in ('births', 'deaths', 'offspring_matured', 'group_extinctions',
                 'food_supply_generated', 'food_consumed', 'maintenance_need',
                 'extraction_shortfall', 'institutional_adoptions', 'institutional_descendants'):
        metrics[name] = sum(society[name] for society in societies)
    metrics['nutrition_fraction'] = (metrics['food_consumed'] / metrics['maintenance_need']
                                      if metrics['maintenance_need'] else None)
    for prefix, key in (('coevolution.', 'coevolution_metrics'), ('conflict.', 'conflict_metrics'),
                        ('strategic.', 'strategic_metrics')):
        metrics.update({prefix + name: value for name, value in result[key].items() if _numeric(value)})
    diagnostics, trajectory = _trajectory_diagnostics(result)
    metrics.update(diagnostics)
    distribution, histogram = _distribution_and_agency(result)
    metrics.update(distribution)
    population = result['final_population']
    living_ids = [p['pid'] for p in result['individuals'] if p['alive']]
    for locus, counts in result['trait_counts'].items():
        metrics['trait.' + locus + '.allele_one_count'] = counts['1']
        metrics['trait.' + locus + '.allele_one_frequency'] = counts['1'] / population if population else None
    for attitude in ('ingroup_help', 'outgroup_hostility', 'verification'):
        metrics['culture.' + attitude + '.mean_attitude'] = (
            mean(result['attitudes'][pid][attitude] for pid in living_ids) if living_ids else None)
    for axis in ('ideology', 'organization'):
        metrics.update({'social.' + axis + '.' + key + '.count': value
                        for key, value in result['final_identity_counts'][axis].items()})
    metrics['founder_direct_offspring'] = sum(row['offspring'] for row in result['lineage_success'])
    metrics['founder_direct_matured_offspring'] = sum(row['matured_offspring'] for row in result['lineage_success'])
    defined = [row for row in result['selection_decomposition'] if row.get('residual') is not None]
    metrics['selection_defined_rows'] = len(defined)
    metrics['selection_max_absolute_residual'] = max([abs(row['residual']) for row in defined], default=0.)
    final_people = result['individuals']
    for society in societies:
        si, regime = society['society'], society['initial_regime']
        for name in ('population', 'births', 'deaths', 'offspring_matured', 'group_extinctions',
                     'food_supply_generated', 'food_consumed', 'maintenance_need',
                     'institutional_adoptions', 'institutional_descendants'):
            metrics[f'regime.{regime}.{name}'] = society[name]
        metrics[f'regime.{regime}.final_occupied_lineage_sites'] = sum(
            s['institution_lineage'] == si and s['population'] > 0 for s in societies)
        metrics[f'regime.{regime}.final_private_food'] = sum(
            person['food'] for person in final_people if person['alive'] and person['society'] == si)
        metrics[f'regime.{regime}.population_time_per_founder'] = sum(
            row['population'] for row in result['group_trajectories']
            if result['groups'][row['group']]['society'] == si) / society['initial_population']
    return metrics, trajectory, histogram


def _job(job):
    from .coevolution import CoevolutionConfig, CoevolutionWorld
    cell, seed, rotation, horizon, panel = job
    common = dict(environment=cell['environment'], horizon=horizon, trace=True,
        defection_temptation=5, exit_probability=0., institutional_learning=.1,
        institutional_mutation=0.)
    if panel == 'introductions':
        common.update(genetic_mutation=0., cultural_mutation=0., trait_mutation=0.,
                      attitude_mutation=0., ideology_innovation=0.,
                      ideology_preferences_enabled=False)
    config = CoevolutionConfig(**(common | cell['overrides']))
    founders = 3 * config.groups_per_society * config.founders_per_group
    overrides = (dict(loci=dict(ingroup_help=0, outgroup_hostility=0),
                      attitudes={pid: (.5, .5, .5) for pid in range(founders)})
                 if panel == 'introductions' else None)
    if panel == 'introductions' and cell['introduction']['channel'] == 'genetic':
        overrides['loci'][cell['introduction']['locus']] = cell['introduction']['resident_value']
    world = CoevolutionWorld(seed=seed, config=config, regimes=regime_rotations()[rotation],
                              trait_override=overrides)
    introduction_pid = seed % founders
    if panel == 'introductions':
        spec = cell['introduction']
        if spec['channel'] == 'genetic':
            world.introduce_trait(introduction_pid, spec['locus'], spec['value'], label='focal')
        else:
            world.introduce_culture(introduction_pid, attitudes=spec['attitudes'], label='focal')
    for _ in range(horizon):
        world.step()
    result = world.report()
    metrics, trajectory, histogram = _world_metrics(result)
    for attitude in ('ingroup_help', 'outgroup_hostility', 'verification'):
        metrics['phenotype.' + attitude + '.mean'] = (
            mean(world.phenotype(p.pid)[attitude] for p in world.living()) if world.living() else None)
    final_group_cultures = [dict(group=group, society=record['society'],
        identity_counts={axis: {str(value): sum(person['alive'] and person['group'] == group and
            result['identities'][person['pid']][axis] == value for person in result['individuals'])
            for value in range(4)} for axis in ('ancestry', 'ideology', 'organization')},
        strategy_counts={strategy: sum(person['alive'] and person['group'] == group and
            person['culture'] == strategy for person in result['individuals'])
            for strategy in ('C', 'F', 'D', 'E')}) for group, record in enumerate(result['groups'])]
    row = dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
        initial_state_hash=result['initial_state_hash'], initial_identity_hash=result['initial_identity_hash'],
        initial_trait_hash=result['initial_trait_hash'], metrics=metrics, config=result['config'],
        ledger=result['ledger'], societies=result['societies'], groups=result['groups'],
        world_trajectory=trajectory, private_food_histogram=histogram,
        initial_trait_counts=result['initial_trait_counts'], trait_counts=result['trait_counts'],
        trait_ledger=result['trait_ledger'], founder_reproduction=result['lineage_success'],
        final_identity_counts=result['final_identity_counts'], final_group_cultures=final_group_cultures)
    if panel == 'introductions':
        row['introductions'] = result['introductions']
        row['introduction_outcomes'] = result['introduction_outcomes']
        # The engine's same-locus origin-marker schema is parsed below, never
        # approximated by allele frequency or genealogical descendants.
        diagnostics, marker_path = introduction_diagnostics(result, introduction_pid)
        row['metrics'].update(diagnostics)
        row['marker_trajectory'] = marker_path
    if seed == 0 and rotation == 0:
        row['exemplar'] = {key: result[key] for key in (
            'trait_events', 'selection_decomposition', 'lineage_success',
            'coevolution_metrics', 'conflict_events', 'strategic_events')}
    return row


def introduction_diagnostics(result, pid):
    """Exact-zero loss; global extinction is a competing event, not fixation.

    Cultural mass is fractional. No threshold rounds a tiny positive influence
    into extinction, nor treats influence on one person as one full carrier.
    """
    intros = result['introductions']
    if len(intros) != 1 or intros[0]['pid'] != pid or intros[0]['label'] != 'focal':
        raise ValueError('exactly one prespecified focal introduction required')
    intro = intros[0]
    path = [row for row in result['introduction_trajectories'] if row['label'] == 'focal']
    horizon = result['config']['horizon']
    if [row['tick'] for row in path] != list(range(horizon + 1)):
        raise ValueError('introduction path must include tick zero through horizon')
    for row in path:
        n, mass = row['population'], row['marker_mass']
        if not _numeric(n) or n < 0 or not _numeric(mass) or not 0 <= mass <= n + 1e-10:
            raise ValueError('invalid origin-marker population or mass')
        expected = mass / n if n else None
        if row['marker_frequency'] != expected:
            raise ValueError('marker frequency denominator mismatch')
        local_n, local_mass = row['focal_group_population'], row['focal_group_marker_mass']
        if not _numeric(local_n) or not 0 <= local_n <= n or not _numeric(local_mass) or not 0 <= local_mass <= min(local_n, mass) + 1e-10:
            raise ValueError('invalid focal-group marker mass or population')
        if row['focal_group_marker_frequency'] != (local_mass / local_n if local_n else None):
            raise ValueError('local marker frequency denominator mismatch')
        if 'by_group' in row and (sum(group['population'] for group in row['by_group']) != n or
                not math.isclose(sum(group['marker_mass'] for group in row['by_group']), mass, abs_tol=1e-10)):
            raise ValueError('group marker rows do not conserve global population/mass')
        if intro['channel'] == 'genetic' and int(mass) != mass:
            raise ValueError('genetic locus marker mass must be integral')
    initial, final = path[0], path[-1]
    if initial['marker_mass'] != 1 or intro['tick'] != 0:
        raise ValueError('one founder must be introduced at tick zero')
    extinction = next((row['tick'] for row in path if row['population'] == 0), None)
    loss = next((row['tick'] for row in path if row['marker_mass'] == 0 and row['population'] > 0), None)
    fixation = next((row['tick'] for row in path if row['population'] > 0 and
                     row['marker_mass'] == row['population']), None)
    local_extinction = next((row['tick'] for row in path if row['focal_group_population'] == 0), None)
    local_fixation = next((row['tick'] for row in path if row['focal_group_population'] > 0 and
                          row['focal_group_marker_mass'] == row['focal_group_population']), None)
    # Marker loss is absorbing with no incoming tagged origin. It is a separate
    # competing event if observed before a later whole-world extinction.
    fate = ('loss' if loss is not None and (extinction is None or loss < extinction) else
            'world_extinction' if extinction is not None else
            'fixation' if fixation is not None else 'right_censored')
    metrics = dict(
        introduction_initial_mass=initial['marker_mass'],
        introduction_initial_global_frequency=initial['marker_frequency'],
        introduction_initial_local_frequency=initial['focal_group_marker_frequency'],
        introduction_final_mass=final['marker_mass'],
        introduction_final_frequency=final['marker_frequency'],
        introduction_mass_change=final['marker_mass'] - initial['marker_mass'],
        introduction_mass_time=sum(row['marker_mass'] for row in path[1:]),
        introduction_max_mass=max(row['marker_mass'] for row in path),
        introduction_origin_offspring=final['origin_offspring'],
        introduction_origin_matured_offspring=final['origin_matured_offspring'],
        introduction_world_extinct=int(extinction is not None),
        introduction_focal_group_extinct=int(local_extinction is not None),
        introduction_fate_loss=int(fate == 'loss'),
        introduction_fate_world_extinction=int(fate == 'world_extinction'),
        introduction_fate_fixation=int(fate == 'fixation'),
        introduction_fate_right_censored=int(fate == 'right_censored'),
        introduction_local_fixation_observed=int(local_fixation is not None),
        introduction_global_fixation_observed=int(fixation is not None),
        introduction_final_positive_mass=int(final['marker_mass'] > 0),
    )
    return metrics, path


def validate_introduction_matching(runs, cells):
    """Equal pre-introduction resources/traits, not just equal mutant counts."""
    families = {cell['condition_id']: cell['matching_family'] for cell in cells}
    starts = defaultdict(set)
    for row in runs:
        intro = row['introductions'][0]
        fields = ('tick', 'pid', 'group', 'society', 'age', 'food', 'offspring',
                  'matured_offspring', 'genome_before', 'attitudes_before',
                  'ideology_before', 'strategy_before')
        key = (row['condition_id'].split('/')[0], row['seed'], row['rotation'],
               families[row['condition_id']])
        starts[key].add(json.dumps({name: intro[name] for name in fields}, sort_keys=True))
    if any(len(values) != 1 for values in starts.values()):
        raise ValueError('mutant and neutral marker have unequal pre-introduction states')
    return dict(matched_background_seed_assignment_blocks=len(starts),
                pre_introduction_states_equal=True)


def run_panel(*, panel='competition', seeds=DEFAULT_SEEDS, horizon=DEFAULT_HORIZON, workers=1):
    from concurrent.futures import ProcessPoolExecutor
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon'), (workers, 'workers')):
        _integer(value, name)
    cells = design(panel)
    provenance = source_provenance()
    jobs = [(cell, seed, rotation, horizon, panel) for cell in cells
            for seed in range(seeds) for rotation in range(3)]
    if workers == 1:
        runs = [_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            runs = list(pool.map(_job, jobs, chunksize=1))
    if source_provenance() != provenance:
        raise RuntimeError('source changed during run; discard and rerun')
    if any(row['ledger']['balance'] != 0 for row in runs):
        raise RuntimeError('resource ledger imbalance')
    summary = summarize_blocks(runs, cells)
    matching = validate_introduction_matching(runs, cells) if panel == 'introductions' else None
    return dict(schema=SCHEMA, panel=panel, provenance=provenance, design=cells,
        design_sha256=hashlib.sha256(json.dumps(cells, sort_keys=True).encode()).hexdigest(),
        independent_seeds=seeds, horizon=horizon, rotations=3, world_runs=len(runs),
        regime_assignments=regime_rotations(), runs=runs, introduction_matching=matching,
        paired_comparisons=planned_comparisons(summary['seed_blocks'], panel),
        activation_checks=activation_checks(runs, cells),
        **institution_summary(summary['seed_blocks']), **summary,
        limits=[
            'Synthetic finite-horizon pilot; no empirical political ranking or ESS certificate',
            'Only prespecified introduced mutants are tested; untested strategies remain open',
            'Seed blocks, not sites/rotations/ticks/people, determine uncertainty',
            'Approximate t intervals describe model seed variation; no multiplicity adjustment',
            'Same initial states do not synchronize subsequent random draws after paths diverge',
            'Biological offspring, cultural influence and institutional imitation are distinct outcomes',
            'Population and resource metrics are not a complete or normative human-welfare function',
            'Neutral marker baselines preserve resident phenotype rules; no 1/N fixation assumption',
            'Initial regimes define intent-to-treat sites even when institutional imitation occurs',
        ])
