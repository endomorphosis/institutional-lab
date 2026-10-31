"""Reproduce v0.6's frozen panels without modifying any v0.5 artifact."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.strategic_experiments import PANELS, design, run_panel, source_provenance


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seeds', type=int, default=12)
    parser.add_argument('--horizon', type=int, default=30)
    parser.add_argument('--panel', choices=('all',) + PANELS, default='all')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if min(args.workers, args.seeds, args.horizon) < 1:
        parser.error('workers, seeds and horizon must be positive')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    expected_provenance = source_provenance()
    freeze = dict(schema='institutional-lab/strategic-design-freeze/v1',
                  frozen_utc=datetime.now(timezone.utc).isoformat(),
                  provenance=expected_provenance, seeds=list(range(args.seeds)),
                  horizon=args.horizon, panel=args.panel,
                  designs={panel: design(panel) for panel in PANELS
                           if args.panel in ('all', panel)})
    freeze_path = args.output_dir / 'strategic_v06_design.json'
    freeze_path.write_text(json.dumps(freeze, indent=2, allow_nan=False) + '\n')
    artifacts = {freeze_path.name: hashlib.sha256(freeze_path.read_bytes()).hexdigest()}
    for panel in PANELS:
        if args.panel not in ('all', panel):
            continue
        start = time.monotonic()
        report = run_panel(panel=panel, seeds=args.seeds, horizon=args.horizon, workers=args.workers)
        if report['provenance'] != expected_provenance:
            raise RuntimeError('source changed between panels; discard and rerun all panels')
        path = args.output_dir / f'strategic_v06_{panel}.json'
        path.write_text(json.dumps(report, separators=(',', ':'), allow_nan=False) + '\n')
        summary = {key: value for key, value in report.items() if key not in ('runs', 'seed_blocks')}
        summary_path = args.output_dir / f'strategic_v06_{panel}_summary.json'
        summary_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
        for item in (path, summary_path):
            artifacts[item.name] = hashlib.sha256(item.read_bytes()).hexdigest()
        print(json.dumps(dict(panel=panel, world_runs=report['world_runs'],
                              seconds=time.monotonic() - start, bytes=path.stat().st_size,
                              source_sha256=report['provenance']['combined_sha256'])), flush=True)
    manifest = dict(artifacts_sha256=artifacts, panel=args.panel, seeds=args.seeds,
                    horizon=args.horizon, provenance=expected_provenance)
    (args.output_dir / 'strategic_v06_artifacts.json').write_text(
        json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
