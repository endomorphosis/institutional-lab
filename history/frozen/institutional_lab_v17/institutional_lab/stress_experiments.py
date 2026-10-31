"""Seed-blocked analysis for resource-coupled stress experiments.

Conditions are synthetic interventions. Correlated sites, rounds, and assignment
rotations are averaged inside a seed block, never counted as independent trials.
"""
from __future__ import annotations

import math
import hashlib
from pathlib import Path
from statistics import mean, stdev


def _engine_hash():
    return hashlib.sha256(Path(__file__).with_name('multilevel.py').read_bytes()).hexdigest()


def _verify_engine(expected):
    if _engine_hash()!=expected:
        raise RuntimeError('engine source changed during experiment; discard and rerun')
    return expected


def paired_summary(differences):
    """Descriptive mean paired difference and approximate Student-t interval.

    The independent unit is one prespecified seed block. The interval describes
    stochastic variation in this model, not empirical uncertainty about countries.
    No multiple-comparison or causal generalization claim is implied.
    """
    values = tuple(float(x) for x in differences)
    if not values or not all(math.isfinite(x) for x in values):
        raise ValueError("at least one finite seed-block difference is required")
    n = len(values)
    center = mean(values)
    if n == 1:
        return {"seed_blocks": 1, "mean_difference": center,
                "sample_sd": None, "approximate_t95": None}
    # Two-sided 0.975 t quantiles. For intermediate df use the next smaller df,
    # yielding a conservative critical value rather than interpolated precision.
    quantiles = {1:12.706205, 2:4.302653, 3:3.182446, 4:2.776445,
                 5:2.570582, 6:2.446912, 7:2.364624, 8:2.306004,
                 9:2.262157, 10:2.228139, 12:2.178813, 15:2.131450,
                 20:2.085963, 25:2.059539, 29:2.045230, 30:2.042272,
                 40:2.021075, 60:2.000298, 120:1.979930}
    df = n-1
    critical = quantiles[max(k for k in quantiles if k <= df)]
    sd = stdev(values)
    half = critical*sd/math.sqrt(n)
    return {"seed_blocks": n, "mean_difference": center,
            "sample_sd": sd, "approximate_t95": [center-half, center+half],
            "interval_scope": "model seed variation, no multiple-testing correction"}


def _positive_integer(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def conditions():
    """Prespecified complete 48-cell factorial; no outcome-based selection."""
    from itertools import product
    rows=[]
    for environment,temptation,genetic,accountability,exit_p in product(
            ('abundant','constrained','scarce'),(1,5),(0.0,0.5),(0.0,1.0),(0.0,0.1)):
        rows.append({'condition_id':f'c{len(rows):02d}',
                     'environment':environment,'defection_temptation':temptation,
                     'genetic_strength':genetic,'accountability':accountability,
                     'exit_probability':exit_p})
    return rows


def regime_rotations():
    regimes=('neo_monarchy','resident_vote','hereditary')
    return tuple(regimes[i:]+regimes[:i] for i in range(len(regimes)))


def summarize_runs(runs, metrics):
    """Average rotation replicates inside each condition/seed before comparisons.

    A missing metric (e.g. allele frequency after extinction) excludes that entire
    seed from that metric's paired comparison, and missingness is reported. It
    never silently drops extinct runs from population or survival statistics.
    """
    from collections import defaultdict
    grouped=defaultdict(list)
    for row in runs:
        grouped[(row['condition_id'],row['seed'])].append(row)
    blocks=[]
    for (condition,seed), rows in sorted(grouped.items()):
        if len(rows)!=3 or {r['rotation'] for r in rows}!={0,1,2}:
            raise ValueError('each condition/seed requires all three rotations')
        if len({r['initial_state_hash'] for r in rows})!=1:
            raise ValueError('counterbalanced runs must share initial physical/genetic state')
        regime_values={}
        for regime in regime_rotations()[0]:
            values={}
            for metric in metrics:
                v=[r['regime_metrics'][regime].get(metric) for r in rows]
                values[metric]=mean(v) if all(x is not None and math.isfinite(x) for x in v) else None
            regime_values[regime]=values
        blocks.append({'condition_id':condition,'seed':seed,'regime_metrics':regime_values})
    comparisons=[]
    for condition in sorted({r['condition_id'] for r in runs}):
        selected=[b for b in blocks if b['condition_id']==condition]
        for rival in ('resident_vote','hereditary'):
            for metric in metrics:
                pairs=[(b['regime_metrics'][rival][metric],b['regime_metrics']['neo_monarchy'][metric]) for b in selected]
                complete=[a-b for a,b in pairs if a is not None and b is not None]
                comparisons.append({'condition_id':condition,'metric':metric,
                    'contrast':rival+'_minus_neo_monarchy','missing_seed_blocks':len(pairs)-len(complete),
                    **(paired_summary(complete) if complete else {'seed_blocks':0,'mean_difference':None,
                        'sample_sd':None,'approximate_t95':None})})
    return {'seed_blocks':blocks,'paired_comparisons':comparisons,
            'analysis_unit':'condition-specific seed block averaged over three cyclic assignments',
            'uncertainty_scope':'synthetic seed variation; no multiple-comparison correction or real-world inference'}

METRICS=('population','population_per_founder','births_per_founder',
         'local_maturations_per_founder','deaths_per_founder','food_consumed_per_founder',
         'cooperation_rate','genetic_cooperator_frequency','group_extinctions',
         'controller_turnovers','diversion_per_founder','nutrition_fraction',
         'harvest_need_ratio','initial_regrowth_maintenance_ratio','biomass_limited_actions','extraction_shortfall',
         'institutional_adoptions','institutional_descendants','migration_net',
         'founder_parenthood_events','founder_matured_parenthood_events')


def _compact_run(result, condition_id, rotation):
    """Retain run-level measures; full events can be reproduced from seed/config."""
    config=result['config']
    founders=config['groups_per_society']*config['founders_per_group']
    regime_metrics={}
    for society in result['societies']:
        si=society['society']
        origin_founders=[p for p in result['individuals'] if si*founders<=p['pid']<(si+1)*founders]
        initial_regime=society['initial_regime']
        if initial_regime in regime_metrics:
            raise ValueError('factorial requires one site per initial regime')
        v={key:society.get(key) for key in METRICS if key in society}
        v.update(population_per_founder=society['population']/founders,
            births_per_founder=society['births']/founders,
            local_maturations_per_founder=society['offspring_matured']/founders,
            deaths_per_founder=society['deaths']/founders,
            food_consumed_per_founder=society['food_consumed']/founders,
            diversion_per_founder=society['diversion']/founders,
            nutrition_fraction=society['food_consumed']/society['maintenance_need'] if society['maintenance_need'] else None,
            initial_regrowth_maintenance_ratio=society['potential_regrowth_per_tick']/(2*founders),
            migration_net=society['migration_in']-society['migration_out'],
            founder_parenthood_events=sum(p['offspring'] for p in origin_founders)/founders,
            founder_matured_parenthood_events=sum(p['matured_offspring'] for p in origin_founders)/founders)
        regime_metrics[initial_regime]=v
    origin_fitness=[]
    all_founders=[p for p in result['individuals'] if p['pid']<3*founders]
    for gene in (0,1):
        group=[p for p in all_founders if p['gene']==gene]
        origin_fitness.append({'gene':gene,'founders':len(group),
            'parenthood_events':sum(p['offspring'] for p in group),
            'matured_parenthood_events':sum(p['matured_offspring'] for p in group),
            'mean_parenthood_events':mean(p['offspring'] for p in group) if group else None})
    return {'condition_id':condition_id,'seed':result['seed'],'rotation':rotation,
        'initial_state_hash':result['initial_state_hash'],'regime_metrics':regime_metrics,
        'societies':result['societies'],'groups':result['groups'],
        'founder_genotype_fitness':origin_fitness,'ledger':result['ledger'],
        'gene_events':result.get('gene_events'), 'initial_allele_ones':result.get('initial_allele_ones'),
        'final_allele_ones':result.get('final_allele_ones')}


def _factorial_job(job):
    from .multilevel import StressConfig, run
    condition,seed,rotation,horizon=job
    config=StressConfig(horizon=horizon,**{k:v for k,v in condition.items() if k!='condition_id'})
    result=run(seed=seed,config=config,regimes=regime_rotations()[rotation])
    return _compact_run(result,condition['condition_id'],rotation)


def run_factorial(*, seeds=30, horizon=30, workers=1):
    """Complete fixed-design resource/genetic-pressure experiment."""
    engine_hash=_engine_hash()
    from concurrent.futures import ProcessPoolExecutor
    _positive_integer(seeds,'seeds');_positive_integer(horizon,'horizon');_positive_integer(workers,'workers')
    design=conditions()
    jobs=[(cell,seed,rotation,horizon) for cell in design for seed in range(seeds) for rotation in range(3)]
    if workers==1:
        runs=[_factorial_job(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            runs=list(pool.map(_factorial_job,jobs,chunksize=6))
    if any(row['ledger']['balance']!=0 for row in runs):
        raise RuntimeError('nonzero resource ledger balance')
    return {'engine_source_sha256':_verify_engine(engine_hash),'schema':'institutional-lab/stress-factorial/v1','design':design,
        'independent_seeds_per_cell':seeds,'horizon':horizon,'rotations':regime_rotations(),
        'world_runs':len(runs),'metrics':METRICS,'runs':runs,**summarize_runs(runs,METRICS),
        'limits':['Initial regime is the intent-to-treat assignment; final adopted regime is retained separately',
            'Same seed/initial state, not guaranteed identical random events after histories diverge',
            'Sites and rotations are not independent observations',
            'Genetic strength is an artificial expression parameter, not empirical heritability',
            'Genetic mutation .01 and cultural learning .05 remain separate, fixed parameters',
            'Per-founder site totals can include migrants; origin-founder parenthood metrics are separate',
            'Parenthood events count both parents, not distinct children or genetic copies',
            'Initial potential regrowth ratio excludes stock, effort and reproduction costs',
            'Gross harvest/maintenance ratio includes later effort costs; it is behavior-mediated supply, not environmental potential',
            'Group survival, institutional adoption and society productivity do not certify ESS',
            'Raw run-level summaries retained; individual events reconstructed from parameters/seed']}


def _allele_job(job):
    from .multilevel import StressConfig, run
    environment,regime,temptation,accountability,resident_gene,strength,seed,horizon=job
    config=StressConfig(environment=environment,horizon=horizon,
        defection_temptation=temptation,accountability=accountability,
        genetic_strength=strength,genetic_mutation=0,cultural_learning=0,
        cultural_mutation=0,exit_probability=0,institutional_learning=0,
        institutional_mutation=0,trace=True)
    founder_count=3*config.groups_per_society*config.founders_per_group
    focal=seed%founder_count
    override={'gene':resident_gene,'culture':'C' if resident_gene else 'D','flip_gene_ids':[focal]}
    result=run(seed,config,(regime,)*3,override)
    alive=[p for p in result['individuals'] if p['alive']]
    carriers=sum(p['gene']==1-resident_gene for p in alive)
    focal_person=next(p for p in result['individuals'] if p['pid']==focal)
    focal_group=focal//config.founders_per_group
    local_alive=[p for p in alive if p['group']==focal_group]
    local_carriers=sum(p['gene']==1-resident_gene for p in local_alive)
    local_outcome=('group_extinction' if not local_alive else 'allele_lost' if not local_carriers else
                   'allele_fixed' if local_carriers==len(local_alive) else 'mixed_at_horizon')
    outcome=('world_extinction' if not alive else 'allele_lost' if not carriers else
             'allele_fixed' if carriers==len(alive) else 'mixed_at_horizon')
    return {'environment':environment,'regime':regime,'temptation':temptation,
        'accountability':accountability,'resident_gene':resident_gene,
        'mutant_gene':1-resident_gene,'genetic_strength':strength,'seed':seed,
        'focal_founder':focal,'focal_group':focal_group,
        'final_focal_group_population':len(local_alive),'final_focal_group_mutant_carriers':local_carriers,
        'final_focal_group_mutant_frequency':local_carriers/len(local_alive) if local_alive else None,
        'focal_group_outcome':local_outcome,'initial_population':founder_count,'initial_mutant_carriers':1,
        'initial_state_hash':result['initial_state_hash'],'outcome':outcome,
        'final_population':len(alive),'final_mutant_carriers':carriers,
        'final_mutant_frequency':carriers/len(alive) if alive else None,
        'focal_offspring':focal_person['offspring'],
        'focal_matured_offspring':focal_person['matured_offspring'],
        'total_births':sum(s['births'] for s in result['societies']),
        'total_matured':sum(s['offspring_matured'] for s in result['societies']),
        'ledger_balance':result['ledger']['balance'],'trajectory':[{k:row[k] for k in
            ('tick','population','allele_ones','gene_events') if k in row} for row in result['trace']]}


def run_allele_challenges(*,seeds=36,horizon=30,workers=1):
    engine_hash=_engine_hash()
    from concurrent.futures import ProcessPoolExecutor
    from itertools import product
    _positive_integer(seeds,'seeds');_positive_integer(horizon,'horizon');_positive_integer(workers,'workers')
    parameters=list(product(('abundant','constrained','scarce'),regime_rotations()[0],
                            (1,5),(0.,1.),(0,1),(0.,1.)))
    jobs=[(*p,seed,horizon) for p in parameters for seed in range(seeds)]
    if workers==1:runs=[_allele_job(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:runs=list(pool.map(_allele_job,jobs,chunksize=8))
    grouped={p:[] for p in parameters}
    for r in runs:grouped[tuple(r[k] for k in ('environment','regime','temptation','accountability','resident_gene','genetic_strength'))].append(r)
    summary=[]
    for parameters,rows in grouped.items():
        summary.append({**dict(zip(('environment','regime','temptation','accountability','resident_gene','genetic_strength'),parameters)),
            'replicates':len(rows),'outcomes':{name:sum(r['outcome']==name for r in rows)
                for name in ('world_extinction','allele_lost','allele_fixed','mixed_at_horizon')},
            'focal_group_outcomes':{name:sum(r['focal_group_outcome']==name for r in rows) for name in
                ('group_extinction','allele_lost','allele_fixed','mixed_at_horizon')},
            'mean_final_focal_group_mutant_carriers':mean(r['final_focal_group_mutant_carriers'] for r in rows),
            'mean_final_population':mean(r['final_population'] for r in rows),
            'mean_final_mutant_carriers':mean(r['final_mutant_carriers'] for r in rows),
            'mean_focal_offspring':mean(r['focal_offspring'] for r in rows),
            'mean_focal_matured_offspring':mean(r['focal_matured_offspring'] for r in rows)})
    paired=[]
    for p in product(('abundant','constrained','scarce'),regime_rotations()[0],(1,5),(0.,1.),(0,1)):
        neutral={r['seed']:r for r in grouped[(*p,0.)]}
        expressed={r['seed']:r for r in grouped[(*p,1.)]}
        if any(neutral[s]['initial_state_hash']!=expressed[s]['initial_state_hash'] for s in neutral):
            raise RuntimeError('allele expression controls have unmatched initial state')
        for metric in ('final_mutant_carriers','final_population','final_focal_group_mutant_carriers','final_focal_group_population','focal_offspring','focal_matured_offspring'):
            paired.append({**dict(zip(('environment','regime','temptation','accountability','resident_gene'),p)),
                'metric':metric,'contrast':'expression_one_minus_zero',
                **paired_summary([expressed[s][metric]-neutral[s][metric] for s in neutral])})
    return {'engine_source_sha256':_verify_engine(engine_hash),'schema':'institutional-lab/allele-challenges/v1','world_runs':len(runs),
        'horizon':horizon,'seeds_per_condition':seeds,'runs':runs,'summary':summary,'paired_expression_controls':paired,
        'limits':['One altered abstract inherited allele among36founders; not empirical human genetic effects',
            'Mating is within groups and exit is disabled: allele cannot leave focal group',
            'Global allele fixation may reflect disappearance of disconnected resident groups, not spread into them',
            'Focal-group invasion and global outcomes reported separately; no well-mixed fixation interpretation',
            'Genetic and cultural mutation, cultural learning, institutional copying and exit disabled',
            'Resident culture fixed C for resident_gene1 and D for resident_gene0',
            'Expression zero is a measured neutral-marker control, not constant-N neutral1/N assumption',
            'Expression intervention changes ecological feedback, not only a fixed reproductive advantage',
            'Focal founder position cycles through36IDs;36seeds balances each position once',
            'Global extinction is separate from allele loss; mixed at horizon is not ESS',
            'Allele transmission and genealogy are distinct; offspring count is not transmitted gene copies']}


def _institution_job(job):
    from .multilevel import StressConfig, run
    environment,challenger,incumbent,accountability,exit_p,seed,position,horizon=job
    config=StressConfig(environment=environment,horizon=horizon,defection_temptation=5,
        genetic_strength=.5,accountability=accountability,exit_probability=exit_p,
        institutional_learning=.3,institutional_mutation=0,trace=True)
    regimes=[incumbent]*3;regimes[position]=challenger
    result=run(seed,config,tuple(regimes))
    live=[s for s in result['societies'] if s['population']>0]
    lineage_sites=sum(s['institution_lineage']==position for s in live)
    challenger_sites=sum(s['regime']==challenger for s in live)
    return {'environment':environment,'challenger':challenger,'incumbent':incumbent,
        'accountability':accountability,'exit_probability':exit_p,'seed':seed,'position':position,
        'initial_state_hash':result['initial_state_hash'],'final_live_societies':len(live),
        'challenger_rule_live_sites':challenger_sites,'challenger_lineage_live_sites':lineage_sites,
        'challenger_original_site_population':result['societies'][position]['population'],
        'challenger_original_site_births':result['societies'][position]['births'],
        'outcome':('world_extinction' if not live else 'challenger_rule_absent' if not challenger_sites else
            'challenger_rule_all_live_sites' if challenger_sites==len(live) else 'mixed_rules_at_horizon'),
        'institutional_adoptions':sum(s['institutional_adoptions'] for s in result['societies']),
        'final_regimes':[s['regime'] for s in result['societies']],
        'final_populations':[s['population'] for s in result['societies']],
        'ledger_balance':result['ledger']['balance'],'trajectory':[{k:row[k] for k in
            ('tick','populations','regimes','lineages') if k in row} for row in result['trace']]}


def run_institution_challenges(*,seeds=30,horizon=30,workers=1):
    engine_hash=_engine_hash()
    from concurrent.futures import ProcessPoolExecutor
    from itertools import product, permutations
    _positive_integer(seeds,'seeds');_positive_integer(horizon,'horizon');_positive_integer(workers,'workers')
    design=[(e,m,r,a,x) for e,(m,r),a,x in product(('abundant','constrained','scarce'),
              permutations(regime_rotations()[0],2),(0.,1.),(0.,.1))]
    jobs=[(*p,seed,position,horizon) for p in design for seed in range(seeds) for position in range(3)]
    if workers==1:runs=[_institution_job(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:runs=list(pool.map(_institution_job,jobs,chunksize=8))
    summary=[]
    fields=('environment','challenger','incumbent','accountability','exit_probability')
    for p in design:
        rows=[r for r in runs if tuple(r[k] for k in fields)==p]
        blocks=[]
        for seed in range(seeds):
            selected=[r for r in rows if r['seed']==seed]
            if len({r['initial_state_hash'] for r in selected})!=1:raise RuntimeError('institution position controls not initially matched')
            blocks.append({metric:mean(r[metric] for r in selected) for metric in
                ('final_live_societies','challenger_rule_live_sites','challenger_lineage_live_sites',
                 'challenger_original_site_population','challenger_original_site_births','institutional_adoptions')})
        summary.append({**dict(zip(fields,p)),'world_runs':len(rows),'independent_seed_blocks':seeds,
            'outcomes':{name:sum(r['outcome']==name for r in rows) for name in
                ('world_extinction','challenger_rule_absent','challenger_rule_all_live_sites','mixed_rules_at_horizon')},
            'seed_block_metric_summaries':{metric:paired_summary([b[metric] for b in blocks]) for metric in blocks[0]}})
    return {'engine_source_sha256':_verify_engine(engine_hash),'schema':'institutional-lab/institution-challenges/v1','world_runs':len(runs),
        'horizon':horizon,'seeds_per_condition':seeds,'runs':runs,'summary':summary,
        'limits':['One challenger among three societies is finite-frequency challenge, not rare invasion or formal ESS',
            'All three challenger positions counterbalanced inside each seed block',
            'Institutional transmission is costly cultural copying, not biological reproduction of society',
            'Learning .3, temptation5, geneticstrength.5; only ecology/accountability/exit varied in this panel',
            'No institutional mutation; all-live-site dominance can result from rival extinction, not adoption',
            'Rule occupancy, lineage occupancy, adoption events and original-site descendants are distinct',
            'Summary t intervals are seed variation of outcomes, despite generic mean_difference field naming']}


def _viability_job(job):
    from .multilevel import StressConfig,run
    environment,regime,temptation,accountability,gene,seed,horizon=job
    config=StressConfig(environment=environment,horizon=horizon,defection_temptation=temptation,
        accountability=accountability,genetic_strength=1,genetic_mutation=0,
        cultural_learning=0,cultural_mutation=0,exit_probability=0,institutional_learning=0)
    result=run(seed,config,(regime,)*3,{'gene':gene,'culture':'C' if gene else 'D'})
    return dict(environment=environment,regime=regime,temptation=temptation,
        accountability=accountability,pure_strategy='C' if gene else 'D',seed=seed,
        final_population=sum(s['population'] for s in result['societies']),
        births=sum(s['births'] for s in result['societies']),
        matured=sum(s['offspring_matured'] for s in result['societies']),
        consumed=sum(s['food_consumed'] for s in result['societies']),
        gross_harvest=sum(s['food_supply_generated'] for s in result['societies']),
        maintenance_need=sum(s['maintenance_need'] for s in result['societies']),
        ledger_balance=result['ledger']['balance'])


def run_viability_controls(*,seeds=30,horizon=30,workers=1):
    engine_hash=_engine_hash()
    from concurrent.futures import ProcessPoolExecutor
    from itertools import product
    _positive_integer(seeds,'seeds');_positive_integer(horizon,'horizon');_positive_integer(workers,'workers')
    design=list(product(('abundant','constrained','scarce'),regime_rotations()[0],(1,5),(0.,1.),(0,1)))
    jobs=[(*p,seed,horizon) for p in design for seed in range(seeds)]
    if workers==1:runs=[_viability_job(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:runs=list(pool.map(_viability_job,jobs,chunksize=8))
    return {'engine_source_sha256':_verify_engine(engine_hash),'schema':'institutional-lab/viability-controls/v1','world_runs':len(runs),
            'horizon':horizon,'seeds_per_condition':seeds,'runs':runs,
            'limits':['Pure C/D controls test whether resource/demographic rules structurally prevent persistence',
                      'Temptation1 yields less private harvest than effort plus maintenance: deliberate low-return control',
                      'Temptation5 permits private surplus; all costs remain physically funded',
                      'No mutation, cultural copying, institution copying or exit; population may vary']}
