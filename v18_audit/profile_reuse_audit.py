"""Exact reuse grouping; descriptive only, no policy selection or new trajectories."""
import gzip,json,hashlib
from collections import defaultdict
from audit_retained import OUT,DATA,read
from validation.v18_assay import runner as r
from validation.v17_assay.state import digest

def main():
    commitment=read(DATA/'PLANNING_COMMITMENT.json');signatures={};allgroups=defaultdict(list)
    for key in r.registry():
        path=DATA/key;init=read(path/'initialization.json')
        with gzip.open(path/'ticks.jsonl.gz','rt') as f:actions=[json.loads(x)['announced_actions'] for x in f]
        signature=digest([init['initial_state_hash'],actions]);signatures[key]=signature;allgroups[signature].append(key)
    report=dict(scope='Exact typed initial state/RNG plus all twelve literal announced action mappings. This conservative equality includes inert actor fields; it does not claim unequal signatures are independent.',
                logical_branches=432,unique_literal_initial_action_profiles=len(allgroups),duplicate_profile_groups=[v for v in allgroups.values() if len(v)>1],stages={})
    for stage in ('planning','heldout'):
        sets={name:defaultdict(list) for name in ('baseline','owner_comparison','manager_comparison','anticipation_comparison')}
        for c in r.contexts():
            x=commitment[c['id']];sig=lambda a:signatures[f'{stage}/{c["id"]}/{r.branch_id(a)}']
            sets['baseline'][sig(x['baseline'])].append(c['id'])
            for name,field in [('owner_comparison','owner_unilateral'),('manager_comparison','manager_unilateral'),('anticipation_comparison','anticipated')]:
                sets[name][(sig(x['baseline']),sig(x[field]))].append(c['id'])
        report['stages'][stage]={name:dict(unique_profiles_or_pairs=len(groups),exact_reuse_groups=[v for v in groups.values() if len(v)>1]) for name,groups in sets.items()}
    (OUT/'PROFILE_REUSE_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='duplicate_profile_groups'},indent=2))
if __name__=='__main__':main()
