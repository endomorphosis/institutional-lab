"""Run four structural controls; raw seed-level summaries remain in the JSON."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
import statistics
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.tag_baseline import Parameters, run


def worker(job):
    seed, tags, local, ticks = job
    return run(seed, ticks, Parameters(tags=tags, local_offspring=local), min(ticks, 100))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seeds', type=int, default=30)
    parser.add_argument('--ticks', type=int, default=1000)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('tag_baseline_results.json'))
    args = parser.parse_args()
    if min(args.seeds, args.ticks, args.workers) < 1:
        parser.error('seeds, ticks, workers must be positive')
    jobs = [(s,t,l,args.ticks) for t in (True,False) for l in (True,False) for s in range(args.seeds)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        runs = list(pool.map(worker, jobs))
    summary = []
    for tags in (True, False):
        for local in (True, False):
            selected = [r for r in runs if r['parameters']['tags']==tags and r['parameters']['local_offspring']==local]
            values = [r['tail_mean_cooperation'] for r in selected]
            summary.append(dict(tags=tags, local_offspring=local, seeds=len(selected),
                mean_cooperation=statistics.mean(values),
                sample_sd_cooperation=statistics.stdev(values) if len(values)>1 else None,
                mean_population=statistics.mean(r['tail_mean_population'] for r in selected),
                mean_strategy_frequencies={s:statistics.mean(r['tail_strategy_frequencies'][s] for r in selected) for s in ('D','E','T','H')}))
    value = dict(model='independent approximate spatial tag control, not empirical evidence',
        source_urls=['https://escholarship.org/content/qt6jf3n0n5/qt6jf3n0n5.pdf',
                     'https://jasss.soc.surrey.ac.uk/16/3/7.html'],
        conventions=['newborns face mortality on their birth tick',
            'no-tag condition has one mutable action bit',
            'random child placement tries at most four uniform cells with replacement',
            'interaction statistics precede reproduction and mortality; strategy counts follow mortality',
            'same numeric seeds across conditions are not common random histories'],
        summary=summary, runs=runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
