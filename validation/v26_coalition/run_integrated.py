"""Reproduce synthetic coalition controls; run from any cwd, no installed package needed."""
import argparse
from dataclasses import asdict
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


def legacy_comparison(revision='371db6fe525fb0ac72d76f7437afb62421b08488',source_repo=ROOT):
    program="""import json
import institutional_lab.integrated_society as module
from institutional_lab.integrated_society import build_integrated_world
rows=[]
for enabled in (False,True):
 for seed in (0,4,18):
  w=build_integrated_world(seed=seed,endogenous_enforcement=enabled)
  if enabled:
   r=w.executives[0];others=[p.pid for p in w.living(group=0,adult=True) if p.pid!=r]
   w.configure_enforcement(0,executor=others[0],successor=others[1],executor_force=3,ruler_force=1,operation_cost=1,seized_amount=0,enforce_value_after_harm=4,enforce_value_after_comply=-4,capture_value_after_harm=-5,capture_value_after_comply=-5)
   w.pending_removals[0]=dict(pid=r,effective_tick=1)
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
    assert baseline==current,'Historical disabled/single-executor report regression'
    return dict(baseline_revision=revision,source_repo=str(source_repo),
        baseline_module_relative=baseline_relative,current_module_relative=str(current_module.relative_to(ROOT)),
        import_isolation='python -I plus explicit checkout sys.path; verified module origins',modes=['disabled','v25_single_executor'],seeds=[0,4,18],ticks=8,
        comparison='complete canonical reports, no excluded fields',equal=True,
        baseline_sha256=digest(baseline),current_sha256=digest(current))


def trajectory(kind):
    actual=kind.startswith('paired_')
    w=build_integrated_world(seed=5,endogenous_enforcement=True,
        conflict_enabled=False,private_opening_finance=False,
        private_tax_per_adult=2 if actual else 1,treasury_reserve=0 if actual else 4)
    ruler=w.executives[0]
    others=[p.pid for p in w.living(group=0,adult=True) if p.pid!=ruler]
    ids=others[:3 if kind=='free_rider' else 2];successor=others[len(ids)]
    initial_inventory=w.inventory();transfers=[]
    # Redistribute existing food only, and journal every initialization transfer.
    donors=[p for p in w.living(group=0,adult=True) if p.pid not in ids]
    for i,person in enumerate(donors):
        recipient=ids[i%len(ids)];amount=2
        person.food-=amount;w.people[recipient].food+=amount
        w.adapter_ledger.record(w.event_tick,f'person:{person.pid}',f'person:{recipient}',amount,'scenario_initial_transfer')
        transfers.append(dict(source=person.pid,destination=recipient,amount=amount))
    assert w.inventory()==initial_inventory
    actors=[dict(actor_id=pid,force=1,operation_cost=1,
        lawful_value_after_comply=-4,lawful_value_after_harm=4,
        capture_value_after_comply=-5,capture_value_after_harm=-5) for pid in ids]
    scenario=dict(actors=actors,successor=successor,capture_candidate=ids[-1],ruler_force=1,
        selection='least_participation' if kind=='paired_refusal' else 'most_participation',seized_amount=0)
    if kind=='costly_standoff':
        scenario['ruler_force']=0
        actors[0].update(lawful_value_after_harm=2,capture_value_after_harm=-3)
        actors[1].update(lawful_value_after_harm=-3,capture_value_after_harm=2)
    elif kind=='capture':
        for actor in actors:actor.update(lawful_value_after_harm=-5,capture_value_after_harm=4)
    elif kind=='no_pure':
        scenario['ruler_force']=2
        for actor in actors:actor.update(force=3,operation_cost=3)
        actors[0].update(lawful_value_after_harm=-4,capture_value_after_harm=2)
        actors[1].update(lawful_value_after_harm=5,capture_value_after_harm=3)
    w.configure_security_coalition(0,**scenario)
    if actual:w.set_actions([{'divert':True},{},{}])
    else:w.pending_removals[0]=dict(pid=ruler,effective_tick=1)
    initialization_journal=list(w.adapter_ledger.events)
    rows=[]
    for tick in range(1,5):
        w.step();w.check()
        rows.append(dict(tick=w.tick,state=w.enforcement_report()['states'][0],
            controller=w.executives[0],private_accounts={str(p.pid):p.food for p in w.living(group=0)},
            treasury=w.societies[0]['bank'],pending_audits=dict(w.pending_removals),
            events=[e for e in w.mechanism_events if e['tick']==w.tick and e.get('group')==0],
            journal=[e for e in w.adapter_ledger.events if e['tick']==w.tick],
            phases=[e for e in w.phase_events if e['tick']==w.tick],
            inventory=w.inventory(),outflows=dict(w.outflows),growth_total=w.growth_total,
            conservation=w.inventory()+sum(w.outflows.values())==w.initial_inventory+w.growth_total))
    rounds=[e for row in rows for e in row['events'] if e['event']=='executive_enforcement' and e.get('mode')=='security_coalition']
    assert len(rounds)==4,(kind,len(rounds))
    expected_paths={'paired_refusal':[ruler]*4,'paired_removal':[ruler,ruler,successor,successor],
        'free_rider':[successor]*4,'costly_standoff':[ruler,ruler,ruler,ids[-1]],
        'capture':[ids[-1]]*4,'no_pure':[ruler,ruler,ruler,successor]}
    assert [row['controller'] for row in rows]==expected_paths[kind]
    if kind=='no_pure':
        assert all(e['selected'] is None and e['operation_spent']==0 for e in rounds[:3])
        assert rounds[3]['selected']==['stand_down','support_order']
    if kind=='costly_standoff':
        assert all(e['selected']==['support_order','support_capture'] and e['operation_spent']==2 for e in rounds[:3])
        assert rounds[3]['selected']==['stand_down','support_capture']
    if kind=='capture':assert all(not e['actors'][1]['available'] for e in rounds[1:])
    assert all(row['conservation'] for row in rows)
    first=rounds[2 if actual else 0]
    if kind=='paired_refusal':
        assert all(row['controller']==ruler for row in rows)
        assert first['selected']==['stand_down']*2
    elif kind in ('paired_removal','free_rider'):
        assert first['successful'] and first['actual_controller']==successor
        assert first['operation_spent']==2
        if kind=='free_rider':assert first['selected'].count('stand_down')==1 and first['equilibrium_count']==4 and first['actor_payoffs']==['4','3','3']
    elif kind=='costly_standoff':
        assert first['selected']==['support_order','support_capture']
        assert first['operation_spent']==2 and first['actor_payoffs']==['-1','-1']
    elif kind=='capture':assert first['successful'] and first['actual_controller']==ids[-1]
    elif kind=='no_pure':assert first['selected'] is None and first['equilibrium_count']==0 and first['operation_spent']==0
    if actual:
        assert not rows[0]['pending_audits']
        assert not first['actors'][0]['budget']==0
        assert rows[1]['pending_audits'][0]['pid']==ruler
        assert rows[1]['pending_audits'][0]['effective_tick']==3
        assert any(e.get('cause')=='executive_diversion' for e in rows[1]['journal']),rows[1]['journal']
        assert first['observed_harm']
    return dict(case=kind,seed=5,initial_controller=ruler,security_actors=ids,designated_successor=successor,
        world_config=asdict(w.config),initial_inventory=initial_inventory,initial_transfers=transfers,initialization_journal=initialization_journal,
        initial_pending_audit=None if actual else dict(pid=ruler,effective_tick=1),
        audit_source='actual funded diversion then detected pending removal due tick 3' if actual else 'explicit initialized detected-audit claim, not a diversion-detection assay',
        initial_scenario=scenario,interventions=[],rows=rows,scope=w.enforcement_report(),
        persistence_limit='A captured actor becomes the incumbent and is unavailable as a security challenger; no recruitment or roster reset is inferred.' if kind=='capture' else None)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-repo',type=Path,default=ROOT,help='Git checkout holding baseline; may differ from current non-Git validation copy')
    parser.add_argument('--baseline-revision',default='371db6fe525fb0ac72d76f7437afb62421b08488')
    args=parser.parse_args()
    cases=[trajectory(k) for k in ('paired_refusal','paired_removal','free_rider','costly_standoff','capture','no_pure')]
    a,b=cases[:2]
    assert a['initial_transfers']==b['initial_transfers']
    assert a['initial_scenario']['actors']==b['initial_scenario']['actors']
    assert all(a['rows'][i]['private_accounts']==b['rows'][i]['private_accounts'] for i in (0,1))
    ar=[e for e in a['rows'][2]['events'] if e.get('mode')=='security_coalition'][0]
    br=[e for e in b['rows'][2]['events'] if e.get('mode')=='security_coalition'][0]
    assert ar['actors']==br['actors'] and ar['all_history_equilibria']==br['all_history_equilibria']
    source_paths=['institutional_lab/coalition_enforcement_bridge.py',
        'institutional_lab/coalition_enforcement_game.py','institutional_lab/enforcement_bridge.py',
        'institutional_lab/integrated_society.py','validation/v26_coalition/run_integrated.py',
        'docs/COALITION_ENFORCEMENT.md']
    result=dict(schema='coalition-enforcement-integrated-controls/v1',
        source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in source_paths},
        protocol=dict(seed=5,full_ticks=4,case_order=[c['case'] for c in cases],
            initial_transfer_per_nonroster_adult=2,post_initialization_interventions=[],
            world_config_location='cases[].world_config',scenario_location='cases[].initial_scenario',
            selection_pair_only_difference='least_participation versus most_participation',
            seed_search='none; fixed inherited seed 5',baseline_revision=args.baseline_revision),
        inference='Synthetic conditional continuation Nash controls, not preference calibration, whole-world SPE or ESS.',
        observation='Harm means due detected audit, comply means absence of due signal, not innocence.',
        cases=cases,legacy=legacy_comparison(revision=args.baseline_revision,source_repo=args.source_repo))
    path=Path(__file__).with_name('integrated_trajectories.json')
    path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(path.relative_to(ROOT));print('Six four-tick controls and isolated full-report v25 baseline comparisons passed.')

if __name__=='__main__':main()
