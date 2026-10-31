"""Independent audit of the frozen v0.8 artifacts; imports no simulator/runner.

Run only after resistance_v08_artifacts.json exists. Raw shards, not the runner's
summarize functions, supply the independent reconstruction. This verifies model
bookkeeping and statistical summaries, not human political causal validity.
"""
from collections import Counter, defaultdict
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRIMARY = ('population_time_per_founder', 'extinct_by_horizon', 'nutrition_fraction',
           'final_private_food_bottom_quintile_mean', 'resistance.extracted_food',
           'resistance.grievance_exposure', 'resistance.participants',
           'resistance.failed_replacements', 'resistance.successful_replacements')
T95 = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445,
       5: 2.570582, 6: 2.446912, 7: 2.364624}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def close(a, b, message):
    if a is None or b is None:
        require(a is None and b is None, message + ': null mismatch')
    else:
        require(math.isfinite(a) and math.isfinite(b) and
                math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9), message)


def avg(values):
    return sum(values) / len(values) if values and all(v is not None for v in values) else None


def paired(values, total):
    finite = [value for value in values if value is not None]
    n = len(finite)
    center = avg(finite)
    sd = math.sqrt(sum((v - center) ** 2 for v in finite) / (n - 1)) if n > 1 else None
    half = T95[n - 1] * sd / math.sqrt(n) if n > 1 else None
    return dict(seed_blocks=n, missing_seed_blocks=total - n,
                mean_difference=center, sample_sd=sd,
                approximate_t95=[center - half, center + half] if half is not None else None)


def compare_paired(actual, expected, label):
    for name in ('seed_blocks', 'missing_seed_blocks'):
        require(actual[name] == expected[name], label + ':' + name)
    for name in ('mean_difference', 'sample_sd'):
        close(actual[name], expected[name], label + ':' + name)
    if expected['approximate_t95'] is None:
        require(actual['approximate_t95'] is None, label + ': undefined interval')
    else:
        for a, b in zip(actual['approximate_t95'], expected['approximate_t95']):
            close(a, b, label + ': interval')


def audit_world(row):
    c, metrics, ledger = row['config'], row['metrics'], row['ledger']
    require(ledger['initial'] + ledger['renewable_input'] ==
            ledger['remaining'] + sum(ledger['outflows'].values()), 'physical ledger')
    require(ledger['balance'] == 0, 'reported ledger balance')
    require(all(type(x) is int and x >= 0 for x in ledger['outflows'].values()), 'outflow domain')
    for value in metrics.values():
        require(value is None or (type(value) in (int, float) and math.isfinite(value)), 'metric domain')
    counts = Counter()
    joins, contests, installations = defaultdict(list), {}, {}
    initial_regimes = {s['society']: s['initial_regime'] for s in row['societies']}
    local = defaultdict(Counter)
    for event in row['resistance_events']:
        require(type(event['tick']) is int and 1 <= event['tick'] <= c['horizon'], 'event time')
        kind = event['event']
        key = event['tick'], event.get('society')
        counts['events'] += 1
        if kind == 'extraction':
            plan = event['plan']
            paid, received = sum(plan['payments'].values()), sum(plan['receipts'].values())
            require(paid == received == plan['total'], 'extraction incidence')
            require(all(type(x) is int and x >= 0 for x in plan['payments'].values()), 'negative extraction')
            counts['extraction_decisions'] += 1
            counts['extraction_food'] += paid
            counts['targeted_extraction_food'] += sum(plan['discrimination'].values())
            local[event['society']]['extraction_food'] += paid
        elif kind == 'participation':
            counts['participation_opportunities'] += 1
            marginal = event['p_join'] - event['p_abstain']
            require(-1e-10 <= event['p_abstain'] <= event['p_join'] <= 1 + 1e-10, 'success probability range')
            close(event['marginal_pivotality'], marginal, 'marginal focal contribution')
            close(event['net'], marginal * event['benefit'] + event['expressive'] -
                  event['cost'] - event['expected_sanction'], 'participation utility')
            require(event['joined'] == bool(event['affordable'] and event['net'] > 0), 'funded participation rule')
            counts['affordable_opportunities'] += int(event['affordable'])
            counts['participations'] += int(event['joined'])
            counts['participation_food'] += event['cost'] if event['joined'] else 0
            local[event['society']]['participations'] += int(event['joined'])
            if event['joined']:
                joins[key].append(event['pid'])
        elif kind == 'ruler_response':
            chosen = event['selected']
            require(sum(chosen['funding'].values()) == chosen.get('amount', 0), 'response funding')
            if chosen['kind'] == 'security':
                n = len(chosen['guards'])
                require(len(set(chosen['guards'])) == n, 'duplicate guard')
                require(chosen['amount'] == n * (c['security_wage'] + c['repression_cost']), 'guard inputs')
                counts['security_contracts'] += n
                counts['security_wages'] += n * c['security_wage']
                counts['repression_spending'] += n * c['repression_cost']
            elif chosen['kind'] == 'concession':
                require(sum(chosen['transfers'].values()) == chosen['amount'], 'concession transfer')
                counts['concession_food'] += chosen['amount']
            else:
                require(chosen['kind'] == 'none' and not chosen['funding'], 'unrecognized response')
        elif kind == 'coalition_contest':
            require(key not in contests, 'duplicate contest')
            contests[key] = event
            counts['coalition_attempts'] += 1
            counts['coalition_wins'] += int(event['won'])
        elif kind == 'replacement':
            require(key not in installations, 'duplicate installation')
            installations[key] = event
            counts['transition_food'] += event['transition_paid']
            if event['installed']:
                require(event['transition_paid'] == event['bank_paid'] + sum(event['private_paid'].values()), 'transition funding')
                require(event['regime_changed'] == (event['regime'] != event['old_regime']), 'leader versus regime')
                counts['replacements'] += 1
                counts['regime_changes'] += int(event['regime_changed'])
                counts['elite_captures'] += int(event['elite_capture'])
                local[event['society']]['replacements'] += 1
                require(event['controller'] in event['coalition'], 'installed outsider')
                equal = Counter(ballot['vote'] for ballot in event['ballots'])
                weighted = Counter()
                for ballot in event['ballots']:
                    weighted[ballot['vote']] += ballot['influence']
                order = ('neo_monarchy', 'resident_vote', 'hereditary')
                winner = max(order, key=lambda r: (weighted[r], -order.index(r)))
                equal_winner = max(order, key=lambda r: (equal[r], -order.index(r)))
                require(event['regime'] == winner and event['equal_ballot_regime'] == equal_winner, 'constitutional ballots')
                capture = winner != equal_winner and event['franchise_coverage'][winner] < event['franchise_coverage'][equal_winner]
                require(event['elite_capture'] == capture, 'operational capture')
            else:
                require(event['transition_paid'] == 0, 'unfunded partial transition')
        elif kind == 'repression_fine':
            counts['repression_fines'] += event['amount']
        elif kind == 'political_birth':
            counts['political_births'] += 1
        elif kind == 'political_death':
            counts['political_deaths'] += 1
    require(set(joins) == set(contests), 'paid coalition/contest bijection')
    for key, event in contests.items():
        require(sorted(event['participants']) == sorted(joins[key]), 'participants mismatch')
        installation = installations.get(key)
        require(event['won'] == (installation is not None), 'win/transition mismatch')
        require(event['installed'] == bool(installation and installation['installed']), 'installation mismatch')
    for name in ('extraction_decisions', 'extraction_food', 'targeted_extraction_food',
                 'participation_opportunities', 'participations', 'participation_food',
                 'security_contracts', 'security_wages', 'repression_spending', 'concession_food',
                 'coalition_attempts', 'coalition_wins', 'replacements', 'regime_changes',
                 'elite_captures', 'transition_food', 'repression_fines', 'political_births', 'political_deaths'):
        close(metrics['resistance.' + name], counts[name], name + ' event sum')
    for bucket, metric in (('political_organization', 'participation_food'),
                           ('political_repression', 'repression_spending'), ('political_transition', 'transition_food')):
        require(ledger['outflows'].get(bucket, 0) == counts[metric], 'political outflow ' + bucket)
    path = row['resistance_trajectories']
    if c['resistance_enabled']:
        require(len(path) == 3 * c['horizon'] and
                {(p['tick'], p['society']) for p in path} ==
                {(t, s) for t in range(1, c['horizon'] + 1) for s in range(3)}, 'complete political path')
        grievance = sum(p['population'] * p['grievance_mean'] for p in path if p['population'])
        for p in path:
            require((p['grievance_mean'] is None) == (p['population'] == 0), 'extinction grievance null')
            require(p['initial_regime'] == initial_regimes[p['society']], 'intent-to-treat origin')
        for s in row['societies']:
            for metric in ('extraction_food', 'participations', 'replacements'):
                close(metrics['regime.' + s['initial_regime'] + '.' + metric],
                      local[s['society']][metric], 'initial-regime event aggregation')
    else:
        require(not path and not row['resistance_events'], 'disabled activity')
        grievance = None
    trajectory = row['world_trajectory']
    require([p['tick'] for p in trajectory] == list(range(1, c['horizon'] + 1)), 'world trajectory times')
    histogram = {int(food): count for food, count in row['private_food_histogram'].items()}
    foods = [food for food, n in sorted(histogram.items()) for _ in range(n)]
    require(len(foods) == trajectory[-1]['population'], 'distribution population')
    initial_biomass = sum(s['initial_biomass'] for s in row['societies'])
    initial_people = sum(s['initial_population'] for s in row['societies'])
    require(ledger['initial'] == initial_biomass + initial_people * c['initial_food'], 'initial physical stocks')
    require(ledger['renewable_input'] == sum(g['biomass'] + g['harvest'] for g in row['groups']) -
            initial_biomass, 'renewable biomass reconstruction')
    escrow = (metrics['strategic.treaty_escrow_posted'] - metrics['strategic.treaty_escrow_returned'] -
              metrics['strategic.treaty_escrow_forfeited'])
    require(escrow >= 0 and ledger['remaining'] == sum(foods) + sum(s['bank'] for s in row['societies']) +
            sum(g['biomass'] for g in row['groups']) + escrow, 'remaining material stocks')
    require(initial_people + sum(s['births'] - s['deaths'] for s in row['societies']) == len(foods), 'world demographic identity')
    for s in row['societies']:
        require(s['initial_population'] + s['births'] - s['deaths'] + s['migration_in'] - s['migration_out'] ==
                s['population'], 'site demographic identity')
    totals = {name: sum(s[name] for s in row['societies']) for name in ('food_consumed', 'maintenance_need')}
    independently_derived = dict(population_time_per_founder=sum(p['population'] for p in trajectory) /
        (3 * c['groups_per_society'] * c['founders_per_group']),
        extinct_by_horizon=int(trajectory[-1]['population'] == 0),
        nutrition_fraction=totals['food_consumed'] / totals['maintenance_need'] if totals['maintenance_need'] else None,
        final_private_food_bottom_quintile_mean=avg(foods[:math.ceil(len(foods) / 5)]),
        **{'resistance.extracted_food': counts['extraction_food'], 'resistance.grievance_exposure': grievance,
           'resistance.participants': counts['participations'],
           'resistance.failed_replacements': counts['coalition_attempts'] - counts['replacements'],
           'resistance.successful_replacements': counts['replacements']})
    for name, value in independently_derived.items():
        close(metrics[name], value, 'primary reconstruction ' + name)
    return counts


def audit_postreplacement(row):
    """Rebuild selected site follow-up; never estimate a causal successor effect."""
    counts = Counter()
    path = {(p['tick'], p['society']): p for p in row['resistance_trajectories']}
    installed = [e for e in row['resistance_events'] if e['event'] == 'replacement' and e['installed']]
    records = {(record['tick'], record['society']): record for record in row['postreplacement']}
    require(len(records) == len(installed) == len(row['postreplacement']), 'postreplacement sample bijection')
    horizon = row['config']['horizon']
    for event in installed:
        key = tick, society = event['tick'], event['society']
        record = records[key]
        window = record['requested_followup_ticks']
        require(window == 5, 'declared followup window')
        next_replacement = min((e['tick'] for e in installed if e['society'] == society and e['tick'] > tick),
                               default=horizon + 1)
        final = min(tick + window, horizon, next_replacement - 1)
        followup = [path[t, society] for t in range(tick + 1, final + 1)]
        baseline = path[key]
        require(record['at_replacement'] == baseline and record['observed_followup_ticks'] == len(followup), 'followup start/exposure')
        require(record['last_followup'] == (followup[-1] if followup else None), 'followup endpoint')
        next_censor = next_replacement <= min(tick + window, horizon)
        require(record['censored_by_next_replacement'] == next_censor, 'replacement censoring')
        counts['installed_events'] += 1
        counts['events_with_followup'] += bool(followup)
        counts['events_with_complete_five_tick_window'] += len(followup) == window
        counts['events_without_followup'] += not followup
        counts['followup_observed_ticks'] += len(followup)
        counts['events_censored_by_next_replacement'] += next_censor
        counts['events_horizon_limited_without_earlier_replacement'] += len(followup) < window and not next_censor
        inherited = [e for e in row['resistance_events'] if e['event'] == 'inherited_governance_change'
                     and e['society'] == society and tick < e['tick'] <= final]
        require(record['inherited_governance_changes'] == inherited, 'inherited turnover followup')
        counts['inherited_governance_changes_in_windows'] += len(inherited)
        counts['events_with_inherited_governance_changes'] += bool(inherited)
        leaders = sum(p['population'] > 0 and p['controller'] == event['controller'] for p in followup)
        regimes = sum(p['population'] > 0 and p['regime'] == event['regime'] for p in followup)
        require(record['installed_leader_retained_occupied_ticks'] == leaders and
                record['installed_regime_retained_occupied_ticks'] == regimes, 'retention windows')
        counts['installed_leader_retained_occupied_ticks'] += leaders
        counts['installed_regime_retained_occupied_ticks'] += regimes
        counts['occupied_followup_ticks'] += sum(p['population'] > 0 for p in followup)
        counts['followup_population_person_ticks'] += sum(p['population'] for p in followup)
        for field, flow in (('followup_extraction_food', 'last_extraction'),
                            ('followup_security_person_ticks', 'last_security'),
                            ('followup_concession_food', 'last_concession')):
            value = sum(p[flow] for p in followup) if followup else None
            close(record[field], value, 'postreplacement ' + field)
            if value is not None:
                counts[field] += value
        for field, total in (('followup_food_consumed', 'food_consumed'),
                             ('followup_maintenance_need', 'maintenance_need')):
            value = followup[-1][total] - baseline[total] if followup else None
            close(record[field], value, 'postreplacement ' + field)
            if value is not None:
                counts[field] += value
    return counts


def audit(directory):
    freeze = json.loads((directory / 'resistance_v08_design.json').read_text())
    manifest = json.loads((directory / 'resistance_v08_artifacts.json').read_text())
    require(freeze['freeze_sha256'] == digest({k: v for k, v in freeze.items() if k != 'freeze_sha256'}), 'freeze content hash')
    require(manifest['freeze_sha256'] == freeze['freeze_sha256'], 'manifest freeze')
    require(manifest['provenance'] == freeze['provenance'], 'manifest source')
    require(freeze['world_runs'] == 1080 and freeze['horizon'] == 60 and freeze['seed_ids'] == list(range(8)), '15-arm pilot scope')
    require(sum(len({c['scenario'] for c in cells}) for cells in freeze['designs'].values()) == 15, '15 distinct panel arms')
    for filename, expected in freeze['provenance']['files_sha256'].items():
        require(hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == expected, 'frozen source changed: ' + filename)
    require(digest(freeze['provenance']['files_sha256']) == freeze['provenance']['combined_sha256'], 'combined source hash')
    for filename, expected in manifest['artifacts_sha256'].items():
        require(hashlib.sha256((directory / filename).read_bytes()).hexdigest() == expected, 'artifact hash: ' + filename)
    expected_jobs = {(panel, cell['condition_id'], seed, rotation) for panel, cells in freeze['designs'].items()
                     for cell in cells for seed in freeze['seed_ids'] for rotation in range(3)}
    seen, matching, rows = set(), defaultdict(set), defaultdict(list)
    event_counts, postreplacement = defaultdict(Counter), defaultdict(Counter)
    voice_controls = {}
    for shard in manifest['raw_shards']:
        compressed = (directory / shard['filename']).read_bytes()
        require(hashlib.sha256(compressed).hexdigest() == shard['sha256'] and
                len(compressed) == shard['compressed_bytes'], 'shard hash/byte metadata')
        raw = json.loads(gzip.decompress(compressed))
        require(raw['freeze_sha256'] == freeze['freeze_sha256'] and raw['provenance'] == freeze['provenance'], 'raw provenance')
        require(raw['world_runs'] == len(raw['runs']) == shard['world_runs'], 'shard world count')
        require(shard['runs'] == [{name: row[name] for name in ('condition_id', 'seed', 'rotation')}
                                  for row in raw['runs']], 'shard membership manifest')
        panel = raw['panel']
        for row in raw['runs']:
            key = panel, row['condition_id'], row['seed'], row['rotation']
            require(key in expected_jobs and key not in seen, 'missing/duplicate/unexpected world')
            seen.add(key)
            require(row['config'] == freeze['configurations'][panel][row['condition_id']], 'frozen configuration')
            environment = row['condition_id'].split('/')[0]
            require(environment == raw['environment'] and row['seed'] == raw['seed'], 'shard key')
            for name in ('initial_state_hash', 'initial_identity_hash', 'initial_trait_hash', 'initial_political_hash'):
                matching[environment, row['seed'], name].add(row[name])
            event_counts[panel].update(audit_world(row))
            post = audit_postreplacement(row)
            for group in ('all', 'environment:' + environment, 'panel:' + panel,
                          'panel_environment:' + panel + '/' + environment):
                postreplacement[group].update(post)
            arm = row['condition_id'].split('/')[1]
            if panel == 'institutions' and arm in ('reference', 'zero_voice_preference'):
                ballot_records = [(e['tick'], e['society'], ballot['pid'], ballot['utilities'], ballot['vote'])
                    for e in row['resistance_events'] if e['event'] == 'replacement' and e['installed']
                    for ballot in e['ballots']]
                physical = {name: row[name] for name in ('ledger', 'societies', 'groups',
                    'world_trajectory', 'private_food_histogram', 'resistance_trajectories', 'political_states')}
                voice_controls[environment, row['seed'], row['rotation'], arm] = dict(
                    metric_hash=digest(row['metrics']), physical_hash=digest(physical), ballots=ballot_records)
            rows[panel].append({'condition_id': row['condition_id'], 'seed': row['seed'],
                                'rotation': row['rotation'], 'metrics': row['metrics']})
    require(seen == expected_jobs and len(seen) == manifest['world_runs'], 'complete frozen crossed study')
    require(all(len(values) == 1 for values in matching.values()), 'physical/identity/trait/political matching')
    primary_contrasts, verified = [], Counter()
    for panel, runs in rows.items():
        summary = json.loads((directory / f'resistance_v08_{panel}_summary.json').read_text())
        require(summary['freeze_sha256'] == freeze['freeze_sha256'] and summary['provenance'] == freeze['provenance'], 'summary provenance')
        require(summary['world_runs'] == len(runs), 'summary world count')
        grouped = defaultdict(list)
        for row in runs:
            grouped[row['condition_id'], row['seed']].append(row)
        blocks = {}
        for key, group in grouped.items():
            require({r['rotation'] for r in group} == {0, 1, 2} and len(group) == 3, 'complete seed block')
            blocks[key] = {metric: avg([r['metrics'][metric] for r in group]) for metric in group[0]['metrics']}
        require({(b['condition_id'], b['seed']) for b in summary['seed_blocks']} == set(blocks)
                and len(summary['seed_blocks']) == len(blocks), 'complete summary blocks')
        conditions = {cell['condition_id'] for cell in freeze['designs'][panel]}
        require({level['condition_id'] for level in summary['condition_means']} == conditions
                and len(summary['condition_means']) == len(conditions), 'complete condition levels')
        for block in summary['seed_blocks']:
            for metric, value in block['metrics'].items():
                close(value, blocks[block['condition_id'], block['seed']][metric], 'independent block mean')
                verified['block_metric_means'] += 1
        for level in summary['condition_means']:
            for metric, result in level['metrics'].items():
                values = [blocks[level['condition_id'], seed][metric] for seed in freeze['seed_ids']]
                close(result['mean'], avg(values), 'independent condition mean')
                require(result['missing_seed_blocks'] == sum(v is None for v in values), 'condition missingness')
                verified['condition_metric_means'] += 1
        frozen_contrasts = dict(freeze['planned_contrasts'][panel])
        metrics = set(runs[0]['metrics'])
        expected_contrasts = {(environment, name, metric) for environment in ('abundant', 'constrained', 'scarce')
                              for name in frozen_contrasts for metric in metrics}
        require({(r['environment'], r['contrast'], r['metric']) for r in summary['paired_comparisons']} == expected_contrasts
                and len(summary['paired_comparisons']) == len(expected_contrasts), 'complete planned comparison table')
        for result in summary['paired_comparisons']:
            weights = frozen_contrasts[result['contrast']]
            require(result['weights'] == weights, 'contrast weights')
            values = []
            for seed in freeze['seed_ids']:
                terms = [(weight, blocks[result['environment'] + '/' + arm, seed][result['metric']])
                         for arm, weight in weights.items()]
                values.append(sum(w * value for w, value in terms) if all(value is not None for _, value in terms) else None)
            rebuilt = paired(values, len(freeze['seed_ids']))
            compare_paired(result, rebuilt, 'planned contrast')
            require(result['prespecified_primary'] == (result['metric'] in PRIMARY), 'primary outcome label')
            verified['planned_metric_contrasts'] += 1
            if result['metric'] in PRIMARY:
                primary_contrasts.append(dict(panel=panel, environment=result['environment'],
                    contrast=result['contrast'], metric=result['metric'], weights=weights, **rebuilt))
        regime_metrics = {name.split('.', 2)[2] for name in metrics if name.startswith('regime.')}
        expected_regime_contrasts = {(condition, rival + '_minus_neo_monarchy', metric)
                                    for condition in conditions for rival in ('resident_vote', 'hereditary')
                                    for metric in regime_metrics}
        require({(r['condition_id'], r['contrast'], r['metric']) for r in summary['initial_regime_comparisons']} == expected_regime_contrasts
                and len(summary['initial_regime_comparisons']) == len(expected_regime_contrasts), 'complete initial-regime comparisons')
        for result in summary['initial_regime_levels']:
            values = [blocks[result['condition_id'], seed]['regime.' + result['initial_regime'] + '.' + result['metric']]
                      for seed in freeze['seed_ids']]
            close(result['mean'], avg(values), 'initial-regime mean')
            require(result['missing_seed_blocks'] == sum(v is None for v in values), 'initial-regime level missingness')
            verified['initial_regime_metric_levels'] += 1
        for result in summary['initial_regime_comparisons']:
            rival = result['contrast'].split('_minus_')[0]
            values = []
            for seed in freeze['seed_ids']:
                block = blocks[result['condition_id'], seed]
                a, b = block['regime.' + rival + '.' + result['metric']], block['regime.neo_monarchy.' + result['metric']]
                values.append(a - b if a is not None and b is not None else None)
            compare_paired(result, paired(values, 8), 'initial-regime paired contrast')
            verified['initial_regime_metric_contrasts'] += 1
    voice = Counter()
    for environment in ('abundant', 'constrained', 'scarce'):
        for seed in range(8):
            for rotation in range(3):
                a, b = (voice_controls[environment, seed, rotation, arm]
                        for arm in ('reference', 'zero_voice_preference'))
                voice['matched_world_pairs'] += 1
                voice['identical_metric_world_pairs'] += a['metric_hash'] == b['metric_hash']
                voice['identical_physical_path_world_pairs'] += a['physical_hash'] == b['physical_hash']
                require(len(a['ballots']) == len(b['ballots']), 'voice control ballot exposure')
                changed = False
                for first, second in zip(a['ballots'], b['ballots']):
                    require(first[:3] == second[:3], 'voice control matched constitutional actors')
                    voice['matched_ballots'] += 1
                    voice['unchanged_ballot_votes'] += first[4] == second[4]
                    for regime in ('neo_monarchy', 'resident_vote', 'hereditary'):
                        different = first[3][regime] != second[3][regime]
                        voice['changed_regime_utility_entries'] += different
                        changed |= different
                voice['world_pairs_with_constitutional_ballots'] += bool(a['ballots'])
                voice['world_pairs_with_changed_constitutional_utilities'] += changed
                if a['ballots']:
                    require(changed, 'zero voice preference failed to alter exposed utilities')
    return dict(schema='institutional-lab/v08-independent-results-audit/v1', passed=True,
        audit_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        freeze_sha256=freeze['freeze_sha256'], source_sha256=freeze['provenance']['combined_sha256'],
        world_runs=len(seen), panel_arms=15, independent_seeds=8, rotations=3, horizon=60,
        raw_shards=len(manifest['raw_shards']), artifact_hashes_verified=len(manifest['artifacts_sha256']),
        event_totals={panel: dict(counts) for panel, counts in event_counts.items()},
        postreplacement_selected_site_windows={group: dict(counts) for group, counts in postreplacement.items()},
        zero_voice_preference_matched_control=dict(voice),
        comparisons_verified=dict(verified), primary_contrasts=primary_contrasts,
        limits=['Independent arithmetic reconstruction, not independent empirical data or a different behavioral model',
                'This artifact audit does not reconstruct omitted individual genotype/holding histories; separate engine tests cover their invariants',
                'Seed-block uncertainty describes this simulator only; intervals unadjusted for multiple comparisons',
                'Regime contrasts are initial-site assignments; migration, policy adaptation and selection mediate outcomes',
                'Nonlethal postproduction politics, free information and institutional inertia retain declared scope limits',
                'Selected postreplacement observations are not causal effects of a successor or a real political system'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=ROOT / 'examples')
    parser.add_argument('--output', type=Path, default=ROOT / 'validation/v08-independent-results.json')
    args = parser.parse_args()
    report = audit(args.directory)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({key: report[key] for key in ('passed', 'world_runs', 'raw_shards', 'comparisons_verified')}))


if __name__ == '__main__':
    main()
