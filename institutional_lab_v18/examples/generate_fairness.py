"""Reproduce the v0.3 prespecified E/F/D/H illustrative experiment suite."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.fairness import experiment_suite

report=experiment_suite(replicates=300,population=50,max_steps=100000,seed=20261028)
root=Path(__file__).resolve().parent
(root/'fairness_v03_results.json').write_text(json.dumps(report,indent=2)+'\n')
compact={k:v for k,v in report.items() if k!='scenarios'}
compact['scenarios']=[]
for scenario in report['scenarios']:
    compact['scenarios'].append({
        'name':scenario['name'],'analysis':scenario['analysis'],
        'pairwise_trials':[{k:v for k,v in run.items() if k!='runs'}
                           for run in scenario['pairwise_trials']],
        'multitype_trials':[{k:v for k,v in run.items() if k!='runs'}
                            for run in scenario['multitype_trials']]})
(root/'fairness_v03_summary.json').write_text(json.dumps(compact,indent=2)+'\n')
print(json.dumps(compact,indent=2))
