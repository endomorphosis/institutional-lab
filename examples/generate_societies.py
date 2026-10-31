"""Recreate raw and compact synthetic diagnostics, no survivor filtering."""
import json
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from institutional_lab.societies import run_experiment, paired_experiments

ROOT = Path(__file__).parent

def compact(run):
    out = {k:v for k,v in run.items() if k != 'trace'}
    out['choice_counts'] = dict(Counter(v['decision']['selected_policy']
        for row in run['trace'] for v in row['sites'].values() if v['decision']))
    # Mobility returns a list of committed movement records.
    out['migration_events'] = [row['migration'] for row in run['trace'] if row.get('migration')]
    out['trace_omitted'] = True
    return out

def save(name, value):
    (ROOT/name).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')

if __name__ == '__main__':
    baseline = run_experiment(0, 60)
    save('society_seed0_h60.json', baseline)
    paired = paired_experiments(seeds=range(3), horizon=60)
    paired['runs'] = [compact(r) for r in paired['runs']]
    save('society_paired_seeds0_2_h60.json', paired)
    diagnostics = {
        'mutation_and_migration': compact(run_experiment(1, 60, migration=True, mutation_probability=1)),
        'material_weight_0': compact(run_experiment(0, 60, material_weight=0)),
        'material_weight_5': compact(run_experiment(0, 60, material_weight=5)),
    }
    save('society_diagnostics.json', diagnostics)
    print(json.dumps({name: {'births': r['final']['births'], 'deaths': r['final']['deaths'],
         'choices': r['choice_counts'], 'migration_ticks': len(r['migration_events']),
         'rejected': r['rejected_batches']} for name,r in diagnostics.items()}, indent=2))
