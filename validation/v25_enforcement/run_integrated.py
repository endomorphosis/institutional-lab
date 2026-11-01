"""Reproduce bounded integrated controls; no fitted parameters or ESS claims.
Run from repository root: python validation/v25_enforcement/run_integrated.py
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from institutional_lab.integrated_society import build_integrated_world


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'))
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()


def trajectory(kind):
    w=build_integrated_world(seed=5,endogenous_enforcement=True,
        conflict_enabled=False,private_opening_finance=False,
        private_tax_per_adult=2 if kind=='actual_diversion' else 1,
        treasury_reserve=0 if kind=='actual_diversion' else 4)
    ruler=w.executives[0];others=[p.pid for p in w.living(group=0,adult=True) if p.pid!=ruler]
    executor=others[0];successor=others[1]
    transfers=[]
    if kind not in ('no_executor','no_accessible_budget'):
        for person in w.living(group=0,adult=True):
            if person.pid!=executor:
                person.food-=2;w.people[executor].food+=2
                transfers.append(dict(source=person.pid,destination=executor,amount=2))
    scenario=dict(executor=executor,successor=successor,executor_force=3,ruler_force=1,
        operation_cost=1,seized_amount=0,enforce_value_after_harm=4,
        enforce_value_after_comply=-4,capture_value_after_harm=-5,capture_value_after_comply=-5)
    if kind=='funded_refusal':scenario.update(enforce_value_after_harm=-10)
    initial_scenario=dict(scenario)
    if kind!='no_executor':w.configure_enforcement(0,**scenario)
    if kind=='actual_diversion':w.set_actions([{'divert':True},{},{}])
    else:w.pending_removals[0]=dict(pid=ruler,effective_tick=1)
    rows=[];interventions=[]
    for tick in range(1,5):
        if kind=='successor_capture' and tick==2:
            # An explicit stress intervention, not endogenous preference evolution.
            scenario.update(successor=ruler,enforce_value_after_comply=0,
                capture_value_after_comply=5,executor_office_value=2)
            w.configure_enforcement(0,**scenario)
            interventions.append(dict(tick=tick,scenario=dict(scenario),
                classification='declared preference stress; not learned or measured'))
        w.step();w.check()
        rows.append(dict(tick=w.tick,state=w.enforcement_report()['states'][0],
            private_accounts={str(p.pid):p.food for p in w.living(group=0)},
            treasury=w.societies[0]['bank'],pending_audits=dict(w.pending_removals),events=[e for e in w.mechanism_events
                if e['tick']==w.tick and e.get('group')==0 and e['event'] in
                ('executive_enforcement','executive_diversion','enforcement_unavailable','tax_collectability_assumption')],
            journal=[e for e in w.adapter_ledger.events if e['tick']==w.tick],
            inventory=w.inventory(),outflows=dict(w.outflows),
            conservation=w.inventory()+sum(w.outflows.values())==w.initial_inventory+w.growth_total))
    expected=(successor if kind in ('lawful_transfer','actual_diversion') else executor if kind=='successor_capture' else ruler)
    assert w.executives[0]==expected,(kind,w.executives[0],expected)
    assert all(row['conservation'] for row in rows)
    return dict(case=kind,seed=5,initial_controller=ruler,executor=executor,designated_successor=successor,
        initial_pending_audit=None if kind=='actual_diversion' else dict(pid=ruler,effective_tick=1),
        audit_source='actual configured diversion and resulting audit' if kind=='actual_diversion' else 'explicit initialized detected-audit claim; not a diversion/detection assay',
        initial_transfers=transfers,initial_scenario=None if kind=='no_executor' else initial_scenario,
        interventions=interventions,rows=rows,scope=w.enforcement_report())


def legacy_comparison(revision='977beb2716659e236f3f4354164b15d157da8bc4',source_repo=ROOT):
    program="""import json
import institutional_lab.integrated_society as module
from institutional_lab.integrated_society import build_integrated_world
rows=[]
for seed in (0,4,18):
 w=build_integrated_world(seed=seed)
 for _ in range(8):w.step()
 rows.append(w.report())
print(json.dumps(dict(module_file=module.__file__,reports=rows),sort_keys=True,separators=(',',':')))
"""
    source_repo=Path(source_repo).resolve()
    archive=subprocess.check_output(['git','archive',revision,'institutional_lab'],cwd=source_repo)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp).resolve()
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            # Python 3.10-compatible safe extraction of this trusted git archive:
            # reject links, special files, absolute paths, and traversal first.
            for member in tar.getmembers():
                destination=(root/member.name).resolve()
                if not destination.is_relative_to(root) or not (member.isfile() or member.isdir()):
                    raise ValueError('unsafe archive member: '+member.name)
            for member in tar.getmembers():
                destination=root/member.name
                if member.isdir():destination.mkdir(parents=True,exist_ok=True)
                else:
                    destination.parent.mkdir(parents=True,exist_ok=True)
                    with tar.extractfile(member) as source:destination.write_bytes(source.read())
        baseline_result=json.loads(subprocess.check_output([sys.executable,'-I','-c',
            'import sys;sys.path.insert(0,'+repr(str(root))+');'+program],cwd=root))
        baseline_module=Path(baseline_result['module_file']).resolve()
        assert baseline_module.is_relative_to(root),'Baseline module imported outside extracted checkout'
        baseline=baseline_result['reports']
        baseline_relative=str(baseline_module.relative_to(root))
    current_result=json.loads(subprocess.check_output([sys.executable,'-I','-c',
        'import sys;sys.path.insert(0,'+repr(str(ROOT))+');'+program],cwd=ROOT))
    current_module=Path(current_result['module_file']).resolve()
    assert current_module.is_relative_to(ROOT),'Current module imported outside current checkout'
    current=current_result['reports']
    assert baseline==current,'Disabled-mode historical report regression'
    return dict(baseline_revision=revision,source_repo=str(source_repo),
        baseline_module_relative=baseline_relative,current_module_relative=str(current_module.relative_to(ROOT)),
        import_isolation='python -I plus explicit checkout sys.path; verified module origins',seeds=[0,4,18],ticks=8,
        comparison='complete canonical reports, no excluded fields',equal=True,
        baseline_sha256=digest(baseline),current_sha256=digest(current))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-repo',type=Path,default=ROOT,help='git checkout holding baseline revision; useful from a non-git validation copy')
    args=parser.parse_args()
    result=dict(schema='executive-enforcement-integrated-controls/v1',
        inference='synthetic scenario controls, not fitted society, whole-world equilibrium or ESS',
        observed_history='harm means due detected audit; comply means no due signal, not verified innocence',
        cases=[trajectory(k) for k in ('no_executor','no_accessible_budget','funded_refusal','lawful_transfer','successor_capture','actual_diversion')],
        legacy=legacy_comparison(source_repo=args.source_repo))
    path=Path(__file__).with_name('integrated_trajectories.json')
    path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(path.relative_to(ROOT));print('Six four-tick controls and complete legacy comparisons passed.')

if __name__=='__main__':main()
