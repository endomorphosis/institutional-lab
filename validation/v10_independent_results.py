"""Independent retained-output audit. Does not import the experiment analysis.

This checks frozen sources, all conservation ledgers, pre-intervention matching,
origin fates, retained event streams, and independently recomputes seed-block
statistics. It does not manufacture missing legacy histories from compact rows.
"""
from collections import Counter, defaultdict
from dataclasses import fields
from hashlib import sha256
from fractions import Fraction
from pathlib import Path
from statistics import mean, stdev
import gzip
import json
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

ROOT=Path(__file__).resolve().parents[1]
PREFIX=ROOT/'examples/reproductive_ecology_v010_'
LOCI=('fertility','investment','status_choice','pair_capacity','stewardship')
T975={1:12.706205,2:4.302653,3:3.182446,4:2.776445,5:2.570582,6:2.446912,7:2.364624}
COUNTS=Counter()

def require(test,message):
    if not test:raise AssertionError(message)

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(value):return sha256(canonical(value)).hexdigest()
def load(suffix):return json.loads(Path(str(PREFIX)+suffix).read_text())
def number(value):return isinstance(value,(float,int)) and not isinstance(value,bool) and math.isfinite(value)
def close(actual,expected,message):
    if actual is None or expected is None:require(actual is expected,message)
    else:require(number(actual) and number(expected) and math.isclose(actual,expected,rel_tol=1e-11,abs_tol=1e-9),message)
def complete_mean(values):return mean(values) if values and all(number(x) for x in values) else None

def stats(values,total,reported):
    xs=[x for x in values if number(x)]
    require(reported['seed_blocks']==len(xs),'stat seed denominator')
    require(reported['missing_seed_blocks']==total-len(xs),'stat missing denominator')
    close(reported['mean_difference'],mean(xs) if xs else None,'stat center')
    sd=stdev(xs) if len(xs)>1 else None
    close(reported['sample_sd'],sd,'stat sd')
    interval=reported['approximate_t95']
    if sd is None:require(interval is None,'undefined interval')
    else:
        half=T975[len(xs)-1]*sd/math.sqrt(len(xs))
        close(interval[0],mean(xs)-half,'interval lower')
        close(interval[1],mean(xs)+half,'interval upper')
    COUNTS['statistical_contrasts']+=1

def verify_row(row):
    m=row['metrics'];n=m['population'];c=row['config']
    ledger=row['ledger']
    require(ledger['initial']+ledger['renewable_input']==ledger['remaining']+sum(ledger['outflows'].values()),'food balance')
    mineral=row['mineral_ledger']
    require(mineral['initial']==mineral['remaining']+mineral['active_capital']+mineral['retired'],'mineral balance')
    require(sum(mineral['stocks'])==mineral['remaining'],'mineral local stocks')
    require(m['mineral_depleted_from_positive']==int(mineral['initial']>0 and mineral['remaining']==0),'positive-stock depletion')
    if mineral['initial']==0:require(m['first_mineral_depletion_tick'] is None,'absent minerals not a depletion event')
    require(mineral['initial']-mineral['remaining']==m['reproductive.private_capital_built']+m['reproductive.state_capital_built'],'capital production')
    require(m['reproductive.capital_food_cost']==ledger['outflows']['reproductive_capital'],'capital cost')
    require(m['reproductive.bond_food_cost']==ledger['outflows']['reproductive_bonds'],'bond cost')
    require(m['reproductive.reserve_food_cost']==ledger['outflows']['reproductive_reserve'],'reserve cost')
    for locus in LOCI:
        e=row['reproductive_trait_ledger'][locus]
        for a in (0,1):
            expect=row['initial_reproductive_trait_counts'][locus][str(a)]
            expect+=e[f'birth_inherited_{a}']+e[f'mutation_{1-a}_to_{a}']-e[f'mutation_{a}_to_{1-a}']
            expect-=e[f'deaths_{a}'];expect+=e[f'intervention_{1-a}_to_{a}']-e[f'intervention_{a}_to_{1-a}']
            require(expect==row['reproductive_trait_counts'][locus][str(a)],'allele ledger')
        require(sum(row['reproductive_trait_counts'][locus].values())==n,'allele denominator')
        close(m['allele.'+locus],row['reproductive_trait_counts'][locus]['1']/n if n else None,'allele frequency')
    require(sum(x['population'] for x in row['final_sites'])==n,'site population')
    require(sum(x['births'] for x in row['final_sites'])==m['reproductive.births'],'site births')
    require(c['groups_per_society']*c['founders_per_group']*3+m['reproductive.births']-m['reproductive.deaths']==n,'population accounting')
    if row['introduction_status']=='not_introduced_no_eligible_adult':
        require(not row['cluster'] and not row['cluster_introduction_records'],'no introduction must have no origins')
        require(row['pre_intervention_viability']['focal_site_adults']==0,'no focal adult recorded')
        require(not row['origin_path'],'unexposed origin path')
    if row['origin_path']: verify_origin(row)
    elif row['panel'] in ('individual','kin','roles','bundles'):
        require(m['origin_loss'] is None and m['origin_world_extinction'] is None,'no exposure not counted as loss')
    if row['panel']=='institutions' and row['introduction_status']=='introduced':
        last=row['institution_path'][-1];site=row['focal_site']
        require(m['institution_origin_occupied_sites']==sum(label==site and pop>0 for label,pop in zip(last['lineages'],last['populations'])),'institution lineage occupancy')
        require(m['institution_origin_rule_occupied_sites']==sum(label==site and regime==row['cell']['challenger_regime'] and pop>0 for label,regime,pop in zip(last['lineages'],last['regimes'],last['populations'])),'institution origin plus rule occupancy')
        require(m['descriptive_challenger_regime_occupied_sites']==sum(regime==row['cell']['challenger_regime'] and pop>0 for regime,pop in zip(last['regimes'],last['populations'])),'institution rule occupancy')
    if 'audit' in row:verify_events(row)
    COUNTS['worlds']+=1

def verify_origin(row):
    path=row['origin_path'];m=row['metrics'];burn=row['burn_in'];follow=row['follow_up']
    require([x['tick'] for x in path]==list(range(burn,burn+follow+1)),'complete origin times')
    for x in path:
        require(0<=x['mature_origin_mass']<=x['origin_mass']<=x['population'],'origin count bounds')
        close(x['origin_frequency'],x['origin_mass']/x['population'] if x['population'] else None,'origin frequency')
        if row['panel']=='bundles':
            masses=x['marginal_origin_masses']
            require(x['component_origin_lost']==any(v==0 for v in masses.values()),'bundle loss means lost component')
            require(x['origin_mass']<=min(masses.values()),'intersection bounded by marginals')
            for label,path2 in row['marginal_origin_paths'].items():
                other=next(y for y in path2 if y['tick']==x['tick'])
                require(masses[label]==other['origin_mass'],'marginal path equality')
    last=path[-1]
    expected={
        'origin_final_mass':last['origin_mass'],'origin_adult_final_mass':last['mature_origin_mass'],
        'origin_final_frequency':last['origin_frequency'],
        'origin_mass_time':sum(x['origin_mass'] for x in path[1:]),
        'origin_adult_mass_time':sum(x['mature_origin_mass'] for x in path[1:]),
        'origin_founder_offspring':last['founder_offspring'],
        'origin_founder_matured_offspring':last['founder_matured_offspring'],
        'origin_founder_survivors':last['founder_survivors']}
    loss=[];extinction=[];fixation=[]
    for x in path:
        if x['population']==0:extinction.append(x['tick'])
        else:
            disappeared=any(v==0 for v in x['marginal_origin_masses'].values()) if row['panel']=='bundles' else x['origin_mass']==0
            if disappeared:loss.append(x['tick'])
            if x['origin_mass']==x['population']:fixation.append(x['tick'])
    fate='loss' if loss and (not extinction or min(loss)<min(extinction)) else 'world_extinction' if extinction else 'fixation' if fixation else 'censored'
    expected.update({'origin_'+name:int(fate==name) for name in ('loss','world_extinction','fixation','censored')})
    for key,value in expected.items():close(m[key],value,'origin metric '+key)
    if row['panel']=='bundles':
        require(m['joint_origin_absence_ticks']==sum(x['population']>0 and x['origin_mass']==0 for x in path),'joint absence count')
        require(m['joint_origin_reassemblies']==sum(a['origin_mass']==0 and b['origin_mass']>0 for a,b in zip(path,path[1:])),'joint reassembly count')
        ever_absent=False;reassembled=False
        for x in path:
            if ever_absent and x['origin_mass']>0:reassembled=True
            if x['origin_mass']==0 and x['population']>0 and not x['component_origin_lost']:ever_absent=True
        COUNTS['bundle_temporary_absence_worlds']+=ever_absent
        COUNTS['bundle_reassembly_worlds']+=reassembled
    COUNTS['origin_paths']+=1

def verify_events(row):
    audit=row['audit'];events=audit['reproductive_events'];traits=audit['reproductive_trait_events'];m=row['metrics'];c=row['config']
    for name,stream in (('reproductive_event_summary',events),('reproductive_trait_event_summary',traits)):
        summary=row[name]
        require(summary['records']==len(stream),'event records')
        require(summary['counts']==dict(Counter(x['event'] for x in stream)),'event counts')
        require(summary['sha256']==digest(stream),'event hash')
    reconstructed={locus:Counter() for locus in LOCI}
    birth_genomes={};deaths=set()
    for event in traits:
        kind=event['event']
        if kind=='reproductive_birth':
            require(event['pid'] not in birth_genomes,'unique birth');birth_genomes[event['pid']]=event['genome']
            require(set(event['sources'])==set(LOCI),'inheritance loci')
            for locus in LOCI:
                require(event['sources'][locus] in event['parents'],'parental source')
                allele=event['inherited'][locus];reconstructed[locus][f'birth_inherited_{allele}']+=1
                new=event['genome'][locus]
                require(new in (0,1) and (new!=allele)==(locus in event['mutations']),'mutation event')
                if new!=allele:reconstructed[locus][f'mutation_{allele}_to_{new}']+=1
        elif kind=='reproductive_death':
            require(event['pid'] not in deaths,'unique death');deaths.add(event['pid'])
            for locus,allele in event['genome'].items():reconstructed[locus][f'deaths_{allele}']+=1
        elif kind=='reproductive_intervention':
            if event['old']!=event['new']:reconstructed[event['locus']][f"intervention_{event['old']}_to_{event['new']}"]+=1
        else:raise AssertionError('unknown trait event')
    for locus,ledger in row['reproductive_trait_ledger'].items():
        for key,value in ledger.items():require(value==reconstructed[locus][key],'reconstructed trait event ledger')
    require(len(birth_genomes)==m['reproductive.births'],'birth census from events')
    require(len(deaths)==m['reproductive.deaths'],'death census from events')
    event_counts=Counter(x['event'] for x in events)
    checks={'care_food':sum(x['amount'] for x in events if x['event']=='parental_care'),
        'birth_endowment_food':sum(x['endowment'] for x in events if x['event']=='birth'),
        'bond_food_cost':sum(x['cost'] for x in events if x['event']=='bond_maintenance'),
        'private_capital_built':sum(x['event']=='capital_build' and x['owner'] is not None for x in events),
        'state_capital_built':sum(x['event']=='capital_build' and x['owner'] is None for x in events),
        'capital_food_cost':sum(x['food_cost'] for x in events if x['event']=='capital_build'),
        'capital_retired':event_counts['capital_retire'],
        'pair_formations':event_counts['pair_formation'],'pair_dissolutions':event_counts['pair_dissolution'],
        'reserve_enforced_actions':sum(x['event']=='reserve_enforcement' and x['enforced'] for x in events),
        'reserve_unenforced_actions':sum(x['event']=='reserve_enforcement' and not x['enforced'] for x in events)}
    for key,value in checks.items():require(m['reproductive.'+key]==value,'event metric '+key)
    require(sum(x['cost'] for x in events if x['event']=='birth')==row['ledger']['outflows']['reproduction'],'reproduction cost events')
    initial,capacity,growth_cap={'abundant':(300,500,120),'constrained':(60,100,20),'scarce':(20,50,5)}[c['environment']]
    stocks={gi:initial for gi in range(c['groups_per_society']*3)}
    mineral_stocks=[c['initial_minerals'] for _ in stocks]
    active_capital=[];pairs=set();births_by_parent=Counter();care=Counter()
    # A source's initial strategy is not retained in compact audit rows; care
    # caps are therefore checked against max permitted budget, not invented bits.
    for event in events:
        kind=event['event'];tick=event['tick']
        if kind=='regrowth':
            gi=event['group']
            expected=min(growth_cap,capacity-stocks[gi],int(stocks[gi]*Fraction(str(c['renewable_regrowth_fraction']))))
            require(event['amount']==expected,'independent regeneration law')
            stocks[gi]+=event['amount'];require(stocks[gi]==event['stock'],'regrowth event chain')
        elif kind=='harvest':
            gi=event['group'];require(stocks[gi]==event['stock_before'],'harvest stock event chain')
            require(event['amount']==min(event['request'],max(0,stocks[gi]-event['reserve'])),'harvest amount')
            stocks[gi]-=event['amount']
        elif kind=='pair_formation':
            pair=tuple(event['parents']);require(pair not in pairs and len(set(pair))==2,'new distinct pair');pairs.add(pair)
            for i,pid in enumerate(pair):require(sum(pid in p for p in pairs)<=event['limits'][i],'pair capacity at formation')
        elif kind=='pair_dissolution':
            pair=tuple(event['parents']);require(pair in pairs,'dissolving existing pair');pairs.remove(pair)
        elif kind=='birth':
            pair=tuple(event['parents']);require(pair in pairs,'birth from extant pair')
            for pid in pair:births_by_parent[tick,pid]+=1
        elif kind=='parental_care':care[tick,event['pid']]+=event['amount']
        elif kind=='capital_build':
            require(mineral_stocks[event['group']]>0,'local mineral availability')
            mineral_stocks[event['group']]-=1
            active_capital.append((event['group'],event['owner'],tick+c['capital_lifetime']))
        elif kind=='capital_retire':
            candidates=[unit for unit in active_capital if unit[:2]==(event['group'],event['owner']) and unit[2]<=tick]
            require(bool(candidates),'retire previously built expired capital')
            active_capital.remove(min(candidates,key=lambda unit:unit[2]))
    require(sum(stocks.values())==m['biomass_remaining'],'final biomass from events')
    require(mineral_stocks==row['mineral_ledger']['stocks'],'per-site mineral event accounting')
    require(len(active_capital)==row['mineral_ledger']['active_capital'],'active capital event accounting')
    if row['mineral_ledger']['initial']>0:
        depletion=next((x['tick'] for x in audit['reproductive_trajectories'] if sum(x['minerals'])==0),None)
        require(m['first_mineral_depletion_tick']==depletion,'depletion time history')
    cap=1 if c['reproductive_roles']=='symmetric' else 2
    require(all(v<=cap for v in births_by_parent.values()),'birth temporal capacity')
    require(all(v<=max(c['care_budget_low'],c['care_budget_high']) for v in care.values()),'bounded parental care')
    COUNTS['detailed_worlds']+=1;COUNTS['behavior_events']+=len(events);COUNTS['trait_events']+=len(traits)


def verify_panel(panel,summary,rows):
    design=summary['design'];seeds=summary['seeds']
    index={(r['condition_id'],r['seed'],r['rotation']):r for r in rows}
    require(len(index)==len(rows)==summary['world_runs'],'unique complete world keys')
    require(len(rows)==len(design)*seeds*3,'design world count')
    for cell in design:
        for seed in range(seeds):
            for rotation in range(3):require((cell['condition_id'],seed,rotation) in index,'missing designed world')
    for row in rows:verify_row(row)
    for cell in design:
        if cell['arm']=='neutral' or panel=='resources':continue
        for seed in range(seeds):
            for rotation in range(3):
                a=index[cell['condition_id'],seed,rotation];b=index[cell['environment']+'/'+cell['baseline'],seed,rotation]
                for key in ('pre_intervention_hash','focal_pid','focal_site','cluster','introduction_status'):
                    require(a[key]==b[key],'paired initial '+key)
                COUNTS['matched_pairs']+=1
    metrics=sorted({k for r in rows for k in r['metrics']});blocks={}
    reported_blocks={(b['condition_id'],b['seed']):b['metrics'] for b in summary['seed_blocks']}
    for cell in design:
        for seed in range(seeds):
            block={k:complete_mean([index[cell['condition_id'],seed,rot]['metrics'].get(k) for rot in range(3)]) for k in metrics}
            blocks[cell['condition_id'],seed]=block
            for key,value in block.items():close(reported_blocks[cell['condition_id'],seed][key],value,'seed block '+key)
            COUNTS['seed_blocks']+=1
    for contrast in summary['paired_comparisons']:
        values=[];metric=contrast['metric']
        for seed in range(seeds):
            a=blocks[contrast['condition_id'],seed][metric];b=blocks[contrast['baseline'],seed][metric]
            values.append(a-b if number(a) and number(b) else None)
        stats(values,seeds,contrast)
    for level in summary['condition_means']:
        for metric,report in level['metrics'].items():
            values=[blocks[level['condition_id'],seed][metric] for seed in range(seeds)]
            close(report['mean'],complete_mean(values),'level mean')
            require(report['missing_seed_blocks']==sum(not number(x) for x in values),'level missing seeds')
    cells={c['condition_id']:c for c in design}
    for category in ('exposure_conditioned_comparisons','role_conditioned_comparisons'):
        for contrast in summary[category]:
            cell=cells[contrast['condition_id']];values=[];counts=[]
            for seed in range(seeds):
                diffs=[]
                for rot in range(3):
                    a=index[cell['condition_id'],seed,rot];b=index[cell['environment']+'/'+cell['baseline'],seed,rot]
                    x=a['metrics'].get(contrast['metric']);y=b['metrics'].get(contrast['metric'])
                    if a['introduction_status']=='introduced' and number(x) and number(y) and (category!='role_conditioned_comparisons' or a['focal_reproductive_role']==contrast['role']):diffs.append(x-y)
                counts.append(len(diffs));values.append(mean(diffs) if diffs else None)
            require(counts==contrast['eligible_rotations_per_seed'],'conditional exposure counts')
            stats(values,seeds,contrast)
    require(summary['introduction_status_counts']==dict(Counter(r['introduction_status'] for r in rows)),'introduction status summary')
    for key,value in summary['activation'].items():close(value,sum(r['metrics'][key] for r in rows),'activation aggregate')
    COUNTS['panels']+=1


def direct_engine_replay(row):
    # Rebuild directly from retained configuration/interventions, without _job,
    # experiment summary functions or compact serializer.
    from institutional_lab.reproductive_ecology import ReproductiveConfig,ReproductiveWorld
    cell=row['cell'];panel=row['panel']
    focal_loci=cell.get('loci',[cell.get('locus')])
    overrides=({'loci':{locus:cell['resident_value'] for locus in focal_loci}}
        if panel in ('individual','kin','roles','bundles') else None)
    regimes=tuple(site['initial_regime'] for site in row['final_sites'])
    def restore_tuple(value):
        return tuple(restore_tuple(x) for x in value) if isinstance(value,list) else value
    config_values=dict(row['config'])
    for field in fields(ReproductiveConfig):
        if isinstance(field.default,tuple):config_values[field.name]=restore_tuple(config_values[field.name])
    world=ReproductiveWorld(row['seed'],ReproductiveConfig(**config_values),regimes,
                            reproductive_trait_override=overrides)
    require(world.initial_state_hash==row['initial_state_hash'],'replay initial physical state')
    for _ in range(row['burn_in']):world.step()
    require(digest(world.report())==row['pre_intervention_hash'],'direct replay pre-intervention report')
    if panel=='institutions' and row['introduction_status']=='introduced':
        for si,society in enumerate(world.societies):society['institution_lineage']=si
        world.societies[row['focal_site']]['regime']=cell['challenger_regime']
    else:
        for intro in row['cluster_introduction_records']:
            observed=world.introduce_reproductive_trait(intro['pid'],intro['locus'],intro['new'],intro['label'])
            require(observed==intro,'direct replay intervention')
    for _ in range(row['follow_up']):world.step()
    require(digest(world.report())==row['full_report_sha256'],'direct engine full report replay')
    COUNTS['direct_engine_replays']+=1
    return dict(panel=panel,condition_id=row['condition_id'],seed=row['seed'],rotation=row['rotation'],
                full_report_sha256=row['full_report_sha256'],match=True)


def institution_resident_census(rows):
    from institutional_lab.reproductive_ecology import ReproductiveConfig,ReproductiveWorld
    cache={}
    for row in rows:
        key=row['pre_intervention_hash']
        if key in cache:continue
        def restore(value):return tuple(restore(x) for x in value) if isinstance(value,list) else value
        values=dict(row['config'])
        for field in fields(ReproductiveConfig):
            if isinstance(field.default,tuple):values[field.name]=restore(values[field.name])
        resident=row['cell']['resident_regime']
        world=ReproductiveWorld(row['seed'],ReproductiveConfig(**values),(resident,)*3)
        for _ in range(row['burn_in']):world.step()
        require(digest(world.report())==key,'institution pre-regime census replay')
        regimes=[x['regime'] for x in world.societies]
        occupied=[bool(world.living(society=si)) for si in range(3)]
        cache[key]=dict(initial_regime=resident,environment=row['cell']['environment'],seed=row['seed'],
            pre_intervention_hash=key,actual_regimes=regimes,occupied=occupied,
            remains_uniform_initial_regime=all(r==resident for r in regimes),
            occupied_sites_departed=sum(r!=resident and pop for r,pop in zip(regimes,occupied)))
    counts=Counter();focal_records=[]
    for row in rows:
        baseline=cache[row['pre_intervention_hash']]
        counts['worlds']+=1
        counts['nonuniform_or_changed_initial_regime_worlds']+=not baseline['remains_uniform_initial_regime']
        counts['worlds_with_occupied_departed_sites']+=baseline['occupied_sites_departed']>0
        actual=baseline['actual_regimes'][row['focal_site']]
        named=row['cell']['resident_regime']
        changed=actual!=named
        counts['worlds_focal_regime_differs_from_initial']+=changed
        counts['neutral_arms_that_restore_changed_regime']+=changed and row['cell']['arm']=='neutral' and row['introduction_status']=='introduced'
        focal_records.append(dict(condition_id=row['condition_id'],seed=row['seed'],rotation=row['rotation'],focal_site=row['focal_site'],
            actual_pre_regime=actual,named_initial_regime=named,challenger=row['cell']['challenger_regime'],
            introduced=row['introduction_status']=='introduced',neutral_changes_regime=changed and row['cell']['arm']=='neutral' and row['introduction_status']=='introduced'))
    return dict(counts=dict(counts),unique_preintervention_replays=len(cache),states=list(cache.values()),focal_records=focal_records,
        interpretation='Named resident is the initial uniform regime; endogenous constitutions can change before intervention, so neutral arms may restore the initial regime rather than leave the status quo unchanged')


def main():
    freeze=load('design.json');manifest=load('artifacts.json')
    require(freeze['provenance']==manifest['provenance'],'freeze manifest source identity')
    files=freeze['provenance']['files_sha256']
    require(digest(files)==freeze['provenance']['combined_sha256'],'source bundle hash')
    for filename,value in files.items():require(sha256((ROOT/filename).read_bytes()).hexdigest()==value,'frozen source changed '+filename)
    for artifact in manifest['artifacts']:
        path=ROOT/'examples'/artifact['filename']
        require(path.stat().st_size==artifact['bytes'] and sha256(path.read_bytes()).hexdigest()==artifact['sha256'],'artifact identity '+path.name)
    replay_results=[];institution_census=None
    for panel in freeze['designs']:
        summary=load(panel+'_summary.json');rows=[]
        require(summary['design']==freeze['designs'][panel],'frozen panel design')
        require(summary['provenance']==freeze['provenance'],'panel source identity')
        for artifact in summary['raw_artifacts']:
            path=ROOT/'examples'/artifact['filename']
            require(sha256(path.read_bytes()).hexdigest()==artifact['sha256'],'raw identity')
            with gzip.open(path,'rt') as f:rows.extend(json.loads(line) for line in f)
        verify_panel(panel,summary,rows)
        if panel=='institutions':
            institution_census=institution_resident_census(rows)
            (ROOT/'validation/v10_institution_burnin_audit.json').write_text(json.dumps(institution_census,indent=2)+'\n')
        for spec in freeze['replay_subset']:
            if spec['panel']==panel:
                selected=next(r for r in rows if r['condition_id']==spec['condition_id'] and r['seed']==spec['seed'] and r['rotation']==spec['rotation'])
                replay_results.append(direct_engine_replay(selected))
    require(COUNTS['worlds']==freeze['total_world_runs'],'overall world count')
    result=dict(passed=True,counts=dict(COUNTS),source_bundle_sha256=freeze['provenance']['combined_sha256'],
        frozen_files=len(files),artifact_files=len(manifest['artifacts']),replays=replay_results,institution_resident_census=institution_census,
        limits=['No experiment analysis helpers imported',
          'Compact rows omit complete legacy decision/funding histories; ledger checks do not reconstruct missing histories',
          'Detailed care capped by maximum strategy budget here; per-parent expressed budget separately unit-tested',
          'No human empirical or ESS inference from validation success'])
    target=ROOT/'validation/v10_independent_results.json';target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
