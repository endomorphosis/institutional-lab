"""Independent post-run audit. Read-only study artifacts; standalone new output."""
import gzip,hashlib,json,sys,tarfile
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from institutional_lab.recruitment_experiments import design,SEEDS,metrics
from institutional_lab.viable_invasion_experiments import canonical,digest

def load(root):
    rows=[json.loads(line) for p in sorted(root.glob('*raw_part*.jsonl.gz')) for line in gzip.open(p,'rt')]
    index={(r['condition_id'],r['seed']):r for r in rows}
    assert len(index)==len(rows)==384
    assert set(index)=={(c['condition_id'],s) for c in design() for s in SEEDS}
    return index

def check(root):
    rows=load(root)
    for r in rows.values():
        l=r['ledger'];m=r['mineral_ledger']
        assert l['initial']+l['renewable_input']==l['remaining']+sum(l['outflows'].values())
        assert m['initial']==m['remaining']+m['active_capital']+m['retired']
        for locus,counts in r['reproductive_trait_counts'].items():
            events=r['reproductive_trait_ledger'][locus]
            for a in (0,1):
                assert counts[str(a)]==r['initial_reproductive_trait_counts'][locus][str(a)]+events[f'birth_inherited_{a}']+events[f'mutation_{1-a}_to_{a}']-events[f'mutation_{a}_to_{1-a}']-events[f'deaths_{a}']+events[f'intervention_{1-a}_to_{a}']-events[f'intervention_{a}_to_{1-a}']
        assert sum(r['metrics']['strategy_counts'].values())==r['metrics']['population']
        c=r['cohorts'];assert digest(c)==r['cohort_report_sha256']
        records={q['pid']:q for q in c['records']};born=[q for q in records.values() if not q['founder']]
        assert len(born)==r['metrics']['births']==c['totals']['births']
        assert sum(q['alive'] for q in records.values())==r['metrics']['population']
        assert sum(len(q['children']) for q in records.values())==2*len(born)
        assert sum(q['birth_endowment'] for q in born)==r['reproductive_metrics']['birth_endowment_food']
        assert sum(q['care_received'] for q in records.values())==r['reproductive_metrics']['care_food']
        transmissions=c['transmissions'];assert len({(t['child'],t['locus']) for t in transmissions})==len(transmissions)==len(born)*5
        assert all(v==len(born) for v in c['totals']['inherited_copies'].values())
        for t in transmissions:assert t['parent'] in records[t['child']]['parents']
        for q in records.values():
            assert q['alive']==(q['death_tick'] is None)
            if q['children']:assert q['first_reproduction_tick']==min(records[k]['birth_tick'] for k in q['children'])
            if q['founder']:continue
            if q['mature_tick'] is not None:
                assert q['mature_tick']==q['birth_tick']+c['maturity']
                assert q['death_tick'] is None or q['death_tick']>q['mature_tick']
            for key,status in q['endpoint_status'].items():
                assert status==('observed' if q[key] is not None else 'competing_death' if not q['alive'] else 'right_censored')
            for key in ('first_work_capable_tick','first_survived_adult_tick','first_adequately_fed_adult_tick'):
                if q[key] is not None:assert q['mature_tick'] is not None and q[key]>q['mature_tick']
            assert q['net_food_producing_ticks']<=q['positive_harvest_ticks']<=q['work_capable_ticks']
            assert q['adequately_fed_adult_ticks']<=q['adult_ticks_survived']
        for d in (1,3,6):
            eligible=[q for q in born if q['birth_tick']+c['maturity']+d<=c['tick']]
            alive=sum(q['death_tick'] is None or q['death_tick']>q['birth_tick']+c['maturity']+d for q in eligible)
            v=c['summary'][f'birth_age_maturity_plus{d}']
            assert (v['horizon_complete_births'],v['alive'],v['dead'],v['horizon_incomplete_births'])==(len(eligible),alive,len(eligible)-alive,len(born)-len(eligible))
            assert v['survival_fraction']==(alive/len(eligible) if eligible else None)
            mature=[q for q in born if q['mature_tick'] is not None]
            exposed=[q for q in mature if q['mature_tick']+d<=c['tick']]
            survived=sum(q['death_tick'] is None or q['death_tick']>q['mature_tick']+d for q in exposed)
            v=c['summary'][f'conditional_maturity_plus{d}']
            assert (v['horizon_complete_matured'],v['alive'],v['dead'])==(len(exposed),survived,len(exposed)-survived)
    summary=json.loads((root/'recruitment_v012_summary.json').read_text())
    lookup={(r['environment'],r['resident'],r['cell']['bond_reserve_food'],r['cell']['maturity'],r['seed']):metrics(r) for r in rows.values()}
    for cell in summary['cells']:
        rr=[rows[cell['condition_id'],seed] for seed in SEEDS]
        assert cell['worlds']==8 and cell['gate_passes']==sum(r['gate']['passed'] for r in rr)
        assert cell['gate_failures']==dict(Counter(x for r in rr for x in r['gate']['failure_reasons']))
        for name,value in cell['means'].items():
            expected=sum(metrics(r)[name] for r in rr)/8
            assert abs(value-expected)<=1e-10*max(1,abs(expected))
    for contrast in summary['contrasts']:
        e=contrast['environment'];r=contrast['resident'];kind=contrast['kind']
        if kind=='reserve0_minus2':
            m=contrast['maturity'];terms=[(r,0,m,1),(r,2,m,-1)]
        elif kind=='maturity4_minus2':
            b=contrast['bond_reserve_food'];terms=[(r,b,4,1),(r,b,2,-1)]
        elif kind=='reserve_by_maturity_interaction':terms=[(r,0,4,1),(r,2,4,-1),(r,0,2,-1),(r,2,2,1)]
        elif kind=='investment1_minus0':
            b=contrast['bond_reserve_food'];m=contrast['maturity'];terms=[(r[0]+'1',b,m,1),(r[0]+'0',b,m,-1)]
        elif kind=='fertility1_minus0':
            b=contrast['bond_reserve_food'];m=contrast['maturity'];terms=[('1'+r[1],b,m,1),('0'+r[1],b,m,-1)]
        else:raise AssertionError(kind)
        assert contrast['seed_order']==list(SEEDS)
        for name,value in contrast['metrics'].items():
            expected=[sum(sign*lookup[e,rr,b,m,seed][name] for rr,b,m,sign in terms) for seed in SEEDS]
            assert value['seed_differences']==expected
            assert abs(value['mean_difference']-sum(expected)/8)<=1e-10*max(1,abs(sum(expected)/8))
    frozen=json.loads((root/'recruitment_v012_design.json').read_text())
    with tarfile.open(root/'recruitment_v012_sources.tar.gz') as tar:
        for name,sha in frozen['provenance']['files_sha256'].items():assert hashlib.sha256(tar.extractfile(name).read()).hexdigest()==sha
    return rows,frozen

old,oldfreeze=check(Path(sys.argv[1]));out=dict(original_worlds=len(old),original_all_ledgers_cohorts_censoring_valid=True,all_cell_means_and_matched_seed_contrasts_valid=True)
if len(sys.argv)>2:
    root=Path(sys.argv[2]);new,newfreeze=check(root)
    assert old.keys()==new.keys()
    for key in old:assert canonical(old[key])==canonical(new[key]),key
    out.update(replayed_worlds=len(new),all384_complete_rows_exact=True,all384_report_state_cohort_hashes_exact=True)
    changed=[p for p,h in oldfreeze['provenance']['files_sha256'].items() if newfreeze['provenance']['files_sha256'].get(p)!=h]
    out['changed_frozen_files']=changed
    manifest=json.loads((root/'recruitment_v012_artifacts.json').read_text())
    for a in manifest['artifacts']:
        p=root/a['filename'];assert p.stat().st_size==a['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
    assert len(manifest['exact_replays'])==len(manifest['legacy_checks'])==3
    assert all(r['exact_match'] for r in manifest['exact_replays']+manifest['legacy_checks'])
    out.update(manifest_hashes_valid=True,prescribed_replays=3,legacy_complete_state_checks=3)
print(json.dumps(out,indent=2))
