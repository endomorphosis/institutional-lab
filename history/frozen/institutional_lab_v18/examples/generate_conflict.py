"""Reproduce the prespecified conflict panels and archive compact run-level data."""
import argparse
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.conflict_experiments import run_panel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seeds', type=int, default=12)
    parser.add_argument('--horizon', type=int, default=30)
    parser.add_argument('--panel', choices=('all', 'mechanisms', 'institutions', 'ecology'), default='all')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if min(args.workers, args.seeds, args.horizon) < 1:
        parser.error('workers, seeds and horizon must be positive')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for panel in ('mechanisms', 'institutions', 'ecology'):
        if args.panel not in ('all', panel):
            continue
        start = time.monotonic()
        report = run_panel(panel=panel, seeds=args.seeds, horizon=args.horizon, workers=args.workers)
        path = args.output_dir / f'conflict_v05_{panel}.json'
        path.write_text(json.dumps(report, separators=(',', ':'), allow_nan=False) + '\n')
        summary = {k: v for k, v in report.items() if k not in ('runs', 'seed_blocks')}
        summary_path = args.output_dir / f'conflict_v05_{panel}_summary.json'
        summary_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
        print(json.dumps(dict(panel=panel, world_runs=report['world_runs'],
                              seconds=time.monotonic()-start, bytes=path.stat().st_size)), flush=True)


if __name__ == '__main__':
    main()
