"""Build compact, seed-blocked summaries and exact source/output provenance."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.stress_experiments import paired_summary


def main():
    root=Path(__file__).resolve().parents[1]
    directory=root/'examples'
    engine=hashlib.sha256((root/'institutional_lab/multilevel.py').read_bytes()).hexdigest()
    runner=hashlib.sha256((root/'institutional_lab/stress_experiments.py').read_bytes()).hexdigest()
    panels={name:json.loads((directory/f'stress_v04_{name}.json').read_text())
            for name in ('factorial','alleles','institutions','viability','partial_accountability')}
    if any(p['engine_source_sha256']!=engine for p in panels.values()):
        raise RuntimeError('mixed/stale engine panel outputs')
    overview={'engine_source_sha256':engine,'runner_source_sha256':runner,
              'world_runs':{name:p['world_runs'] for name,p in panels.items()},'main_by_environment':[]}
    main=panels['factorial']
    for environment in ('abundant','constrained','scarce'):
        cells={c['condition_id'] for c in main['design'] if c['environment']==environment}
        blocks=[b for b in main['seed_blocks'] if b['condition_id'] in cells]
        rows=[r for r in main['runs'] if r['condition_id'] in cells]
        metrics=('population','births_per_founder','nutrition_fraction','biomass_limited_actions',
                 'founder_matured_parenthood_events','institutional_adoptions')
        regimes={}
        for regime in ('neo_monarchy','resident_vote','hereditary'):
            regimes[regime]={metric:mean(b['regime_metrics'][regime][metric] for b in blocks) for metric in metrics}
            regimes[regime]['extinct_site_runs']=sum(r['regime_metrics'][regime]['population']==0 for r in rows)
            regimes[regime]['site_runs']=len(rows)
        contrasts=[]
        for rival in ('resident_vote','hereditary'):
            for metric in metrics:
                differences=[]
                for seed in sorted({b['seed'] for b in blocks}):
                    selected=[b for b in blocks if b['seed']==seed]
                    differences.append(mean(b['regime_metrics'][rival][metric]-b['regime_metrics']['neo_monarchy'][metric] for b in selected))
                contrasts.append({'metric':metric,'contrast':rival+'_minus_neo_monarchy',**paired_summary(differences)})
        overview['main_by_environment'].append({'environment':environment,'regimes':regimes,
                'paired_marginal_contrasts':contrasts,
                'scope':'Balanced marginalization over16 prespecified pressure cells, then seed-block uncertainty'})
    allele=panels['alleles']
    overview['allele_global_outcomes']=dict(Counter(r['outcome'] for r in allele['runs']))
    overview['allele_focal_group_outcomes']=dict(Counter(r['focal_group_outcome'] for r in allele['runs']))
    overview['allele_expression_comparison']=[]
    for environment in ('abundant','constrained','scarce'):
        for mutant in (0,1):
            for strength in (0.,1.):
                rows=[r for r in allele['runs'] if r['environment']==environment and r['mutant_gene']==mutant and r['genetic_strength']==strength]
                overview['allele_expression_comparison'].append(dict(environment=environment,mutant_gene=mutant,genetic_strength=strength,
                    world_runs=len(rows),focal_group_outcomes=dict(Counter(r['focal_group_outcome'] for r in rows)),
                    mean_focal_group_mutant_carriers=mean(r['final_focal_group_mutant_carriers'] for r in rows),
                    mean_focal_matured_offspring=mean(r['focal_matured_offspring'] for r in rows)))
    institution=panels['institutions']
    overview['institution_outcomes']=dict(Counter(r['outcome'] for r in institution['runs']))
    overview['institution_adoptions_total']=sum(r['institutional_adoptions'] for r in institution['runs'])
    overview['institution_by_environment_challenger']=[]
    for environment in ('abundant','constrained','scarce'):
        for challenger in ('neo_monarchy','resident_vote','hereditary'):
            rows=[r for r in institution['runs'] if r['environment']==environment and r['challenger']==challenger]
            overview['institution_by_environment_challenger'].append(dict(environment=environment,challenger=challenger,
                world_runs=len(rows),outcomes=dict(Counter(r['outcome'] for r in rows)),
                mean_adoptions=mean(r['institutional_adoptions'] for r in rows),
                mean_live_rule_sites=mean(r['challenger_rule_live_sites'] for r in rows),
                mean_original_site_population=mean(r['challenger_original_site_population'] for r in rows)))
    viability=panels['viability']
    overview['viability_by_environment_strategy']=[]
    for environment in ('abundant','constrained','scarce'):
        for strategy in ('C','D'):
            for temptation in (1,5):
                rows=[r for r in viability['runs'] if r['environment']==environment and r['pure_strategy']==strategy and r['temptation']==temptation]
                overview['viability_by_environment_strategy'].append(dict(environment=environment,pure_strategy=strategy,temptation=temptation,
                    world_runs=len(rows),world_extinctions=sum(r['final_population']==0 for r in rows),
                    mean_final_population=mean(r['final_population'] for r in rows),mean_births=mean(r['births'] for r in rows)))
    overview['posthoc_partial_accountability_coverage']=panels['partial_accountability']['coverage']
    overview['cautions']=['No historical or human genetic claims',
       'No certification of individual/group/society ESS',
       'Allele lineage cannot leave focal group when exit disabled; global fixation may be rival extinction',
       'Institution challenger frequency1/3 is not infinitesimally rare',
       'Final rule occupancy can reflect selective extinction rather than copying',
       'Initial assignment intent-to-treat, not conditioning on final rule',
       'Intervals describe synthetic seed variation with no multiple-testing correction']
    (directory/'stress_v04_overview.json').write_text(json.dumps(overview,indent=2)+'\n')
    provenance={'engine_source_sha256':engine,'runner_source_sha256':runner,
                'initialization':'Random independent owner indices per group, initial delegate nonowner where possible',
                'panels':{name:{'world_runs':p['world_runs'],'sha256':hashlib.sha256((directory/f'stress_v04_{name}.json').read_bytes()).hexdigest()}
                          for name,p in panels.items()},'total_world_runs':sum(p['world_runs'] for p in panels.values())}
    (directory/'stress_v04_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print(json.dumps({'total_world_runs':provenance['total_world_runs'],'engine':engine,'runner':runner},indent=2))

if __name__=='__main__':main()
