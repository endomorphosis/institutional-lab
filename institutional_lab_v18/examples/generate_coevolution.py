"""Freeze and reproduce compact v0.7 panels; never replace prior version results."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.coevolution_experiments import (
    DEFAULT_HORIZON, DEFAULT_SEEDS, PANELS, design, run_panel, source_provenance,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seeds', type=int, default=DEFAULT_SEEDS)
    parser.add_argument('--horizon', type=int, default=DEFAULT_HORIZON)
    parser.add_argument('--panel', choices=('all',) + PANELS, default='all')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if min(args.workers, args.seeds, args.horizon) < 1:
        parser.error('workers, seeds and horizon must be positive')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    expected = source_provenance()
    freeze = dict(schema='institutional-lab/coevolution-design-freeze/v1',
        frozen_utc=datetime.now(timezone.utc).isoformat(), provenance=expected,
        seeds=list(range(args.seeds)), horizon=args.horizon, panel=args.panel,
        designs={panel: design(panel) for panel in PANELS if args.panel in ('all', panel)})
    path = args.output_dir / 'coevolution_v07_design.json'
    path.write_text(json.dumps(freeze, indent=2, allow_nan=False) + '\n')
    artifacts = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()}
    for panel in PANELS:
        if args.panel not in ('all', panel):
            continue
        start = time.monotonic()
        report = run_panel(panel=panel, seeds=args.seeds, horizon=args.horizon, workers=args.workers)
        if report['provenance'] != expected:
            raise RuntimeError('source changed between panels; discard and rerun all')
        raw = (json.dumps(report, separators=(',', ':'), allow_nan=False) + '\n').encode()
        path = args.output_dir / f'coevolution_v07_{panel}.json.gz'
        path.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
        summary = {key: value for key, value in report.items() if key not in ('runs', 'seed_blocks')}
        summary_path = args.output_dir / f'coevolution_v07_{panel}_summary.json'
        summary_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
        for item in (path, summary_path):
            artifacts[item.name] = hashlib.sha256(item.read_bytes()).hexdigest()
        print(json.dumps(dict(panel=panel, world_runs=report['world_runs'],
            seconds=time.monotonic() - start, compressed_bytes=path.stat().st_size,
            uncompressed_bytes=len(raw), source_sha256=expected['combined_sha256'])), flush=True)
    manifest = dict(artifacts_sha256=artifacts, panel=args.panel, seeds=args.seeds,
                    horizon=args.horizon, provenance=expected)
    (args.output_dir / 'coevolution_v07_artifacts.json').write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
