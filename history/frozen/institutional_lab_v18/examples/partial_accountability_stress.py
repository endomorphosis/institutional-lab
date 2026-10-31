"""Post-hoc mechanism-coverage panel: accountability=.5, not winner selection.

The main prespecified endpoints q=0 and q=1 fail to exercise actual detected
profitable diversion. This full intermediate-q slice tests mechanism coverage.
Engine and main runner are unmodified.
"""
from concurrent.futures import ProcessPoolExecutor
import hashlib
from itertools import product
import json
from pathlib import Path
from statistics import mean
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.stress_experiments import _factorial_job,summarize_runs,METRICS


def main():
    root=Path(__file__).resolve().parents[1]
    engine_path=root/'institutional_lab/multilevel.py'
    runner_path=root/'institutional_lab/stress_experiments.py'
    hashes={'engine_source_sha256':hashlib.sha256(engine_path.read_bytes()).hexdigest(),
            'runner_source_sha256':hashlib.sha256(runner_path.read_bytes()).hexdigest()}
    start=time.monotonic()
    design=[]
    for environment,temptation,genetic,exit_p in product(('abundant','constrained','scarce'),(1,5),(0.,.5),(0.,.1)):
        design.append(dict(condition_id=f'posthoc_q05_{len(design):02d}',environment=environment,
            defection_temptation=temptation,genetic_strength=genetic,accountability=.5,exit_probability=exit_p))
    jobs=[(cell,seed,rotation,30) for cell in design for seed in range(30) for rotation in range(3)]
    with ProcessPoolExecutor(max_workers=4) as pool:runs=list(pool.map(_factorial_job,jobs,chunksize=6))
    if hashlib.sha256(engine_path.read_bytes()).hexdigest()!=hashes['engine_source_sha256'] or hashlib.sha256(runner_path.read_bytes()).hexdigest()!=hashes['runner_source_sha256']:
        raise RuntimeError('source changed during post-hoc panel')
    coverage=[]
    for environment in ('abundant','constrained','scarce'):
        ids={c['condition_id'] for c in design if c['environment']==environment}
        for regime in ('neo_monarchy','resident_vote','hereditary'):
            societies=[s for r in runs if r['condition_id'] in ids for s in r['societies'] if s['initial_regime']==regime]
            coverage.append(dict(environment=environment,initial_regime=regime,site_runs=len(societies),
                mean_population=mean(s['population'] for s in societies),
                total_diverted_food=sum(s['diversion'] for s in societies),
                total_detected_diversions=sum(s['detected_diversion'] for s in societies),
                total_controller_turnovers=sum(s['controller_turnovers'] for s in societies),
                limits='Turnovers include death/succession and institutional adoption, not solely accountability removals'))
    report={**hashes,'schema':'institutional-lab/partial-accountability/v1',
        'design_status':'POST_HOC_MECHANISM_COVERAGE_NOT_PRESPECIFIED_MAIN',
        'rationale':'q=0 and q=1 main endpoints do not exercise detected profitable diversion',
        'design':design,'world_runs':len(runs),'independent_seeds_per_cell':30,'horizon':30,
        'coverage':coverage,'runs':runs,**summarize_runs(runs,METRICS),
        'limits':['All24 intermediate-q cells included, no outcome-based pruning',
                  'Same engine and runner as prespecified panels; no performance tuning',
                  'Accountability is effective detection/enforcement probability in the stated model',
                  'Turnovers include several mechanisms and do not individually prove removal caused by detection']}
    output=root/'examples'
    (output/'stress_v04_partial_accountability.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    (output/'stress_v04_partial_accountability_summary.json').write_text(json.dumps({k:v for k,v in report.items() if k not in ('runs','seed_blocks')},indent=2)+'\n')
    print(json.dumps(dict(world_runs=len(runs),seconds=time.monotonic()-start,coverage=coverage),indent=2))

if __name__=='__main__':main()
