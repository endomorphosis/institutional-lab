"""Source-frozen, matched synthetic v0.9 social-trait pilot.

Research loci are invented model variables, not human genes or ethnic types.
A seed block (not a person, site, tick, or rotation) is the analysis unit.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
from statistics import mean
import time

from .coevolution_experiments import (
    _numeric, _world_metrics, institution_summary, paired_statistics, summarize_blocks,
)
from .conflict_experiments import _integer, regime_rotations
from .multilevel import ECOLOGIES

SCHEMA = 'institutional-lab/social-genetics-experiments/v1'
PANELS = ('expression', 'introductions')
DEFAULT_SEEDS = 8
DEFAULT_HORIZON = 60
PRIMARY_METRICS = ('population', 'births', 'offspring_matured', 'deaths',
                   'nutrition_fraction', 'founder_direct_matured_offspring')
INTRODUCTION_METRICS = ('introduction_final_mass', 'introduction_mass_time',
    'introduction_origin_offspring', 'introduction_origin_matured_offspring',
    'introduction_origin_alive', 'introduction_fate_loss',
    'introduction_fate_world_extinction', 'introduction_fate_fixation',
    'introduction_fate_right_censored')


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def expression_scenarios():
    return tuple((name, {'social_expression': mode}) for name, mode in (
        ('no_expression', 'off'), ('individual_only', 'individual'),
        ('state_only', 'state'), ('both', 'both')))


def introduction_scenarios():
    rows = []
    for locus in ('exploitation', 'resistance'):
        for resident, value, direction in ((0, 1, 'high'), (1, 0, 'low')):
            common = dict(locus=locus, resident_value=resident)
            rows.extend(((f'neutral_{direction}_{locus}', common | dict(value=resident)),
                         (f'rare_{direction}_{locus}', common | dict(value=value))))
    return tuple(rows)


def design(panel='expression'):
    if panel not in PANELS:
        raise ValueError('unknown social genetics experiment panel')
    menu = expression_scenarios() if panel == 'expression' else introduction_scenarios()
    return [dict(condition_id=f'{environment}/{name}', environment=environment,
                 scenario=name, overrides=dict(spec) if panel == 'expression' else {},
                 introduction=dict(spec) if panel == 'introductions' else None,
                 matching_family='common' if panel == 'expression' else
                    spec['locus'] + ':' + str(spec['resident_value']))
            for environment in ECOLOGIES for name, spec in menu]


def retention_protocol():
    return dict(format='gzip JSONL, deterministic gzip mtime=0, one row per world',
        all_worlds=['seed/config/intervention/rotation', 'pre-intervention matching hashes',
            'final full-report SHA256', 'resource and social trait ledgers',
            'new social event count/numeric aggregates and event-stream SHA256',
            'biological, cultural and institutional metrics',
            'same-locus origin path for introduction worlds',
            'founder outcomes by initial social genotype'],
        audit_selection='seed == 0 and rotation == 0 in every condition, fixed before outcomes',
        audit_retains=['complete new social trait events', 'complete new social behavioral events and new fields on political participation',
                       'complete new social selection decomposition'],
        deliberately_not_retained='all-world legacy political/conflict history; reproducible from frozen source and seed',
        replay_selection='final seed, rotation 2, scarce/both and scarce/rare_high_resistance',
        max_compressed_part_bytes=30_000_000, intended_total_bytes_below=50_000_000)


def source_provenance():
    root = Path(__file__).resolve().parents[1]
    names = ('institutional_lab/__init__.py', 'institutional_lab/social_genetics.py',
             'institutional_lab/social_genetics_experiments.py',
             'institutional_lab/resistance.py', 'institutional_lab/coevolution.py',
             'institutional_lab/strategic.py', 'institutional_lab/conflict.py',
             'institutional_lab/multilevel.py', 'institutional_lab/coevolution_experiments.py',
             'institutional_lab/strategic_experiments.py',
             'institutional_lab/conflict_experiments.py',
             'institutional_lab/stress_experiments.py',
             'docs/SOCIAL_GENETICS_EXPERIMENTS.md',
             'tests/test_social_genetics_experiments.py')
    files = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}
    return dict(files_sha256=files, combined_sha256=_hash(files))


def planned_comparisons(blocks, panel):
    if panel not in PANELS:
        raise ValueError('unknown panel')
    index = {(b['condition_id'], b['seed']): b['metrics'] for b in blocks}
    seeds = sorted({b['seed'] for b in blocks})
    metrics = sorted({key for b in blocks for key in b['metrics']})
    if panel == 'expression':
        pairs = [('individual_only', 'no_expression'), ('state_only', 'no_expression'),
                 ('both', 'no_expression'), ('both', 'individual_only'),
                 ('both', 'state_only')]
    else:
        pairs = [(name, name.replace('rare_', 'neutral_', 1))
                 for name, _ in introduction_scenarios() if name.startswith('rare_')]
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
                    metric=metric, primary=metric in PRIMARY_METRICS or
                        panel == 'introductions' and metric in INTRODUCTION_METRICS,
                    direction='treatment minus matched baseline',
                    **paired_statistics(values, len(seeds))))
    return rows


def expression_interactions(blocks):
    """Factorial difference-in-differences, not an independent extra treatment."""
    index = {(b['condition_id'], b['seed']): b['metrics'] for b in blocks}
    seeds = sorted({b['seed'] for b in blocks})
    metrics = sorted({key for b in blocks for key in b['metrics']})
    rows = []
    for environment in ECOLOGIES:
        for metric in metrics:
            diffs = []
            for seed in seeds:
                values = [index[(environment + '/' + scenario, seed)].get(metric)
                          for scenario in ('both', 'individual_only', 'state_only', 'no_expression')]
                diffs.append(values[0] - values[1] - values[2] + values[3]
                             if all(_numeric(v) for v in values) else None)
            rows.append(dict(environment=environment, metric=metric,
                contrast='both - individual_only - state_only + no_expression',
                **paired_statistics(diffs, len(seeds))))
    return rows


def _event_aggregates(events):
    counts = Counter(event.get('event', 'unspecified') for event in events)
    totals = defaultdict(float)
    # IDs/ticks are not additive scientific quantities. Keep only monetary and
    # count-like numeric names, not probabilities or recipient classifications.
    for event in events:
        for key in ('cost', 'food', 'amount', 'harm', 'blocked', 'spent', 'paid'):
            if _numeric(event.get(key)):
                totals[event.get('event', 'unspecified') + '.' + key] += event[key]
    return dict(counts=dict(sorted(counts.items())), numeric_totals=dict(sorted(totals.items())),
                sha256=_hash(events), records=len(events))


def social_introduction_diagnostics(path, horizon):
    """Exact-zero locus-origin loss with global extinction as competing event."""
    if [row['tick'] for row in path] != list(range(horizon + 1)):
        raise ValueError('introduction path must span tick zero through horizon')
    for row in path:
        n, mass = row['population'], row['marker_mass']
        if type(n) is not int or type(mass) is not int or not 0 <= mass <= n:
            raise ValueError('invalid integer locus-origin population/mass')
        if row['marker_frequency'] != (mass / n if n else None):
            raise ValueError('origin frequency denominator mismatch')
        local_n, local_mass = row['focal_group_population'], row['focal_group_marker_mass']
        if (type(local_n) is not int or type(local_mass) is not int or
                not 0 <= local_n <= n or not 0 <= local_mass <= min(local_n, mass)):
            raise ValueError('invalid focal-group origin population/mass')
        if row['focal_group_marker_frequency'] != (local_mass / local_n if local_n else None):
            raise ValueError('local origin frequency denominator mismatch')
    if path[0]['marker_mass'] != 1:
        raise ValueError('one initial tagged locus copy required')
    final = path[-1]
    loss = next((row['tick'] for row in path if row['population'] > 0 and row['marker_mass'] == 0), None)
    extinction = next((row['tick'] for row in path if row['population'] == 0), None)
    fixation = next((row['tick'] for row in path if row['population'] > 0 and row['marker_mass'] == row['population']), None)
    fate = ('loss' if loss is not None and (extinction is None or loss < extinction) else
            'world_extinction' if extinction is not None else
            'fixation' if fixation is not None else 'right_censored')
    return dict(introduction_initial_global_frequency=path[0]['marker_frequency'],
        introduction_initial_local_frequency=path[0]['focal_group_marker_frequency'],
        introduction_final_local_frequency=final['focal_group_marker_frequency'],
        introduction_final_mass=final['marker_mass'],
        introduction_final_frequency=final['marker_frequency'],
        introduction_mass_time=sum(row['marker_mass'] for row in path[1:]),
        introduction_origin_offspring=final['origin_offspring'],
        introduction_origin_matured_offspring=final['origin_matured_offspring'],
        introduction_origin_alive=int(final['origin_alive']),
        introduction_world_extinct=int(extinction is not None),
        **{'introduction_fate_' + name: int(fate == name) for name in
           ('loss', 'world_extinction', 'fixation', 'right_censored')})


def validate_matching(runs, cells):
    families = {c['condition_id']: c['matching_family'] for c in cells}
    social_hashes, introductions, political_hashes = defaultdict(set), defaultdict(set), defaultdict(set)
    for row in runs:
        key = (row['condition_id'].split('/')[0], row['seed'], row['rotation'],
               families[row['condition_id']])
        social_hashes[(key[0], key[1], key[3])].add(row['initial_social_trait_hash'])
        political_hashes[(key[0], key[1])].add(row['initial_political_hash'])
        if row.get('introduction'):
            introductions[key].add(row['pre_introduction_hash'])
    if any(len(values) != 1 for values in political_hashes.values()):
        raise ValueError('political starting states differ across matched conditions')
    if any(len(values) != 1 for values in social_hashes.values()):
        raise ValueError('social genomes differ before matched intervention')
    if any(len(values) != 1 for values in introductions.values()):
        raise ValueError('focal pre-introduction backgrounds differ')
    return dict(social_background_blocks=len(social_hashes),
                introduction_background_blocks=len(introductions),
                pre_intervention_backgrounds_equal=True)


def focal_founder(seed, rotation, founders_per_society=12):
    """Every seed covers all three sites and initial regimes, no extra worlds."""
    return ((seed + rotation) % 3) * founders_per_society + (seed * 5) % founders_per_society


def _base_config(cell, horizon, panel):
    from .social_genetics import SocialGeneticsConfig
    common = dict(environment=cell['environment'], horizon=horizon, trace=True,
        defection_temptation=5, exit_probability=0., institutional_learning=.1,
        institutional_mutation=0., social_expression='both', social_linkage='linked')
    if panel == 'introductions':
        common.update(social_mutation=0., genetic_mutation=0., trait_mutation=0.,
            cultural_mutation=0., attitude_mutation=0., ideology_innovation=0.)
    return SocialGeneticsConfig(**(common | cell['overrides']))


def _job(job):
    """Return one compact row; large legacy history dies with this worker job."""
    from .social_genetics import SocialGeneticsWorld
    cell, seed, rotation, horizon, panel = job
    config = _base_config(cell, horizon, panel)
    spec = cell['introduction']
    overrides = {'loci': {spec['locus']: spec['resident_value']}} if spec else None
    world = SocialGeneticsWorld(seed=seed, config=config,
        regimes=regime_rotations()[rotation], social_trait_override=overrides)
    pre_hash = pre_state = None
    if spec:
        pid = focal_founder(seed, rotation, config.groups_per_society * config.founders_per_group)
        person = world.people[pid]
        pre_state = dict(person=dict(vars(person)), social_genome=dict(world.social_genomes[pid]),
            genome=dict(world.genomes[pid]), attitude=dict(world.attitudes[pid]),
            identity=dict(vars(world.identities[pid])), political_state=dict(world.political_states[pid]))
        pre_hash = _hash(pre_state)
        world.introduce_social_trait(pid, spec['locus'], spec['value'], label='focal')
    for _ in range(horizon):
        world.step()
    result = world.report()
    metrics, _, _ = _world_metrics(result)
    metrics.update({'social.' + key: value for key, value in result['social_metrics'].items()
                    if _numeric(value)})
    metrics.update({'resistance.' + key: value for key, value in result['resistance_metrics'].items()
                    if _numeric(value)})
    living = world.living()
    for key in ('grievance', 'resistance_norm'):
        metrics['political_culture.' + key + '.mean'] = (
            mean(world.political_states[p.pid][key] for p in living) if living else None)
    population = result['final_population']
    for locus, counts in result['social_trait_counts'].items():
        metrics[f'social_trait.{locus}.allele_one_count'] = counts['1']
        metrics[f'social_trait.{locus}.allele_one_frequency'] = counts['1'] / population if population else None
    selection = result['social_selection_decomposition']
    for locus in result['social_trait_counts']:
        defined = [r for r in selection if r['locus'] == locus and r.get('residual') is not None]
        for key in ('selection', 'survival_selection', 'reproduction_selection',
                    'sampling_transmission', 'mutation_transmission'):
            metrics[f'social_selection.{locus}.{key}_sum'] = sum(r[key] for r in defined)
        metrics[f'social_selection.{locus}.max_abs_residual'] = max(
            (abs(r['residual']) for r in defined), default=0.)
    events = result.get('social_events', [])
    social_political_events = [event for event in result['resistance_events']
                               if any(key.startswith('social_') for key in event)]
    founder_outcomes = []
    initial_genomes = world.initial_social_genomes
    for locus in result['social_trait_counts']:
        for allele in (0, 1):
            founders = [world.people[pid] for pid, genome in initial_genomes.items()
                        if genome[locus] == allele]
            founder_outcomes.append(dict(locus=locus, allele=allele, founders=len(founders),
                surviving=sum(p.alive for p in founders),
                parenthood_events=sum(p.offspring for p in founders),
                matured_parenthood_events=sum(p.matured_offspring for p in founders)))
    row = dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
        initial_state_hash=result['initial_state_hash'], initial_identity_hash=result['initial_identity_hash'],
        initial_trait_hash=result['initial_trait_hash'],
        initial_social_trait_hash=result['initial_social_trait_hash'],
        initial_political_hash=result['initial_political_hash'],
        metrics=metrics, config=result['config'], ledger=result['ledger'],
        social_trait_ledger=result['social_trait_ledger'],
        initial_social_trait_counts=result['initial_social_trait_counts'],
        final_social_trait_counts=result['social_trait_counts'],
        founder_social_genotype_outcomes=founder_outcomes,
        social_event_aggregate=_event_aggregates(events),
        social_trait_event_aggregate=_event_aggregates(result['social_trait_events']),
        social_political_event_aggregate=_event_aggregates(social_political_events),
        full_report_sha256=_hash(result), introduction=spec,
        pre_introduction_hash=pre_hash, pre_introduction_state=pre_state, focal_pid=pid if spec else None)
    if spec:
        path = [r for r in result['social_introduction_trajectories'] if r['label'] == 'focal']
        row['introduction_path'] = path
        metrics.update(social_introduction_diagnostics(path, horizon))
    if seed == 0 and rotation == 0:
        row['audit'] = dict(social_trait_events=result['social_trait_events'],
            social_events=events, social_political_events=social_political_events,
            social_selection_decomposition=selection)
    return row


def activation_checks(runs, cells):
    """Counters are checked even if a demographic effect is statistically unclear."""
    output = []
    for cell in cells:
        selected = [r for r in runs if r['condition_id'] == cell['condition_id']]
        keys = sorted({key for row in selected for key in row['metrics'] if key.startswith('social.')})
        for key in keys:
            values = [row['metrics'].get(key) for row in selected]
            if not all(_numeric(value) for value in values):
                raise ValueError('invalid social activation metric: ' + key)
            mode = cell['overrides'].get('social_expression', 'both')
            suffix = key.removeprefix('social.')
            disabled = ((suffix.startswith('individual_') and mode in ('off', 'state')) or
                        ((suffix.startswith('state_') or suffix.startswith('resistance_')) and
                         mode in ('off', 'individual')))
            if disabled and any(value != 0 for value in values):
                raise RuntimeError('disabled social channel activated: ' + key)
            output.append(dict(condition_id=cell['condition_id'], metric=key,
                disabled_expected=disabled, total=sum(values), nonzero_worlds=sum(value != 0 for value in values),
                worlds=len(selected)))
    return output


def validate_accounting(runs):
    """Recompute conservation from retained values, not reported status alone."""
    maximum_residual = 0.
    for row in runs:
        ledger = row['ledger']
        if (ledger['balance'] != 0 or ledger['initial'] + ledger['renewable_input'] -
                ledger['remaining'] - sum(ledger['outflows'].values()) != 0):
            raise RuntimeError('resource accounting imbalance')
        for locus, counts in row['final_social_trait_counts'].items():
            event = row['social_trait_ledger'][locus]
            for allele in (0, 1):
                opposite = 1 - allele
                expected = (row['initial_social_trait_counts'][locus][str(allele)] +
                    event[f'birth_inherited_{allele}'] +
                    event[f'mutation_{opposite}_to_{allele}'] -
                    event[f'mutation_{allele}_to_{opposite}'] - event[f'deaths_{allele}'] +
                    event[f'intervention_{opposite}_to_{allele}'] -
                    event[f'intervention_{allele}_to_{opposite}'])
                if expected != counts[str(allele)]:
                    raise RuntimeError('social trait census does not close')
            if sum(counts.values()) != row['metrics']['population']:
                raise RuntimeError('social trait count population denominator mismatch')
        for key, value in row['metrics'].items():
            if key.startswith('social_selection.') and key.endswith('.max_abs_residual'):
                maximum_residual = max(maximum_residual, value)
                if not _numeric(value) or value > 1e-10:
                    raise RuntimeError('social selection identity residual')
    return dict(resource_ledgers_closed=True, social_allele_ledgers_closed=True,
                selection_max_absolute_residual=maximum_residual, world_runs=len(runs))


def _summary(runs, cells, panel, seeds, horizon, provenance):
    accounting = validate_accounting(runs)
    matching = validate_matching(runs, cells)
    summary = summarize_blocks(runs, cells)
    return dict(schema=SCHEMA, panel=panel, provenance=provenance, design=cells,
        design_sha256=_hash(cells), independent_seeds=seeds, horizon=horizon,
        rotations=3, world_runs=len(runs), regime_assignments=regime_rotations(),
        retention_protocol=retention_protocol(), matching=matching, accounting_checks=accounting,
        primary_metrics=PRIMARY_METRICS, introduction_primary_metrics=INTRODUCTION_METRICS,
        paired_comparisons=planned_comparisons(summary['seed_blocks'], panel),
        interactions=expression_interactions(summary['seed_blocks']) if panel == 'expression' else [],
        activation_checks=activation_checks(runs, cells),
        **institution_summary(summary['seed_blocks']), **summary,
        limits=['Invented loci and synthetic worlds: not empirical human genetics or ethnic types',
            'No-expression disables only new v0.9 channels; legacy v0.8 mechanisms stay matched',
            'State expression is actors influencing a cultural institution, not a state genome',
            'Paired seeds share starting state, not synchronized future random draws after divergence',
            'Eight independent seed blocks, rotations averaged within seed; unadjusted descriptive t intervals',
            'Mutation, survival, reproduction, cultural learning and institutional copying are distinct',
            'Founder parenthood counts both parents; they are not unique children or transmitted copies',
            'Rare origin tracking is same-locus inheritance, not allele count or generic genealogy',
            'Finite-horizon pilot: no ESS, comprehensive mutant search, or real-world regime ranking'])


def run_panel(*, panel='expression', seeds=DEFAULT_SEEDS, horizon=DEFAULT_HORIZON,
              workers=1, output_path=None, progress=None):
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon'), (workers, 'workers')):
        _integer(value, name)
    cells = design(panel)
    provenance = source_provenance()
    jobs = [(cell, seed, rotation, horizon, panel) for cell in cells
            for seed in range(seeds) for rotation in range(3)]
    compact = []
    full_runs = [] if output_path is None else None
    fileobj = None
    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fileobj = gzip.GzipFile(filename=str(output_path), mode='wb', mtime=0)
    pool = ProcessPoolExecutor(max_workers=workers) if workers > 1 else None
    try:
        iterator = pool.map(_job, jobs, chunksize=1) if pool else map(_job, jobs)
        for index, row in enumerate(iterator, 1):
            if fileobj:
                fileobj.write(_canonical(row) + b'\n')
            else:
                full_runs.append(row)
            compact.append({key: value for key, value in row.items() if key not in
                ('audit', 'introduction_path', 'config', 'founder_social_genotype_outcomes')})
            if progress:
                progress(panel, index, len(jobs))
    finally:
        if fileobj:
            fileobj.close()
        if pool:
            pool.shutdown(wait=True)
    if source_provenance() != provenance:
        raise RuntimeError('frozen source changed during run; results invalid, discard and rerun')
    result = _summary(compact, cells, panel, seeds, horizon, provenance)
    if output_path is None:
        result['runs'] = full_runs
    else:
        if output_path.stat().st_size > retention_protocol()['max_compressed_part_bytes']:
            raise RuntimeError('compressed raw part exceeds declared delivery cap')
        result['raw_artifact'] = dict(filename=output_path.name,
            bytes=output_path.stat().st_size, sha256=hashlib.sha256(output_path.read_bytes()).hexdigest())
    return result


def freeze_design(output_dir, *, seeds=DEFAULT_SEEDS, horizon=DEFAULT_HORIZON):
    for value, name in ((seeds, 'seeds'), (horizon, 'horizon')):
        _integer(value, name)
    freeze = dict(schema='institutional-lab/social-genetics-freeze/v1',
        frozen_utc=datetime.now(timezone.utc).isoformat(), provenance=source_provenance(),
        python_version=platform.python_version(), python_implementation=platform.python_implementation(),
        seeds=list(range(seeds)), horizon=horizon, designs={p: design(p) for p in PANELS},
        main_world_runs=sum(len(design(p)) for p in PANELS) * seeds * 3,
        retention_protocol=retention_protocol(),
        primary_metrics=PRIMARY_METRICS, introduction_primary_metrics=INTRODUCTION_METRICS,
        protocol='docs/SOCIAL_GENETICS_EXPERIMENTS.md',
        outcome_based_retuning=False)
    path = Path(output_dir) / 'social_genetics_v09_design.json'
    if path.exists():
        raise FileExistsError('never silently replace a frozen design: ' + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(freeze, indent=2, allow_nan=False) + '\n')
    return freeze


def replay_world(raw_path, *, seed, rotation, condition_id, horizon, panel):
    """Regenerate an exact prespecified world against its retained full hash."""
    with gzip.open(raw_path, 'rt') as handle:
        old = next((json.loads(line) for line in handle if line.strip() and
                    (lambda r: r['seed'] == seed and r['rotation'] == rotation and
                     r['condition_id'] == condition_id)(json.loads(line))), None)
    if old is None:
        raise ValueError('requested replay world absent')
    cell = next(c for c in design(panel) if c['condition_id'] == condition_id)
    new = _job((cell, seed, rotation, horizon, panel))
    if json.loads(_canonical(new)) != old:
        raise RuntimeError('exact deterministic compact-world replay mismatch')
    return dict(panel=panel, condition_id=condition_id, seed=seed, rotation=rotation,
                full_report_sha256=old['full_report_sha256'], exact_match=True)


def controlled_assays(seeds=DEFAULT_SEEDS, observations=128, inheritance_ticks=8):
    """Fixed-dyad response and neutral-expression inheritance, not ESS tests."""
    from .resistance import ResistanceWorld
    from .social_genetics import SocialGeneticsConfig, SocialGeneticsWorld
    for value, name in ((seeds, 'seeds'), (observations, 'observations'),
                        (inheritance_ticks, 'inheritance_ticks')):
        _integer(value, name)
    dyads, inheritance = [], []
    for seed in range(seeds):
        for error in (0., .25, .5):
            for target_marker, target_help in ((1, 1), (1, 0), (0, 1), (0, 0)):
                config = SocialGeneticsConfig(social_expression='individual',
                    social_recognition_error=error, social_mutation=0.)
                world = SocialGeneticsWorld(seed=seed, config=config,
                    social_trait_override={'individuals': {
                        0: dict(marker=1, recognition=1, help=1),
                        1: dict(marker=target_marker, recognition=1, help=target_help)}})
                donor, target = world.people[0], world.people[1]
                base = ResistanceWorld.aid_probability(world, donor, target)
                probabilities, recognitions = [], []
                for cue_tick in range(observations):
                    # Fixed physical state: advance only the observation key, not
                    # simulated ecology/demography. These keys are not replicates.
                    world.tick = cue_tick
                    probabilities.append(world.aid_probability(donor, target))
                    recognitions.append(world.recognized_social_match(0, 1))
                match = target_marker == 1
                expected_match = 1 - error if match else error
                dyads.append(dict(seed=seed, error=error, target_marker=target_marker,
                    target_help=target_help, unrelated_founders=not bool(set(donor.parents) & set(target.parents)),
                    observations=observations, base_probability=base,
                    realized_recognition_fraction=mean(recognitions),
                    mean_aid_probability=mean(probabilities),
                    analytic_expected_aid_probability=base + (1 - base) *
                        config.social_help_strength * config.social_genetic_weight * expected_match))
        for linkage in ('linked', 'unlinked'):
            config = SocialGeneticsConfig(environment='abundant', horizon=inheritance_ticks,
                social_expression='off', social_linkage=linkage,
                social_recombination=0., social_mutation=0., trace=False)
            founders = 3 * config.groups_per_society * config.founders_per_group
            overrides = {'individuals': {pid: dict(marker=pid % 2, recognition=pid % 2,
                                                  help=pid % 2) for pid in range(founders)}}
            world = SocialGeneticsWorld(seed=seed, config=config, social_trait_override=overrides)
            for _ in range(inheritance_ticks):
                world.step()
            events = [event for event in world.social_trait_events if event['event'] == 'social_trait_birth']
            if not events:
                raise RuntimeError('controlled inheritance assay produced no births')
            rows = []
            for event in events:
                a, b = event['parents']
                heterozygous_marker_parents = world.social_genomes[a]['marker'] != world.social_genomes[b]['marker']
                rows.append(dict(pid=event['pid'], parents=event['parents'], sources=event['sources'],
                    inherited=event['inherited'], mutations=event['mutations'],
                    different_marker_parents=heterozygous_marker_parents))
            inheritance.append(dict(seed=seed, linkage=linkage, ticks=inheritance_ticks,
                expression='off', recombination=0. if linkage == 'linked' else .5,
                births=len(events), mutations=sum(len(e['mutations']) for e in events),
                marker_help_mismatches=sum(e['genome']['marker'] != e['genome']['help'] for e in events),
                different_marker_parent_births=sum(r['different_marker_parents'] for r in rows),
                marker_help_different_sources=sum(e['sources']['marker'] != e['sources']['help'] for e in events),
                final_population=len(world.living()), ledger=world.report()['ledger'],
                birth_source_sha256=_hash(rows), birth_sources=rows))
    dyad_index = {(r['seed'], r['error'], r['target_marker'], r['target_help']): r for r in dyads}
    falsebeard_equal = all(dyad_index[(seed, error, marker, 0)]['mean_aid_probability'] ==
        dyad_index[(seed, error, marker, 1)]['mean_aid_probability']
        for seed in range(seeds) for error in (0., .25, .5) for marker in (0, 1))
    inheritance_matched = all(len({r['births'] for r in inheritance if r['seed'] == seed}) == 1 and
        len({r['final_population'] for r in inheritance if r['seed'] == seed}) == 1
        for seed in range(seeds))
    zero_linked = all(r['marker_help_mismatches'] == 0 and r['marker_help_different_sources'] == 0
                     for r in inheritance if r['linkage'] == 'linked')
    if not (falsebeard_equal and inheritance_matched and zero_linked):
        raise RuntimeError('controlled social mechanism invariant failed')
    return dict(schema='institutional-lab/social-genetics-controlled/v1',
        seeds=list(range(seeds)), fixed_dyad_conditions=len(dyads), dynamic_world_runs=len(inheritance),
        dyads=dyads, inheritance=inheritance,
        checks=dict(falsebeard_receives_identical_marker_based_aid_probability=falsebeard_equal,
                    expression_off_inheritance_world_demography_matched=inheritance_matched,
                    zero_recombination_linked_bundle_has_no_mismatches=zero_linked),
        limits=['Fixed-dyad probability probes do not execute aid, survival or reproduction',
            'Repeated keyed observations are not independent biological replicates',
            'Unrelated founders have no recorded parentage; this is not a human kinship claim',
            'False-beard equal treatment shows cue vulnerability, not successful evolutionary invasion',
            'Expression-off linkage assay tests inheritance mechanics, not fitness superiority'])


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seeds', type=int, default=DEFAULT_SEEDS)
    parser.add_argument('--horizon', type=int, default=DEFAULT_HORIZON)
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parents[1] / 'examples')
    args = parser.parse_args(argv)
    for value, name in ((args.workers, 'workers'), (args.seeds, 'seeds'), (args.horizon, 'horizon')):
        _integer(value, name)
    freeze = freeze_design(args.output_dir, seeds=args.seeds, horizon=args.horizon)
    freeze_path = args.output_dir / 'social_genetics_v09_design.json'
    artifacts = {freeze_path.name: dict(bytes=freeze_path.stat().st_size,
        sha256=hashlib.sha256(freeze_path.read_bytes()).hexdigest())}
    controlled = controlled_assays(seeds=args.seeds)
    controlled_path = args.output_dir / 'social_genetics_v09_controlled.json'
    controlled_path.write_text(json.dumps(controlled, indent=2, allow_nan=False) + '\n')
    artifacts[controlled_path.name] = dict(bytes=controlled_path.stat().st_size,
        sha256=hashlib.sha256(controlled_path.read_bytes()).hexdigest())
    for panel in PANELS:
        start = time.monotonic()
        raw_path = args.output_dir / f'social_genetics_v09_{panel}.jsonl.gz'
        report = run_panel(panel=panel, seeds=args.seeds, horizon=args.horizon,
            workers=args.workers, output_path=raw_path,
            progress=lambda p, i, total: print(json.dumps(dict(panel=p, completed=i,
                total=total, seconds=round(time.monotonic() - start, 2))), flush=True)
                if i % 24 == 0 or i == total else None)
        if report['provenance'] != freeze['provenance']:
            raise RuntimeError('source changed after freeze; invalidate study')
        path = args.output_dir / f'social_genetics_v09_{panel}_summary.json'
        path.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
        artifacts[raw_path.name] = report['raw_artifact']
        artifacts[path.name] = dict(bytes=path.stat().st_size,
                                   sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    replay = [replay_world(args.output_dir / f'social_genetics_v09_{panel}.jsonl.gz',
        seed=args.seeds - 1, rotation=2, condition_id=condition, horizon=args.horizon, panel=panel)
        for panel, condition in (('expression', 'scarce/both'),
                                ('introductions', 'scarce/rare_high_resistance'))]
    if source_provenance() != freeze['provenance']:
        raise RuntimeError('source changed during controlled assays or replay; invalidate study')
    manifest = dict(schema=SCHEMA, provenance=freeze['provenance'], artifacts=artifacts,
                    exact_replays=replay)
    (args.output_dir / 'social_genetics_v09_artifacts.json').write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status='complete', artifacts=artifacts, replay=replay)), flush=True)


if __name__ == '__main__':
    main()
