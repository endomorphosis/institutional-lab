"""Independent audit of retained v0.9 results, not a new outcome experiment.

All ledger, origin-path and statistical reconstruction below is independent of
experiment analysis helpers. Direct engine replay checks full-report hashes.
The frozen worker is invoked ONLY as a separately labeled compact-serializer
replay, after independent report reconstruction has passed.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
LOCI = ('marker', 'recognition', 'help', 'exploitation', 'resistance')
T975 = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445,
        5: 2.570582, 6: 2.446912, 7: 2.364624}


def require(condition, reason):
    if not condition:
        raise AssertionError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def restore_numeric_keys(value):
    """Restore PID-keyed dictionaries before the engine's Python-object hash.

    Engine hashes sort integer PID keys numerically; JSON objects turn these
    into strings. A second lexical sort of parsed JSON would change their order.
    Other numeric-key maps have only single-digit keys, so this schema-specific
    restoration preserves their byte representation too. This is not a generic
    JSON canonicalization standard.
    """
    if isinstance(value, list):
        return [restore_numeric_keys(item) for item in value]
    if isinstance(value, dict):
        return {(int(k) if isinstance(k, str) and k.isdigit() else k):
                restore_numeric_keys(v) for k, v in value.items()}
    return value


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def close(actual, expected, reason):
    if expected is None or actual is None:
        require(actual is expected, reason)
    else:
        require(math.isfinite(actual) and math.isfinite(expected) and
                math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-10), reason)


def complete_mean(values):
    return math.fsum(values) / len(values) if values and all(x is not None for x in values) else None


def verify_sources(freeze):
    files = freeze['provenance']['files_sha256']
    require(digest(files) == freeze['provenance']['combined_sha256'], 'source manifest self hash')
    for name, sha in files.items():
        require(file_hash(ROOT / name) == sha, 'frozen source changed: ' + name)
    return len(files)


def audit_ledger(row):
    ledger, metrics = row['ledger'], row['metrics']
    require(ledger['balance'] == 0 and ledger['initial'] + ledger['renewable_input'] ==
        ledger['remaining'] + sum(ledger['outflows'].values()), 'food census')
    initial_n = 3 * row['config']['groups_per_society'] * row['config']['founders_per_group']
    require(metrics['population'] == initial_n + metrics['births'] - metrics['deaths'], 'person census')
    require(metrics['social.births'] == metrics['births'], 'birth channel reconciliation')
    require(metrics['social.deaths'] == metrics['deaths'], 'death channel reconciliation')
    mutations = 0
    for locus in LOCI:
        events = row['social_trait_ledger'][locus]
        require(events['birth_inherited_0'] + events['birth_inherited_1'] == metrics['births'], 'locus births')
        require(events['deaths_0'] + events['deaths_1'] == metrics['deaths'], 'locus deaths')
        mutations += events['mutation_0_to_1'] + events['mutation_1_to_0']
        for allele in (0, 1):
            other = 1 - allele
            expected = (row['initial_social_trait_counts'][locus][str(allele)] +
                events[f'birth_inherited_{allele}'] + events[f'mutation_{other}_to_{allele}'] -
                events[f'mutation_{allele}_to_{other}'] - events[f'deaths_{allele}'] +
                events[f'intervention_{other}_to_{allele}'] - events[f'intervention_{allele}_to_{other}'])
            require(expected == row['final_social_trait_counts'][locus][str(allele)], 'allele census: ' + locus)
        counts = row['final_social_trait_counts'][locus]
        require(sum(counts.values()) == metrics['population'], 'allele denominator')
        require(metrics[f'social_trait.{locus}.allele_one_count'] == counts['1'], 'reported allele count')
        close(metrics[f'social_trait.{locus}.allele_one_frequency'],
              counts['1'] / metrics['population'] if metrics['population'] else None, 'reported allele frequency')
    require(mutations == metrics['social.mutations'], 'mutation event total')
    for bucket, metric in (('social_defense', 'individual_defense_food'),
                           ('social_administration', 'state_administration_food')):
        require(ledger['outflows'].get(bucket, 0) == metrics['social.' + metric], 'paid social costs')


def origin_values(row, horizon):
    path, spec, metrics = row['introduction_path'], row['introduction'], row['metrics']
    require([p['tick'] for p in path] == list(range(horizon + 1)), 'origin path ticks')
    require(path[0]['marker_mass'] == 1 and path[0]['population'] == 36, 'single global origin')
    require(path[0]['focal_group_marker_mass'] == 1 and path[0]['focal_group_population'] == 6, 'single local origin')
    require(row['focal_pid'] == 12 * ((row['seed'] + row['rotation']) % 3) + (5 * row['seed']) % 12,
            'prespecified focal placement')
    require(digest(row['pre_introduction_state']) == row['pre_introduction_hash'], 'focal pre-state hash')
    require(row['pre_introduction_state']['person']['pid'] == row['focal_pid'], 'focal pre-state identity')
    require(row['pre_introduction_state']['social_genome'][spec['locus']] == spec['resident_value'], 'resident background')
    for name in ('social_mutation', 'genetic_mutation', 'trait_mutation', 'cultural_mutation', 'attitude_mutation', 'ideology_innovation'):
        require(row['config'][name] == 0, 'introduction mutation/innovation control')
    for item in path:
        n, mass = item['population'], item['marker_mass']
        local_n, local_mass = item['focal_group_population'], item['focal_group_marker_mass']
        require(type(n) is int and type(mass) is int and 0 <= mass <= n, 'global origin count bounds')
        require(type(local_n) is int and type(local_mass) is int and
                0 <= local_mass <= min(local_n, mass) and local_n <= n, 'local origin count bounds')
        close(item['marker_frequency'], mass / n if n else None, 'global origin denominator')
        close(item['focal_group_marker_frequency'], local_mass / local_n if local_n else None, 'local origin denominator')
        require(item['focal_allele_count'] == (mass if spec['value'] != spec['resident_value'] else n),
                'origin versus allele count under mutation-off introduction')
    first_loss = next((p['tick'] for p in path if p['population'] and p['marker_mass'] == 0), None)
    extinction = next((p['tick'] for p in path if p['population'] == 0), None)
    fixation = next((p['tick'] for p in path if p['population'] and p['marker_mass'] == p['population']), None)
    if first_loss is not None:
        require(all(p['marker_mass'] == 0 for p in path[first_loss:]), 'origin loss must be absorbing')
    if fixation is not None:
        require(all(p['marker_mass'] == p['population'] for p in path[fixation:]), 'origin fixation must be absorbing')
    fate = ('loss' if first_loss is not None and (extinction is None or first_loss < extinction) else
            'world_extinction' if extinction is not None else 'fixation' if fixation is not None else 'right_censored')
    result = dict(introduction_final_mass=path[-1]['marker_mass'],
        introduction_final_frequency=path[-1]['marker_frequency'],
        introduction_mass_time=sum(p['marker_mass'] for p in path[1:]),
        introduction_origin_alive=int(path[-1]['origin_alive']),
        introduction_origin_offspring=path[-1]['origin_offspring'],
        introduction_origin_matured_offspring=path[-1]['origin_matured_offspring'])
    result.update({'introduction_fate_' + name: int(fate == name) for name in
                   ('loss', 'world_extinction', 'fixation', 'right_censored')})
    for key, value in result.items():
        close(metrics[key], value, 'origin derived metric: ' + key)
    return fate


def verify_event_aggregate(events, aggregate):
    require(digest(restore_numeric_keys(events)) == aggregate['sha256'], 'retained event hash')
    require(len(events) == aggregate['records'], 'retained event length')
    require(dict(Counter(e['event'] for e in events)) == aggregate['counts'], 'retained event counts')
    totals = defaultdict(float)
    for event in events:
        for key in ('cost', 'food', 'amount', 'harm', 'blocked', 'spent', 'paid'):
            value = event.get(key)
            if type(value) in (int, float) and math.isfinite(value):
                totals[event['event'] + '.' + key] += value
    require(dict(totals) == aggregate['numeric_totals'], 'retained event numeric totals')


def audit_events(row, horizon):
    audit, metrics = row['audit'], row['metrics']
    for event_key, aggregate_key in (('social_events', 'social_event_aggregate'),
        ('social_trait_events', 'social_trait_event_aggregate'),
        ('social_political_events', 'social_political_event_aggregate')):
        verify_event_aggregate(audit[event_key], row[aggregate_key])
    events = audit['social_trait_events']
    births = [e for e in events if e['event'] == 'social_trait_birth']
    deaths = [e for e in events if e['event'] == 'social_trait_death']
    require(len({e['pid'] for e in births}) == len(births), 'duplicate retained birth')
    require(len({e['pid'] for e in deaths}) == len(deaths), 'duplicate retained death')
    require(len(births) == metrics['births'] and len(deaths) == metrics['deaths'], 'retained demography')
    known = {pid: {} for pid in range(36)}
    for event in events:
        kind = event['event']
        if kind == 'social_trait_intervention':
            known[event['pid']][event['locus']] = event['new']
        elif kind == 'social_trait_birth':
            require(event['pid'] not in known, 'newborn identifier')
            require(len(event['parents']) == 2 and len(set(event['parents'])) == 2, 'distinct parents')
            for locus in LOCI:
                source = event['sources'][locus]
                require(source in event['parents'] and source in known, 'parental source')
                if locus in known[source]:
                    require(known[source][locus] == event['inherited'][locus], 'immutable observed parental genotype')
                known[source][locus] = event['inherited'][locus]
                require(event['genome'][locus] == event['inherited'][locus] ^ int(locus in event['mutations']), 'birth mutation')
            known[event['pid']] = dict(event['genome'])
            for index, (left, right) in enumerate((('marker', 'recognition'), ('recognition', 'help'))):
                require(event['bundle_crossovers'][index] == (event['sources'][left] != event['sources'][right]), 'source crossover')
        elif kind == 'social_trait_death':
            for locus, value in known[event['pid']].items():
                require(event['genome'][locus] == value, 'death genotype matches observed inheritance')
            known[event['pid']] = dict(event['genome'])
    for locus in LOCI:
        ledger = row['social_trait_ledger'][locus]
        for allele in (0, 1):
            require(ledger[f'birth_inherited_{allele}'] == sum(e['inherited'][locus] == allele for e in births), 'event birth sum')
            require(ledger[f'deaths_{allele}'] == sum(e['genome'][locus] == allele for e in deaths), 'event death sum')
            require(ledger[f'mutation_{allele}_to_{1-allele}'] == sum(e['inherited'][locus] == allele and locus in e['mutations'] for e in births), 'event mutation sum')
    counts = {l: row['initial_social_trait_counts'][l]['1'] for l in LOCI}
    alive, origins = set(range(36)), dict.fromkeys(range(36), 0)
    if row['introduction']:
        origins[row['focal_pid']] = 1
    by_tick = defaultdict(list)
    for e in events:
        by_tick[e['tick']].append(e)
    selection = {(r['tick'], r['locus']): r for r in audit['social_selection_decomposition']}
    require(len(selection) == horizon * len(LOCI), 'complete retained selection rows')
    for tick in range(horizon + 1):
        before, n_before = dict(counts), len(alive)
        for e in by_tick[tick]:
            if e['event'] == 'social_trait_intervention':
                counts[e['locus']] += e['new'] - e['old']
            elif e['event'] == 'social_trait_birth':
                require(e['pid'] not in alive, 'birth alive uniqueness')
                alive.add(e['pid'])
                for locus in LOCI:
                    counts[locus] += e['genome'][locus]
                if row['introduction']:
                    origins[e['pid']] = origins[e['sources'][row['introduction']['locus']]]
            elif e['event'] == 'social_trait_death':
                require(e['pid'] in alive, 'death alive uniqueness')
                alive.remove(e['pid'])
                for locus in LOCI:
                    counts[locus] -= e['genome'][locus]
        if row['introduction']:
            path = row['introduction_path'][tick]
            require(len(alive) == path['population'], 'origin event-rebuilt population')
            require(sum(origins.get(pid, 0) for pid in alive) == path['marker_mass'], 'parental-source origin replay')
        if tick:
            for locus in LOCI:
                r = selection[(tick, locus)]
                close(r['before_mean'], before[locus] / n_before if n_before else None, 'Price start census')
                close(r['after_mean'], counts[locus] / len(alive) if alive else None, 'Price end census')
                if r['residual'] is not None:
                    close(r['selection'], r['within'] + r['between'], 'Price within/between')
                    close(r['selection'], r['survival_selection'] + r['reproduction_selection'], 'Price survival/reproduction')
                    close(r['transmission'], r['sampling_transmission'] + r['mutation_transmission'], 'Price transmission split')
                    close(r['after_mean'] - r['before_mean'], r['selection'] + r['transmission'], 'Price change')
    social = audit['social_events']
    by_kind = lambda name: [e for e in social if e['event'] == name]
    decisions, transfers = by_kind('state_decision'), by_kind('state_transfer')
    require(len(decisions) == metrics['social.state_proposals'], 'policy count')
    require(sum(e['authorized'] for e in decisions) == len(transfers) == metrics['social.state_authorized'], 'policy authorization count')
    for decision in decisions:
        franchise = decision['franchise']
        yes = sum(v['weight'] for v in franchise if decision['scores'][str(v['pid'])] > 0)
        total = sum(v['weight'] for v in franchise)
        require(decision['authorized'] == (yes * 2 > total), 'actual franchise majority')
    for transfer in transfers:
        if transfer['kind'] == 'help':
            plan = transfer['funding']
            require(plan['bank'] + sum(plan['private'].values()) == plan['amount'] == transfer['amount'] + transfer['cost'], 'paid help plan')
        close(sum(transfer['deltas'].values()), -transfer['cost'], 'complete utility-valued funding incidence')
    expected = {
        'state_help_food': sum(e['amount'] for e in transfers if e['kind'] == 'help'),
        'state_extraction_food': sum(e['amount'] for e in transfers if e['kind'] == 'extraction'),
        'state_administration_food': sum(e['cost'] for e in transfers),
        'individual_aid_choices': len(by_kind('individual_aid')),
        'individual_aid_food': sum(e['food'] for e in by_kind('individual_aid')),
        'individual_exploitation_choices': len(by_kind('individual_exploitation')),
        'individual_stolen_food': sum(e['food'] for e in by_kind('individual_exploitation')),
        'individual_defense_choices': len(by_kind('individual_resistance')),
        'individual_defense_purchases': sum(e['purchased'] for e in by_kind('individual_resistance')),
        'individual_defense_food': sum(e['cost'] for e in by_kind('individual_resistance') if e['purchased']),
        'resistance_choices': sum(e['event'] == 'participation' for e in audit['social_political_events']),
        'resistance_marginal_utility': sum(e['social_resistance_increment'] for e in audit['social_political_events']
                                           if e['event'] == 'participation')}
    for name, value in expected.items():
        close(metrics['social.' + name], value, 'behavioral event sum: ' + name)
    return dict(births=len(births), deaths=len(deaths), behavioral_events=len(social), selection_rows=len(selection))


def compare_statistics(reported, values, all_seeds):
    values = [float(v) for v in values if v is not None]
    n = len(values)
    require(reported['seed_blocks'] == n and reported['missing_seed_blocks'] == all_seeds - n, 'independent seed count')
    center = math.fsum(values) / n if n else None
    close(reported['mean_difference'], center, 'paired mean')
    sd = math.sqrt(math.fsum((x - center) ** 2 for x in values) / (n - 1)) if n > 1 else None
    close(reported['sample_sd'], sd, 'paired sample SD')
    if n < 2:
        require(reported['approximate_t95'] is None, 'undefined t interval')
    else:
        half = T975[n - 1] * sd / math.sqrt(n)
        close(reported['approximate_t95'][0], center - half, 'paired lower interval')
        close(reported['approximate_t95'][1], center + half, 'paired upper interval')


def audit_summary(rows, summary, cells, seeds):
    grouped, blocks = defaultdict(list), {}
    for row in rows:
        grouped[(row['condition_id'], row['seed'])].append(row)
    metric_names = sorted({name for row in rows for name in row['metrics']})
    for key, members in grouped.items():
        require(len(members) == 3 and {r['rotation'] for r in members} == {0, 1, 2}, 'all rotations exactly once')
        blocks[key] = {name: complete_mean([r['metrics'].get(name) for r in members]) for name in metric_names}
    require(len(blocks) == len(cells) * len(seeds), 'crossed seed/condition coverage')
    for block in summary['seed_blocks']:
        for name, value in blocks[(block['condition_id'], block['seed'])].items():
            close(block['metrics'][name], value, 'within-seed rotation mean: ' + name)
    for level in summary['condition_means']:
        for metric, values in level['metrics'].items():
            own = [blocks[(level['condition_id'], seed)][metric] for seed in seeds]
            close(values['mean'], complete_mean(own), 'condition mean')
            require(values['missing_seed_blocks'] == sum(v is None for v in own), 'condition missingness')
    comparisons = 0
    for contrast in summary['paired_comparisons']:
        env, metric = contrast['environment'], contrast['metric']
        if summary['panel'] == 'introductions':
            require(contrast['baseline'] == contrast['treatment'].replace('rare_', 'neutral_', 1), 'same-background neutral contrast')
        a, b = env + '/' + contrast['treatment'], env + '/' + contrast['baseline']
        differences = []
        for seed in seeds:
            left, right = blocks[(a, seed)].get(metric), blocks[(b, seed)].get(metric)
            differences.append(left - right if left is not None and right is not None else None)
        compare_statistics(contrast, differences, len(seeds))
        comparisons += 1
    for contrast in summary['interactions']:
        values = []
        for seed in seeds:
            v = [blocks[(contrast['environment'] + '/' + name, seed)].get(contrast['metric']) for name in
                 ('both', 'individual_only', 'state_only', 'no_expression')]
            values.append(v[0] - v[1] - v[2] + v[3] if all(x is not None for x in v) else None)
        compare_statistics(contrast, values, len(seeds))
    for contrast in summary['initial_regime_comparisons']:
        first, second = contrast['contrast'].split('_minus_')
        values = []
        for seed in seeds:
            row = blocks[(contrast['condition_id'], seed)]
            left, right = row.get(f'regime.{first}.{contrast["metric"]}'), row.get(f'regime.{second}.{contrast["metric"]}')
            values.append(left - right if left is not None and right is not None else None)
        compare_statistics(contrast, values, len(seeds))
    for activation in summary['activation_checks']:
        values = [r['metrics'][activation['metric']] for r in rows if r['condition_id'] == activation['condition_id']]
        close(activation['total'], sum(values), 'activation sum')
        require(activation['nonzero_worlds'] == sum(v != 0 for v in values), 'activation nonzero count')
        if activation['disabled_expected']:
            require(not any(values), 'disabled channel action')
    return dict(seed_blocks=len(blocks), paired_contrasts=comparisons,
        interactions=len(summary['interactions']), initial_regime_contrasts=len(summary['initial_regime_comparisons']))


def audit_controlled(controlled):
    dyads = controlled['dyads']
    index = {(r['seed'], r['error'], r['target_marker'], r['target_help']): r for r in dyads}
    require(len(index) == len(dyads) == len(controlled['seeds']) * 12, 'controlled dyad coverage')
    for row in dyads:
        base, error = row['base_probability'], row['error']
        close(row['mean_aid_probability'], base + (1 - base) * .5 * row['realized_recognition_fraction'],
              'controlled realized probability formula')
        close(row['analytic_expected_aid_probability'], base + (1 - base) * .5 *
              (1 - error if row['target_marker'] == 1 else error), 'controlled analytic probability')
        other = index[(row['seed'], error, row['target_marker'], 1 - row['target_help'])]
        require(row['mean_aid_probability'] == other['mean_aid_probability'], 'false beard hidden helping blind')
        close(row['realized_recognition_fraction'] * row['observations'],
              round(row['realized_recognition_fraction'] * row['observations']), 'integer observation denominator')
    cohorts = defaultdict(list)
    births_total = 0
    for row in controlled['inheritance']:
        require(row['expression'] == 'off' and row['mutations'] == 0, 'neutral inheritance assay control')
        require(len(row['birth_sources']) == row['births'], 'controlled birth count')
        require(digest(row['birth_sources']) == row['birth_source_sha256'], 'controlled source digest')
        known = {pid: dict(marker=pid % 2, recognition=pid % 2, help=pid % 2) for pid in range(36)}
        mismatches = source_changes = different_parents = 0
        for event in row['birth_sources']:
            require(not event['mutations'], 'controlled mutation list')
            a, b = event['parents']
            different = known[a]['marker'] != known[b]['marker']
            require(different == event['different_marker_parents'], 'controlled mating marker difference')
            different_parents += different
            for locus in LOCI:
                source = event['sources'][locus]
                require(source in (a, b), 'controlled parental source')
                if locus in known[source]:
                    require(known[source][locus] == event['inherited'][locus], 'controlled inherited allele')
                known[source][locus] = event['inherited'][locus]
            known[event['pid']] = dict(event['inherited'])
            mismatches += event['inherited']['marker'] != event['inherited']['help']
            source_changes += event['sources']['marker'] != event['sources']['help']
            if row['linkage'] == 'linked':
                require(len({event['sources'][l] for l in ('marker', 'recognition', 'help')}) == 1,
                        'controlled linked block source')
        require(mismatches == row['marker_help_mismatches'] and source_changes == row['marker_help_different_sources'],
                'controlled mismatch aggregates')
        require(different_parents == row['different_marker_parent_births'], 'controlled parental opportunity aggregate')
        ledger = row['ledger']
        require(ledger['initial'] + ledger['renewable_input'] == ledger['remaining'] + sum(ledger['outflows'].values()),
                'controlled food census')
        cohorts[row['seed']].append(row)
        births_total += row['births']
    for cohort in cohorts.values():
        require(len(cohort) == 2 and {r['linkage'] for r in cohort} == {'linked', 'unlinked'}, 'controlled linkage pair')
        require(cohort[0]['births'] == cohort[1]['births'] and cohort[0]['final_population'] == cohort[1]['final_population'],
                'controlled no-expression demographics matched')
    return dict(fixed_dyads=len(dyads), neutral_expression_worlds=len(controlled['inheritance']),
                parental_source_birth_records=births_total, independently_reconstructed=True)


def direct_replay(row, panel, freeze):
    from institutional_lab.multilevel import REGIMES
    from institutional_lab.social_genetics import SocialGeneticsConfig, SocialGeneticsWorld
    def tuples(value):
        return tuple(tuples(v) for v in value) if isinstance(value, list) else value
    config = SocialGeneticsConfig(**{k: tuples(v) for k, v in row['config'].items()})
    spec = row['introduction']
    override = {'loci': {spec['locus']: spec['resident_value']}} if spec else None
    rotation = row['rotation']
    world = SocialGeneticsWorld(row['seed'], config, regimes=REGIMES[rotation:] + REGIMES[:rotation],
        social_trait_override=override)
    if spec:
        world.introduce_social_trait(row['focal_pid'], spec['locus'], spec['value'], 'focal')
    for _ in range(config.horizon):
        world.step()
    report = world.report()
    require(digest(report) == row['full_report_sha256'], 'independent full report replay hash')
    for key in ('initial_state_hash', 'initial_identity_hash', 'initial_trait_hash',
                'initial_political_hash', 'initial_social_trait_hash', 'initial_social_trait_counts',
                'social_trait_ledger', 'ledger'):
        require(json.loads(canonical(report[key])) == row[key], 'independent compact projection: ' + key)
    require(report['social_trait_counts'] == row['final_social_trait_counts'], 'independent final allele projection')
    for name, value in report['social_metrics'].items():
        close(row['metrics']['social.' + name], value, 'independent social metric projection')
    if spec:
        require(json.loads(canonical(report['social_introduction_trajectories'])) == row['introduction_path'], 'independent origin path projection')
    # This final serializer replay is deliberately labeled, not represented as
    # an independent calculation of the legacy analysis metrics.
    from institutional_lab.social_genetics_experiments import _job
    cell = next(c for c in freeze['designs'][panel] if c['condition_id'] == row['condition_id'])
    serialized = _job((cell, row['seed'], row['rotation'], config.horizon, panel))
    require(json.loads(canonical(serialized)) == row, 'frozen compact serializer exact replay')
    return dict(panel=panel, condition_id=row['condition_id'], seed=row['seed'], rotation=row['rotation'],
        independent_full_report_hash_match=True, independent_compact_core_match=True,
        frozen_compact_serializer_exact_match=True, full_report_sha256=row['full_report_sha256'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, default=ROOT / 'examples')
    parser.add_argument('--panel', choices=('expression', 'introductions', 'all'), default='all')
    parser.add_argument('--output', type=Path, default=ROOT / 'validation/v09_independent_results.json')
    parser.add_argument('--skip-replays', action='store_true')
    args = parser.parse_args()
    freeze = json.loads((args.input_dir / 'social_genetics_v09_design.json').read_text())
    source_count = verify_sources(freeze)
    output = dict(schema='institutional-lab/v09-independent-results-audit/v1',
        complete_study=args.panel == 'all', source_manifest_verified=freeze['provenance'],
        source_files_checked=source_count, panels={}, replays=[],
        limits=['No all-world legacy event histories are retained; compact rows are intentionally lossy',
            'Full new-event inspection is limited to the predeclared seed-0/rotation-0 worlds',
            'Price census/algebra is reconstructed from retained events; grouping covariances need full replay and are separately unit-tested',
            'The complete compact serializer replay reuses the frozen worker; ledger/origin/statistical reconstruction and direct full-report replay do not'])
    output['controlled_checks'] = audit_controlled(json.loads(
        (args.input_dir / 'social_genetics_v09_controlled.json').read_text()))
    panels = ('expression', 'introductions') if args.panel == 'all' else (args.panel,)
    for panel in panels:
        raw = args.input_dir / f'social_genetics_v09_{panel}.jsonl.gz'
        summary_path = args.input_dir / f'social_genetics_v09_{panel}_summary.json'
        summary = json.loads(summary_path.read_text())
        require(summary['provenance'] == freeze['provenance'], 'panel source freeze identity')
        require(file_hash(raw) == summary['raw_artifact']['sha256'], 'raw artifact digest')
        with gzip.open(raw, 'rt') as handle:
            rows = [json.loads(line) for line in handle]
        cells, seeds = freeze['designs'][panel], freeze['seeds']
        require(len(rows) == len(cells) * len(seeds) * 3 == summary['world_runs'], 'world budget')
        require(len({(r['condition_id'], r['seed'], r['rotation']) for r in rows}) == len(rows), 'unique worlds')
        audit_totals, fates, backgrounds = Counter(), Counter(), defaultdict(set)
        for row in rows:
            audit_ledger(row)
            condition, seed, rotation = row['condition_id'], row['seed'], row['rotation']
            cell = next(c for c in cells if c['condition_id'] == condition)
            for name in ('initial_state_hash', 'initial_identity_hash', 'initial_trait_hash', 'initial_political_hash'):
                backgrounds[(condition.split('/')[0], seed, name)].add(row[name])
            backgrounds[(condition.split('/')[0], seed, cell['matching_family'], 'social')].add(row['initial_social_trait_hash'])
            if row['introduction']:
                fates[origin_values(row, freeze['horizon'])] += 1
                backgrounds[(condition.split('/')[0], seed, rotation, cell['matching_family'], 'pre-introduction')].add(row['pre_introduction_hash'])
            selected = seed == 0 and rotation == 0
            require(('audit' in row) == selected, 'predeclared audit subset')
            if selected:
                audit_totals.update(audit_events(row, freeze['horizon']))
                audit_totals['worlds'] += 1
        require(all(len(values) == 1 for values in backgrounds.values()), 'paired pre-treatment backgrounds')
        statistics = audit_summary(rows, summary, cells, seeds)
        if not args.skip_replays:
            cases = ('scarce/both', 'abundant/both') if panel == 'expression' else (
                     'scarce/rare_high_resistance', 'constrained/rare_high_resistance')
            for condition in cases:
                row = next(r for r in rows if r['seed'] == seeds[-1] and r['rotation'] == 2 and r['condition_id'] == condition)
                output['replays'].append(direct_replay(row, panel, freeze))
        tampered = deepcopy(rows[0])
        tampered['ledger']['remaining'] += 1
        try:
            audit_ledger(tampered)
        except AssertionError:
            tamper_detected = True
        else:
            tamper_detected = False
        require(tamper_detected, 'auditor positive-control tamper rejection')
        output['panels'][panel] = dict(worlds=len(rows), raw_sha256=file_hash(raw),
            summary_sha256=file_hash(summary_path), all_food_and_five_locus_ledgers_closed=True,
            matched_backgrounds_verified=True, origin_fates=dict(fates), audit_subset=dict(audit_totals),
            statistical_checks=statistics, tampered_food_rejected=True)
    if args.panel == 'all':
        manifest = json.loads((args.input_dir / 'social_genetics_v09_artifacts.json').read_text())
        require(manifest['provenance'] == freeze['provenance'], 'artifact source identity')
        for name, item in manifest['artifacts'].items():
            require(file_hash(args.input_dir / name) == item['sha256'], 'artifact manifest digest: ' + name)
        output['artifact_manifest_files_checked'] = len(manifest['artifacts'])
    verify_sources(freeze)
    output.update(passed=True, validator_sha256=file_hash(__file__))
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps(dict(passed=True, panels={p: r['worlds'] for p, r in output['panels'].items()},
                         replays=len(output['replays']), output=str(args.output))))


if __name__ == '__main__':
    main()
