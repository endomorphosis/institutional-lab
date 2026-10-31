"""Independent artifact replay checks; no generated outcomes or source edits."""
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from institutional_lab.coevolution_experiments import (
    PANELS, activation_checks, design, institution_summary, planned_comparisons,
    regime_rotations, source_provenance, summarize_blocks, validate_introduction_matching,
)


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    folder = ROOT / 'examples'
    manifest = json.loads((folder / 'coevolution_v07_artifacts.json').read_text())
    expected = source_provenance()
    check(manifest['provenance'] == expected, 'current sources differ from frozen sources')
    for filename, digest in manifest['artifacts_sha256'].items():
        check(hashlib.sha256((folder / filename).read_bytes()).hexdigest() == digest,
              'artifact hash mismatch: ' + filename)
    report = dict(source_sha256=expected['combined_sha256'], panels={}, world_runs=0)
    for panel in PANELS:
        data = json.loads(gzip.decompress((folder / f'coevolution_v07_{panel}.json.gz').read_bytes()))
        check(data['provenance'] == expected, 'panel source mismatch')
        runs, cells = data['runs'], design(panel)
        check(len(runs) == len(cells) * 3 * 8, 'world count mismatch')
        summary = summarize_blocks(runs, cells)
        for field, values in summary.items():
            check(data[field] == values, 'summary replay failed: ' + field)
        check(data['paired_comparisons'] == planned_comparisons(summary['seed_blocks'], panel),
              'paired comparisons replay failed')
        for field, values in institution_summary(summary['seed_blocks']).items():
            check(data[field] == values, 'institution summary replay failed: ' + field)
        check(data['activation_checks'] == activation_checks(runs, cells), 'activation replay failed')
        origins = 0
        for row in runs:
            metrics, ledger = row['metrics'], row['ledger']
            check(ledger['initial'] + ledger['renewable_input'] == ledger['remaining'] + sum(ledger['outflows'].values()),
                  'resource identity failed')
            check(ledger['balance'] == 0, 'resource balance nonzero')
            check(tuple(s['initial_regime'] for s in row['societies']) == regime_rotations()[row['rotation']],
                  'initial regime permutation mismatch')
            check(metrics['coevolution.trait_births'] == metrics['births'], 'birth channel mismatch')
            check(metrics['coevolution.trait_deaths'] == metrics['deaths'], 'death channel mismatch')
            check(metrics['selection_max_absolute_residual'] < 1e-10, 'selection decomposition residual')
            for locus, counts in row['trait_counts'].items():
                e = row['trait_ledger'][locus]
                for a in (0, 1):
                    b = 1 - a
                    predicted = (row['initial_trait_counts'][locus][str(a)] + e[f'birth_inherited_{a}']
                        + e[f'mutation_{b}_to_{a}'] - e[f'mutation_{a}_to_{b}'] - e[f'deaths_{a}']
                        + e[f'intervention_{b}_to_{a}'] - e[f'intervention_{a}_to_{b}'])
                    check(predicted == counts[str(a)], 'trait allele ledger failed')
                check(sum(counts.values()) == metrics['population'], 'trait population denominator failed')
            for axis, counts in row['final_identity_counts'].items():
                check(sum(counts.values()) == metrics['population'], 'social count denominator failed')
                for key, value in counts.items():
                    check(sum(group['identity_counts'][axis][key] for group in row['final_group_cultures']) == value,
                          'social identity group aggregate failed')
            if panel == 'introductions':
                origins += 1
                intro, path = row['introductions'][0], row['marker_trajectory']
                check(len(path) == 91 and path[0]['marker_mass'] == 1, 'rare origin path incomplete')
                check(path[0]['marker_frequency'] == 1 / 36 and path[0]['focal_group_marker_frequency'] == 1 / 6,
                      'local/global initial rarity mismatch')
                fate = sum(metrics['introduction_fate_' + name] for name in
                           ('loss', 'world_extinction', 'fixation', 'right_censored'))
                check(fate == 1, 'fates do not partition runs')
                check(row['config']['trait_mutation'] == row['config']['attitude_mutation'] == 0,
                      'clean invasion has mutation')
                if intro['channel'] == 'genetic' and not intro['neutral']:
                    final = row['trait_counts'][intro['locus']][str(intro['new'])]
                    check(final == path[-1]['marker_mass'], 'rare allele and same-locus origin diverge without mutation')
                if intro['channel'] == 'cultural':
                    for locus in ('ingroup_help', 'outgroup_hostility'):
                        attitude = metrics['culture.' + locus + '.mean_attitude']
                        realized = (attitude - .5) * metrics['population'] if attitude is not None else 0.
                        predicted = (intro['attitudes'][locus] - .5) * path[-1]['marker_mass']
                        check(math.isclose(realized, predicted, abs_tol=1e-8), 'cultural influence does not explain attitude change')
        if panel == 'introductions':
            check(validate_introduction_matching(runs, cells) == data['introduction_matching'], 'pre-introduction match failed')
            index = {(row['condition_id'], row['seed'], row['rotation']): row for row in runs}
            for row in runs:
                if row['condition_id'].endswith('/neutral_cultural_marker'):
                    duplicate = index[(row['condition_id'].replace('/neutral_cultural_marker', '/neutral_reverse_cultural_marker'), row['seed'], row['rotation'])]
                    check(row['metrics'] == duplicate['metrics'], 'duplicate neutral cultural controls changed behavior')
        report['panels'][panel] = dict(world_runs=len(runs), independent_seeds=8,
            marker_paths_checked=origins, conservation=True, source_and_artifact_hashes=True,
            matched_seed_block_summaries_replayed=True)
        report['world_runs'] += len(runs)
    path = ROOT / 'validation' / 'v07-experiment-verification.json'
    path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
