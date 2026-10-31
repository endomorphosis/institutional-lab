"""Independent raw-panel audit; does not import experiment aggregation functions.

Run from repository root after final panels exist:
python3 validation/v07_coevolution_verify.py > validation/v07-independent-experiment-audit.json
"""
from collections import defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {'competition': 360, 'introductions': 864, 'institutions': 432}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def equal(actual, expected, message):
    if actual is None or expected is None:
        require(actual is expected, message)
    elif isinstance(expected, int):
        require(actual == expected, message)
    elif isinstance(expected, float):
        require(math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-10), message)
    elif isinstance(expected, list):
        require(len(actual) == len(expected), message)
        for a, b in zip(actual, expected):
            equal(a, b, message)
    else:
        require(actual == expected, message)


def full_mean(values):
    return mean(values) if values and all(v is not None for v in values) else None


def compare_stats(row, values):
    finite = [x for x in values if x is not None]
    n = len(finite)
    equal(row['seed_blocks'], n, 'independent seed denominator')
    equal(row['missing_seed_blocks'], len(values) - n, 'missing seed blocks')
    equal(row['mean_difference'], mean(finite) if n else None, 'paired mean')
    equal(row['sample_sd'], stdev(finite) if n > 1 else None, 'sample standard deviation')
    interval = None
    if n > 1:
        # Prespecified panels use at most eight independent seeds.
        critical = {1:12.706205, 2:4.302653, 3:3.182446, 4:2.776445,
                    5:2.570582, 6:2.446912, 7:2.364624}[n-1]
        half = critical * stdev(finite) / math.sqrt(n)
        interval = [mean(finite) - half, mean(finite) + half]
    equal(row['approximate_t95'], interval, 'paired approximate t interval')


def audit_intro(row, horizon):
    intro = row['introductions'][0]
    path = row['marker_trajectory']
    equal([point['tick'] for point in path], list(range(horizon + 1)), 'full marker path')
    require(len(row['introductions']) == 1 and intro['tick'] == 0, 'one tick-zero introduction')
    equal(path[0]['marker_mass'], 1, 'initial marker mass')
    equal(path[0]['marker_frequency'], 1/36, 'global rarity')
    equal(path[0]['focal_group_marker_frequency'], 1/6, 'local rarity')
    for point in path:
        n, mass = point['population'], point['marker_mass']
        require(0 <= mass <= n + 1e-10, 'marker mass bounds')
        equal(point['marker_frequency'], mass/n if n else None, 'global marker denominator')
        equal(sum(g['population'] for g in point['by_group']), n, 'group population sum')
        equal(sum(g['marker_mass'] for g in point['by_group']), mass, 'group marker sum')
        focal = next(g for g in point['by_group'] if g['group'] == intro['group'])
        equal(point['focal_group_population'], focal['population'], 'focal local population')
        equal(point['focal_group_marker_mass'], focal['marker_mass'], 'focal local mass')
        equal(point['focal_group_marker_frequency'], focal['marker_mass']/focal['population']
              if focal['population'] else None, 'local marker denominator')
        if intro['channel'] == 'genetic':
            require(int(mass) == mass, 'genetic origin integrality')
            if not intro['neutral']:
                equal(point['focal_allele_count'], mass, 'mutation-free focal allele versus origin')
    extinct = next((p['tick'] for p in path if p['population'] == 0), None)
    loss = next((p['tick'] for p in path if p['population'] > 0 and p['marker_mass'] == 0), None)
    fixed = next((p['tick'] for p in path if p['population'] > 0 and p['marker_mass'] == p['population']), None)
    fate = ('loss' if loss is not None and (extinct is None or loss < extinct) else
            'world_extinction' if extinct is not None else 'fixation' if fixed is not None else 'right_censored')
    for name in ('loss', 'world_extinction', 'fixation', 'right_censored'):
        equal(row['metrics']['introduction_fate_' + name], int(fate == name), 'fate classification')
    equal(row['metrics']['introduction_mass_time'], sum(p['marker_mass'] for p in path[1:]), 'marker mass-time')


def audit(panel):
    path = ROOT / 'examples' / f'coevolution_v07_{panel}.json.gz'
    report = json.loads(gzip.decompress(path.read_bytes()))
    require(report['world_runs'] == len(report['runs']) == EXPECTED[panel], 'complete planned world count')
    require(report['independent_seeds'] == 8 and report['horizon'] == 90, 'frozen seed count/horizon')
    for name, digest in report['provenance']['files_sha256'].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, 'source provenance: ' + name)
    encoded = json.dumps(report['provenance']['files_sha256'], sort_keys=True, separators=(',', ':')).encode()
    require(hashlib.sha256(encoded).hexdigest() == report['provenance']['combined_sha256'], 'combined source digest')
    cells = {c['condition_id']: c for c in report['design']}
    grouped, hashes, starts = defaultdict(list), defaultdict(set), defaultdict(set)
    for row in report['runs']:
        key = (row['condition_id'], row['seed'])
        grouped[key].append(row)
        cell = cells[row['condition_id']]
        for field in ('initial_state_hash', 'initial_identity_hash', 'initial_trait_hash'):
            family = cell['matching_family'] if field == 'initial_trait_hash' else 'common'
            hashes[(cell['environment'], row['seed'], field, family)].add(row[field])
        ledger = row['ledger']
        equal(ledger['initial'] + ledger['renewable_input'], ledger['remaining'] + sum(ledger['outflows'].values()), 'exact food identity')
        require(ledger['balance'] == 0, 'food balance')
        population = row['metrics']['population']
        equal(sum(s['population'] for s in row['societies']), population, 'world population')
        histogram = row['private_food_histogram']
        equal(sum(histogram.values()), population, 'private-food census')
        private_food = sum(int(food) * count for food, count in histogram.items())
        physical_stock = private_food + sum(g['biomass'] for g in row['groups']) + \
            sum(s['bank'] for s in row['societies']) + ledger.get('escrow', 0)
        equal(ledger['remaining'], physical_stock, 'independent physical-stock reconstruction')
        metrics = row['metrics']
        equal(metrics['strategic.credit_food'], metrics['strategic.credit_repaid'] +
              metrics['strategic.credit_defaulted'] + ledger.get('credit_outstanding', 0),
              'credit claim ledger distinct from physical food')
        equal(metrics['strategic.treaty_escrow_posted'], metrics['strategic.treaty_escrow_returned'] +
              metrics['strategic.treaty_escrow_forfeited'] + ledger.get('escrow', 0), 'escrow transfer ledger')
        equal(metrics['agency.private_levy_food'], sum(metrics['agency.' + category + '_levy_food']
              for category in ('nonvoter','dissenting_voter','approving_voter')), 'levy-incidence accounting')
        for society in row['societies']:
            equal(society['population'], society['initial_population'] + society['births'] - society['deaths'] +
                  society['migration_in'] - society['migration_out'], 'society demographic identity')
        for locus, events in row['trait_ledger'].items():
            for bit in (0, 1):
                other = 1-bit
                expected = row['initial_trait_counts'][locus][str(bit)] + events[f'birth_inherited_{bit}'] + \
                    events[f'mutation_{other}_to_{bit}'] - events[f'mutation_{bit}_to_{other}'] - events[f'deaths_{bit}'] + \
                    events[f'intervention_{other}_to_{bit}'] - events[f'intervention_{bit}_to_{other}']
                equal(row['trait_counts'][locus][str(bit)], expected, 'trait event identity')
            equal(sum(row['trait_counts'][locus].values()), population, 'trait census denominator')
        if panel == 'introductions':
            audit_intro(row, report['horizon'])
            intro = row['introductions'][0]
            before = {name: intro[name] for name in ('tick','pid','group','society','age','food','offspring',
                      'matured_offspring','genome_before','attitudes_before','ideology_before','strategy_before')}
            starts[(cell['environment'],row['seed'],row['rotation'],cell['matching_family'])].add(json.dumps(before, sort_keys=True))
    require(all(len(values) == 1 for values in hashes.values()), 'initial state matching')
    require(all(len(values) == 1 for values in starts.values()), 'introduction state matching')
    require(set(grouped) == {(condition, seed) for condition in cells for seed in range(8)}, 'complete seed blocks')
    blocks = {}
    for key, rows in grouped.items():
        require(len(rows) == 3 and {r['rotation'] for r in rows} == {0,1,2}, 'three unique site rotations')
        blocks[key] = {metric: full_mean([r['metrics'].get(metric) for r in rows]) for metric in report['metrics']}
    for reported in report['seed_blocks']:
        expected = blocks[(reported['condition_id'], reported['seed'])]
        for metric in report['metrics']:
            equal(reported['metrics'][metric], expected[metric], 'rotation-averaged seed block')
    for row in report['paired_comparisons']:
        values = []
        for seed in range(8):
            a = blocks[(row['environment'] + '/' + row['treatment'], seed)][row['metric']]
            b = blocks[(row['environment'] + '/' + row['baseline'], seed)][row['metric']]
            values.append(a-b if a is not None and b is not None else None)
        compare_stats(row, values)
    for row in report['initial_regime_comparisons']:
        rival, base = row['contrast'].split('_minus_')
        values = []
        for seed in range(8):
            block = blocks[(row['condition_id'], seed)]
            a,b = block[f'regime.{rival}.{row["metric"]}'],block[f'regime.{base}.{row["metric"]}']
            values.append(a-b if a is not None and b is not None else None)
        compare_stats(row, values)
    return dict(panel=panel, world_runs=len(report['runs']), condition_seed_blocks=len(blocks),
                independent_seed_ids=list(range(8)),
                paired_comparisons=len(report['paired_comparisons']),
                initial_regime_comparisons=len(report['initial_regime_comparisons']),
                artifact_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), status='passed')


if __name__ == '__main__':
    panels = [audit(panel) for panel in EXPECTED]
    manifest = json.loads((ROOT / 'examples' / 'coevolution_v07_artifacts.json').read_text())
    for name, digest in manifest['artifacts_sha256'].items():
        require(hashlib.sha256((ROOT / 'examples' / name).read_bytes()).hexdigest() == digest, 'artifact hash: ' + name)
    print(json.dumps(dict(status='passed', artifact_manifest_hashes=len(manifest['artifacts_sha256']),
                         panels=panels), indent=2))
