"""Verify frozen v0.6 panels, historical v0.5 parity and exact replay samples."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from institutional_lab.strategic_experiments import PANELS, _job, source_provenance


def verify(directory):
    manifest = json.loads((directory / 'strategic_v06_artifacts.json').read_text())
    freeze = json.loads((directory / 'strategic_v06_design.json').read_text())
    source = source_provenance()
    if source != manifest['provenance'] or source != freeze['provenance']:
        raise RuntimeError('current sources differ from frozen archived sources')
    for filename, digest in manifest['artifacts_sha256'].items():
        if hashlib.sha256((directory / filename).read_bytes()).hexdigest() != digest:
            raise RuntimeError('artifact checksum mismatch: ' + filename)
    reports = []
    replay_samples = []
    historical_samples = 0
    world_runs = 0
    for panel in PANELS:
        report = json.loads((directory / f'strategic_v06_{panel}.json').read_text())
        if report['provenance'] != source or freeze['designs'][panel] != report['design']:
            raise RuntimeError('panel source or design differs from freeze')
        if report['horizon'] != freeze['horizon']:
            raise RuntimeError('panel horizon differs from freeze')
        if sorted({row['seed'] for row in report['runs']}) != freeze['seeds']:
            raise RuntimeError('panel seeds differ from freeze')
        if report['world_runs'] != len(report['runs']):
            raise RuntimeError('world count mismatch')
        if any(row['ledger']['balance'] != 0 for row in report['runs']):
            raise RuntimeError('unbalanced resource ledger')
        for row in report['runs']:
            metrics = row['strategic_metrics']
            escrow = (metrics['treaty_escrow_posted'] - metrics['treaty_escrow_returned'] -
                      metrics['treaty_escrow_forfeited'])
            credit = metrics['credit_food'] - metrics['credit_repaid'] - metrics['credit_defaulted']
            if escrow != row['ledger'].get('escrow', 0):
                raise RuntimeError('escrow account mismatch')
            if credit != row['ledger'].get('credit_outstanding', 0):
                raise RuntimeError('credit claim mismatch')
        if panel in ('mechanisms', 'institutions'):
            archived = json.loads((ROOT / 'examples' / f'conflict_v05_{panel}.json').read_text())
            old_index = {(row['condition_id'], row['seed'], row['rotation']): row
                         for row in archived['runs']}
            for row in report['runs']:
                if row['engine'] != 'v05':
                    continue
                key = (row['condition_id'].replace('/legacy_v05', '/reference'),
                       row['seed'], row['rotation'])
                if key not in old_index:
                    # A user-specified larger seed count has no stored comparator.
                    continue
                old = old_index[key]
                if row['config'] != old['config']:
                    continue  # Different user-specified horizon is not an old-run replay.
                for field in ('initial_state_hash', 'initial_identity_hash', 'ledger',
                              'conflict_metrics', 'group_conflict', 'societies', 'groups'):
                    if row[field] != old[field]:
                        raise RuntimeError(f'historical v0.5 mismatch: {panel} {key} {field}')
                if any(row['metrics'].get(key) != value for key, value in old['metrics'].items()):
                    raise RuntimeError('historical v0.5 numerical metric mismatch')
                historical_samples += 1
        cells = {cell['condition_id']: cell for cell in report['design']}
        for prior in report['runs']:
            if prior['seed'] != 0 or prior['rotation'] != 0 or not prior['condition_id'].endswith('/reference'):
                continue
            fresh = _job((cells[prior['condition_id']], prior['seed'], prior['rotation'],
                          report['horizon'], panel))
            fresh = json.loads(json.dumps(fresh))
            # Normalized event/outflow zeros are the only archive additions.
            for key, value in prior['metrics'].items():
                if key not in fresh['metrics'] and key.startswith('outflow.') and value == 0:
                    fresh['metrics'][key] = 0
            if fresh != prior:
                different = [key for key in fresh if fresh[key] != prior.get(key)]
                raise RuntimeError(f'exact replay mismatch {panel} {prior["condition_id"]}: {different}')
            replay_samples.append(dict(panel=panel, condition_id=prior['condition_id'],
                                       seed=0, rotation=0, exact_replay=True))
        world_runs += report['world_runs']
        reports.append(dict(panel=panel, world_runs=report['world_runs'],
                            independent_seeds=report['independent_seeds'],
                            design_sha256=report['design_sha256'],
                            legacy_parity=report['legacy_parity']))
    return dict(schema='institutional-lab/strategic-experiment-verification/v1',
                provenance=source, frozen_utc=freeze['frozen_utc'], panels=reports,
                world_runs=world_runs, all_resource_ledgers_balanced=True,
                all_escrow_and_credit_accounts_balanced=True,
                historical_v05_archived_worlds_matched=historical_samples,
                exact_replay_samples=replay_samples,
                artifacts_sha256=manifest['artifacts_sha256'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input-dir', type=Path, default=ROOT / 'examples')
    parser.add_argument('--output', type=Path, default=ROOT / 'examples' / 'strategic_v06_provenance.json')
    args = parser.parse_args()
    report = verify(args.input_dir)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(dict(world_runs=report['world_runs'],
                         historical_worlds=report['historical_v05_archived_worlds_matched'],
                         replay_samples=len(report['exact_replay_samples']),
                         all_balanced=True)))


if __name__ == '__main__':
    main()
