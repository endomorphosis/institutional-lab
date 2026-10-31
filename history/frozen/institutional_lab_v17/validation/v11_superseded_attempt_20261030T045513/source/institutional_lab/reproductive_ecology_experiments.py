"""Predeclared reproductive/resource invasion pilot; synthetic, not human ESS."""
from __future__ import annotations

from fractions import Fraction
from itertools import product


def _payoff(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError('exact integer or Fraction payoff required')
    return Fraction(value)


def classify_two_strategy_game(matrix):
    """Classical symmetric two-strategy ESS, not a finite ABM certificate.

    matrix[i][j] is strategy i's payoff against j. A pure strategy i is ESS
    iff Aii>Aji, or Aii==Aji and Aij>Ajj. An interior ESS is included only
    when the unique interior equilibrium has a strictly negative payoff slope.
    """
    if not isinstance(matrix, (tuple, list)) or len(matrix) != 2 or any(
            not isinstance(row, (tuple, list)) or len(row) != 2 for row in matrix):
        raise ValueError('2 by 2 payoff matrix required')
    a, b, c, d = [_payoff(x) for row in matrix for x in row]
    pure = (a > c or a == c and b > d, d > b or d == b and c > a)
    invades = (c > a, b > d)  # strategy 1 into 0; strategy 0 into 1
    slope = a - b - c + d
    interior = (d - b) / slope if slope else None
    interior_exists = interior is not None and 0 < interior < 1
    neutral = a == c and b == d
    return dict(payoffs=[[str(a), str(b)], [str(c), str(d)]],
        pure_ess=list(pure), strict_first_order_invasion=list(invades),
        interior_frequency_strategy_zero=str(interior) if interior_exists else None,
        interior_ess=bool(interior_exists and slope < 0),
        neutral_everywhere=neutral,
        classification=('neutral' if neutral else 'bistability' if all(pure) else
            'mutual_invasion' if all(invades) else 'pure_zero_ess' if pure[0] else
            'pure_one_ess' if pure[1] else 'boundary_degenerate'),
        interpretation='exact symmetric frequency-dependent game, not the agent-based model')


def resident_advantage(matrix, resident, epsilon):
    """Resident minus mutant payoff against (1-epsilon) resident+epsilon mutant."""
    if resident not in (0, 1) or type(resident) is not int:
        raise ValueError('resident must be 0 or 1')
    classify_two_strategy_game(matrix)
    e = _payoff(epsilon)
    if not 0 < e < 1:
        raise ValueError('epsilon must be strictly between zero and one')
    mutant = 1 - resident
    rr, rm = map(_payoff, matrix[resident]) if resident == 0 else (
        _payoff(matrix[1][1]), _payoff(matrix[1][0]))
    mr, mm = (_payoff(matrix[mutant][resident]), _payoff(matrix[mutant][mutant]))
    return (1-e)*(rr-mr)+e*(rm-mm)


def restraint_game(u,b,c,g,p,k):
    """Hypothetical reproductive-value game, not fitted ABM payoffs.

    R restraint, O overharvest. b is ecological benefit from each restraint,
    c restraint cost, g private overharvest gain, p conditional sanction on O,
    k enforcement cost borne by R against O, u common background payoff.
    """
    u,b,c,g,p,k=map(_payoff,(u,b,c,g,p,k))
    if any(x<0 for x in (b,c,g,p,k)):
        raise ValueError('nonnegative ecological benefit/cost/gain/penalty required')
    return [[u+2*b-c,u+b-c-k],[u+b+g-p,u+g]]


def exact_game_assays():
    named = {
        'coordination': [[4, 0], [0, 3]],
        'anti_coordination': [[1, 4], [3, 2]],
        'dominance': [[4, 3], [2, 1]],
        'neutral': [[2, 2], [2, 2]],
        'second_order_ess': [[2, 3], [2, 1]],
    }
    count = 0
    for values in product(range(-2, 3), repeat=4):
        matrix = [values[:2], values[2:]]
        classification = classify_two_strategy_game(matrix)
        for resident in (0, 1):
            mutant = 1-resident
            x = matrix[resident][resident]-matrix[mutant][resident]
            y = matrix[resident][mutant]-matrix[mutant][mutant]
            # Small enough to preserve the sign of every nonzero integer x.
            e = Fraction(1, 2*(abs(y-x)+1))
            advantage = resident_advantage(matrix, resident, e)
            expected = x > 0 or x == 0 and y > 0
            if classification['pure_ess'][resident] != expected or (advantage > 0) != expected:
                raise RuntimeError('exact ESS criterion disagrees with small-mutant payoff')
            count += 1
    return dict(schema='institutional-lab/reproductive-exact-game/v1',
        named_games={key: classify_two_strategy_game(value) for key, value in named.items()},
        resource_games={name:dict(parameters=dict(zip(('u','b','c','g','p','k'),values)),
            restraint_threshold='b+p > c+g',
            **classify_two_strategy_game(restraint_game(*values)))
            for name,values in {'enforced_bistability':(0,3,2,2,2,1),
                'weak_enforcement_overharvest':(0,3,2,2,0,0),
                'strong_ecological_return_restraint':(0,6,2,2,0,0)}.items()},
        exhaustive_matrices=625, ordered_resident_checks=count,
        matrix_entry_domain=list(range(-2, 3)),
        limits=['Payoffs are analytic examples, not calibrated fertility or resource payoffs',
                'No mapping from these games to the full ABM has been proved'])

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
from statistics import mean
import time
from .multilevel import ECOLOGIES, REGIMES
from .conflict_experiments import regime_rotations
from .coevolution_experiments import paired_statistics, _numeric

SCHEMA = 'institutional-lab/reproductive-ecology-experiments/v1'
PANELS = ('individual', 'kin', 'roles', 'bundles', 'institutions', 'resources')
LOCI = ('fertility', 'investment', 'status_choice', 'pair_capacity', 'stewardship')
BURN_IN = 12
FOLLOW_UP = 36
RAW_SHARD_WORLDS = 128
MAX_RAW_SHARD_BYTES = 12_000_000
PRIMARY_METRICS = ('population', 'births_post', 'matured_post', 'nutrition_fraction',
    'origin_final_mass', 'origin_adult_final_mass', 'origin_mass_time',
    'origin_founder_matured_offspring', 'focal_site_population',
    'institution_origin_rule_occupied_sites', 'mineral_remaining', 'biomass_remaining')


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def resource_scenarios():
    return (
        ('reference', {}),
        ('slow_regrowth', {'renewable_regrowth_fraction': .05}),
        ('renewable_only', {'initial_minerals': 0}),
        ('care_channel_off', {'care_budget_low': 0, 'care_budget_high': 0, 'investment_endowment': 0}),
        ('strict_upward', {'status_threshold': -1}),
        ('permissive_status', {'status_threshold': 10000}),
        ('short_planning', {'planning_horizon': 1}),
        ('free_bonds', {'bond_maintenance_cost': 0}),
        ('cheap_exit', {'exit_probability': .3, 'exit_cost': 0}),
    )


def design(panel):
    if panel not in PANELS:
        raise ValueError('unknown panel')
    scenarios = []
    if panel in ('individual', 'kin', 'roles'):
        for locus in (LOCI if panel == 'individual' else ('investment', 'stewardship') if panel == 'kin' else ('pair_capacity','status_choice')):
            for resident, value, direction in ((0,1,'high'),(1,0,'low')):
                for arm in ('neutral', 'rare'):
                    scenarios.append(dict(scenario=f'{arm}_{direction}_{locus}',
                        locus=locus, resident_value=resident,
                        value=resident if arm == 'neutral' else value,
                        arm=arm, baseline=f'neutral_{direction}_{locus}',
                        overrides={'reproductive_roles':'complementary'} if panel=='roles' else {}))
    elif panel == 'bundles':
        for loci in (('fertility','investment'),('pair_capacity','status_choice')):
            for resident,value,direction in ((0,1,'high'),(1,0,'low')):
                name='_'.join(loci)
                for arm in ('neutral','rare'):
                    scenarios.append(dict(scenario=f'{arm}_{direction}_{name}',loci=list(loci),
                        resident_value=resident,value=resident if arm=='neutral' else value,arm=arm,
                        baseline=f'neutral_{direction}_{name}',overrides={}))
    elif panel == 'institutions':
        for resident in REGIMES:
            for challenger in REGIMES:
                scenarios.append(dict(scenario=f'{resident}_to_{challenger}',
                    resident_regime=resident, challenger_regime=challenger,
                    arm='neutral' if resident == challenger else 'rare',
                    baseline=f'{resident}_to_{resident}', overrides={}))
    else:
        scenarios = [dict(scenario=name, arm='neutral' if name == 'reference' else 'stress',
            baseline='reference', overrides=overrides) for name,overrides in resource_scenarios()]
    return [dict(panel=panel, environment=environment,
                 condition_id=environment+'/'+s['scenario'], **s)
            for environment in ECOLOGIES for s in scenarios]


def source_provenance():
    root = Path(__file__).resolve().parents[1]
    names = ['institutional_lab/__init__.py', 'institutional_lab/reproductive_ecology.py',
        'institutional_lab/reproductive_ecology_experiments.py',
        'institutional_lab/social_genetics.py', 'institutional_lab/resistance.py',
        'institutional_lab/coevolution.py', 'institutional_lab/strategic.py',
        'institutional_lab/conflict.py', 'institutional_lab/multilevel.py',
        'institutional_lab/coevolution_experiments.py',
        'institutional_lab/conflict_experiments.py',
        'institutional_lab/strategic_experiments.py', 'institutional_lab/stress_experiments.py',
        'docs/REPRODUCTIVE_ECOLOGY_EXPERIMENTS.md',
        'tests/test_reproductive_ecology_experiments.py',
        'tests/test_reproductive_ecology.py', 'tests/test_reproductive_ecology_audit.py']
    files = {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names}
    return dict(files_sha256=files, combined_sha256=_hash(files))


def _config(cell, burn_in, follow_up):
    from .reproductive_ecology import ReproductiveConfig
    common=dict(environment=cell['environment'], horizon=burn_in+follow_up,
        trace=True, defection_temptation=5, exit_probability=0.,
        institutional_learning=.1, institutional_mutation=0.,
        reproductive_mutation=0., social_mutation=0., genetic_mutation=0.,
        trait_mutation=0., cultural_mutation=0., attitude_mutation=0.,
        ideology_innovation=0.)
    return ReproductiveConfig(**(common | cell['overrides']))


def _viability(world, focal_site):
    people = world.living()
    adults = world.living(adult=True)
    site_adults = world.living(society=focal_site, adult=True)
    return dict(population=len(people), adults=len(adults), focal_site_adults=len(site_adults),
        births=sum(s['births'] for s in world.societies),
        matured=sum(s['matured'] for s in world.societies),
        adequately_fed=sum(p.nutrition==2 for p in people),
        residents_with_more_than_one_age_tick=sum(p.age<world.config.maximum_age-1 for p in people),
        any_juveniles=any(p.age<world.config.maturity for p in people),
        adult_role_counts={str(role):sum(world.reproductive_roles[p.pid]==role for p in adults) for role in (0,1)},
        pair_count=len(world.pairs),
        population_history=[r['population'] for r in world.reproductive_trajectories],
        interpretation='descriptive burn-in viability, not equilibrium or reproductive replacement proof')


def _event_summary(events):
    return dict(records=len(events), counts=dict(Counter(e['event'] for e in events)), sha256=_hash(events))


def _aggregate_origin_path(records, labels, burn_in, follow_up):
    if not labels:
        return []
    index = {(r['label'],r['tick']):r for r in records}
    if len(index) != len(records):
        raise RuntimeError('duplicate label/tick origin record')
    output = []
    for tick in range(burn_in, burn_in+follow_up+1):
        rows = [index[(label,tick)] for label in labels]
        n = rows[0]['population']
        if any(row['population'] != n for row in rows):
            raise RuntimeError('origin population mismatch')
        mass = sum(r['origin_mass'] for r in rows)
        if not 0 <= mass <= n:
            raise RuntimeError('overlapping locus-origin tags')
        output.append(dict(tick=tick, elapsed=tick-burn_in, population=n,
            origin_mass=mass, origin_frequency=mass/n if n else None,
            mature_origin_mass=sum(r['mature_origin_mass'] for r in rows),
            founder_offspring=sum(r['founder_offspring'] for r in rows),
            founder_matured_offspring=sum(r['founder_matured_offspring'] for r in rows),
            founder_survivors=sum(r['founder_survives'] for r in rows),
            carrier_offspring=sum(r['carrier_offspring'] for r in rows),
            carrier_matured_offspring=sum(r['carrier_matured_offspring'] for r in rows)))
    return output


def origin_metrics(path):
    keys = ('origin_final_mass','origin_adult_final_mass','origin_final_frequency',
        'origin_mass_time','origin_adult_mass_time','origin_founder_offspring',
        'origin_founder_matured_offspring','origin_founder_survivors',
        'origin_loss','origin_world_extinction','origin_fixation','origin_censored')
    if not path:
        return dict.fromkeys(keys)
    final = path[-1]
    loss = next((r['tick'] for r in path if r['population']>0 and
        (r.get('component_origin_lost',r['origin_mass']==0))),None)
    extinction = next((r['tick'] for r in path if r['population']==0),None)
    fixation = next((r['tick'] for r in path if r['population']>0 and r['origin_mass']==r['population']),None)
    fate = ('loss' if loss is not None and (extinction is None or loss<extinction) else
            'world_extinction' if extinction is not None else
            'fixation' if fixation is not None else 'censored')
    return dict(origin_final_mass=final['origin_mass'], origin_adult_final_mass=final['mature_origin_mass'],
        origin_final_frequency=final['origin_frequency'],
        origin_mass_time=sum(r['origin_mass'] for r in path[1:]),
        origin_adult_mass_time=sum(r['mature_origin_mass'] for r in path[1:]),
        origin_founder_offspring=final['founder_offspring'],
        origin_founder_matured_offspring=final['founder_matured_offspring'],
        origin_founder_survivors=final['founder_survivors'],
        **{'origin_'+name:int(fate==name) for name in ('loss','world_extinction','fixation','censored')})


def _joint_origin_snapshot(world,labels,loci,value,burn_in):
    people=world.living();n=len(people)
    carriers=[p for p in people if all(world._re_origin_markers[label]['values'].get(p.pid,0) for label in labels)]
    first=next(r for r in world._re_introduction_outcomes() if r['label']==labels[0])
    return dict(tick=world.tick,elapsed=world.tick-burn_in,population=n,
        origin_mass=len(carriers),origin_frequency=len(carriers)/n if n else None,
        mature_origin_mass=sum(p.age>=world.config.maturity for p in carriers),
        founder_offspring=first['founder_offspring'],founder_matured_offspring=first['founder_matured_offspring'],
        founder_survivors=int(first['founder_survives']),
        carrier_offspring=sum(p.offspring for p in carriers),
        carrier_matured_offspring=sum(p.matured_offspring for p in carriers),
        marginal_origin_masses={label:sum(world._re_origin_markers[label]['values'].get(p.pid,0) for p in people) for label in labels},
        component_origin_lost=any(not any(world._re_origin_markers[label]['values'].get(p.pid,0) for p in people) for label in labels),
        joint_phenotype_frequency=sum(all(world.reproductive_genomes[p.pid][locus]==value for locus in loci) for p in people)/n if n else None)


def _job(job):
    from .reproductive_ecology import ReproductiveWorld
    cell, seed, rotation, burn_in, follow_up = job
    panel = cell['panel']
    config = _config(cell,burn_in,follow_up)
    regimes = ((cell['resident_regime'],)*3 if panel == 'institutions' else regime_rotations()[rotation])
    focal_loci = cell.get('loci',[cell.get('locus')])
    overrides = {'loci':{locus:cell['resident_value'] for locus in focal_loci}} if panel in ('individual','kin','roles','bundles') else None
    world = ReproductiveWorld(seed,config,regimes,reproductive_trait_override=overrides)
    initial = world.report()
    for _ in range(burn_in): world.step()
    pre = world.report()
    pre_hash = _hash(pre)
    focal_site = (seed+rotation)%3
    viability = _viability(world,focal_site)
    focal_pid = None
    labels, cluster, excluded_kin = [],[],[]
    cluster_groups = []
    status = 'not_applicable'
    if panel in ('individual','kin','roles','bundles'):
        eligible = sorted(world.living(society=focal_site,adult=True),key=lambda p:p.pid)
        if not eligible:
            status = 'not_introduced_no_eligible_adult'
        else:
            focal_pid = eligible[(5*seed)%len(eligible)].pid
            focal = world.people[focal_pid]
            cluster = [focal_pid]
            if panel == 'kin':
                cluster = sorted(p.pid for p in world.living(adult=True) if world.close_kin(focal_pid,p.pid))
                excluded_kin = sorted(p.pid for p in world.living() if p.age<config.maturity and world.close_kin(focal_pid,p.pid))
            cluster_groups = sorted({world.people[pid].group for pid in cluster})
            for pid in cluster:
                for locus in focal_loci:
                    label = f'focal_{pid}_{locus}'
                    world.introduce_reproductive_trait(pid,locus,cell['value'],label)
                    labels.append(label)
            status = 'introduced'
    elif panel == 'institutions':
        if not world.living(society=focal_site,adult=True):
            status = 'not_introduced_no_eligible_adult'
        else:
            # Same neutral-origin resetting in both arms; no hidden parent-regime reclassification.
            for si,society in enumerate(world.societies): society['institution_lineage'] = si
            world.societies[focal_site]['regime'] = cell['challenger_regime']
            status = 'introduced'
    institution_path = []
    joint_origin_path = []
    def record_institution():
        if panel=='bundles' and labels:
            joint_origin_path.append(_joint_origin_snapshot(world,labels,focal_loci,cell['value'],burn_in))
        institution_path.append(dict(tick=world.tick,
            regimes=[s['regime'] for s in world.societies],
            lineages=[s['institution_lineage'] for s in world.societies],
            populations=[len(world.living(society=si)) for si in range(3)]))
    record_institution()
    for _ in range(follow_up):
        world.step(); record_institution()
    result = world.report()
    n = result['final_population']
    need = sum(s['maintenance_need'] for s in world.societies)
    eaten = sum(s['food_consumed'] for s in world.societies)
    metrics = dict(population=n, adult_population=len(world.living(adult=True)),
        births_post=sum(s['births'] for s in world.societies)-viability['births'],
        matured_post=sum(s['matured'] for s in world.societies)-viability['matured'],
        nutrition_fraction=eaten/need if need else None,
        world_extinct=int(n==0), introduced=int(status=='introduced'),
        initial_cluster_size=len(cluster) if panel in ('individual','kin','roles','bundles') else None,
        initial_cluster_fraction=len(cluster)/viability['population'] if cluster else None,
        focal_site_population=len(world.living(society=focal_site)),
        mineral_remaining=sum(world.minerals), biomass_remaining=sum(g['biomass'] for g in world.groups),
        mineral_exhausted=int(sum(world.minerals)==0),
        mineral_depleted_from_positive=int(world.initial_minerals>0 and sum(world.minerals)==0),
        first_mineral_depletion_tick=(next((r['tick'] for r in world.reproductive_trajectories if sum(r['minerals'])==0),None) if world.initial_minerals>0 else None),
        final_pair_count=len(world.pairs),
        post_population_minimum=min(r['population'] for r in world.reproductive_trajectories if r['tick']>burn_in),
        zero_biomass_groups=sum(g['biomass']==0 for g in world.groups),
        population_time_post=sum(r['population'] for r in world.reproductive_trajectories if r['tick']>burn_in),
        institution_origin_occupied_sites=(sum(s['institution_lineage']==focal_site and bool(world.living(society=si))
            for si,s in enumerate(world.societies)) if panel=='institutions' and status=='introduced' else None),
        institution_origin_rule_occupied_sites=(sum(s['institution_lineage']==focal_site and s['regime']==cell['challenger_regime'] and bool(world.living(society=si))
            for si,s in enumerate(world.societies)) if panel=='institutions' and status=='introduced' else None),
        descriptive_challenger_regime_occupied_sites=(sum(s['regime']==cell['challenger_regime'] and bool(world.living(society=si))
            for si,s in enumerate(world.societies)) if panel=='institutions' and status=='introduced' else None))
    for key,value in result['reproductive_metrics'].items():
        metrics['reproductive.'+key] = value
        metrics['reproductive_post.'+key] = value-pre['reproductive_metrics'][key]
    for locus,counts in result['reproductive_trait_counts'].items():
        metrics['allele.'+locus] = counts['1']/n if n else None
    origin_path = (joint_origin_path if panel=='bundles' else
        _aggregate_origin_path(result['reproductive_introduction_trajectories'],labels,burn_in,follow_up))
    if panel in ('individual','kin','roles','bundles'): metrics.update(origin_metrics(origin_path))
    if panel=='bundles':
        metrics['joint_origin_absence_ticks']=sum(r['population']>0 and r['origin_mass']==0 for r in origin_path) if origin_path else None
        metrics['joint_origin_reassemblies']=sum(a['origin_mass']==0 and b['origin_mass']>0 for a,b in zip(origin_path,origin_path[1:])) if origin_path else None
    row = dict(condition_id=cell['condition_id'],panel=panel,seed=seed,rotation=rotation,
        config=result['config'],cell=cell,burn_in=burn_in,follow_up=follow_up,
        initial_state_hash=initial['initial_state_hash'],initial_identity_hash=initial['initial_identity_hash'],
        initial_trait_hash=initial['initial_trait_hash'],
        initial_reproductive_trait_hash=initial['initial_reproductive_trait_hash'],
        pre_intervention_hash=pre_hash,pre_intervention_viability=viability,
        focal_site=focal_site,focal_pid=focal_pid,
        focal_reproductive_role=world.reproductive_roles[focal_pid] if focal_pid is not None else None,
        introduction_status=status,
        cluster=cluster,excluded_immature_kin=excluded_kin,
        marginal_origin_paths={label:[r for r in result['reproductive_introduction_trajectories'] if r['label']==label] for label in labels} if panel=='bundles' else {},
        cluster_spatial_groups=cluster_groups,
        cluster_introduction_records=result['reproductive_introductions'],
        metrics=metrics,origin_path=origin_path,institution_path=institution_path,
        ledger=result['ledger'],mineral_ledger=result['mineral_ledger'],
        initial_reproductive_trait_counts=result['initial_reproductive_trait_counts'],
        reproductive_trait_counts=result['reproductive_trait_counts'],
        reproductive_trait_ledger=result['reproductive_trait_ledger'],
        reproductive_event_summary=_event_summary(result['reproductive_events']),
        reproductive_trait_event_summary=_event_summary(result['reproductive_trait_events']),
        full_report_sha256=_hash(result),
        final_sites=[dict(site=si,initial_regime=regimes[si],regime=s['regime'],lineage=s['institution_lineage'],
            population=len(world.living(society=si)),adult_population=len(world.living(society=si,adult=True)),
            births=s['births'],matured=s['matured']) for si,s in enumerate(world.societies)])
    if seed==0 and rotation==0:
        row['audit']=dict(reproductive_events=result['reproductive_events'],
            reproductive_trait_events=result['reproductive_trait_events'],
            reproductive_trajectories=result['reproductive_trajectories'],
            introduction_records=result['reproductive_introduction_trajectories'])
    return row


def validate_accounting(rows):
    for row in rows:
        ledger = row['ledger']
        if ledger['initial']+ledger['renewable_input'] != ledger['remaining']+sum(ledger['outflows'].values()):
            raise RuntimeError('food ledger imbalance')
        mineral = row['mineral_ledger']
        if mineral['initial'] != mineral['remaining']+mineral['active_capital']+mineral['retired']:
            raise RuntimeError('mineral ledger imbalance')
        for locus,counts in row['reproductive_trait_counts'].items():
            events = row['reproductive_trait_ledger'][locus]
            for a in (0,1):
                expected = row['initial_reproductive_trait_counts'][locus][str(a)]
                expected += events[f'birth_inherited_{a}']+events[f'mutation_{1-a}_to_{a}']-events[f'mutation_{a}_to_{1-a}']
                expected += events[f'intervention_{1-a}_to_{a}']-events[f'intervention_{a}_to_{1-a}']-events[f'deaths_{a}']
                if expected != counts[str(a)]: raise RuntimeError('new locus census imbalance')
            if sum(counts.values()) != row['metrics']['population']:
                raise RuntimeError('new locus population denominator mismatch')
    return dict(food_ledgers_closed=True,mineral_ledgers_closed=True,reproductive_allele_ledgers_closed=True,worlds=len(rows))


def validate_matching(rows,cells):
    bykey={(r['condition_id'],r['seed'],r['rotation']):r for r in rows}
    comparisons=0
    for cell in cells:
        if cell['arm']=='neutral' or cell['panel']=='resources':continue
        for row in (r for r in rows if r['condition_id']==cell['condition_id']):
            baseline=bykey[(cell['environment']+'/'+cell['baseline'],row['seed'],row['rotation'])]
            for key in ('pre_intervention_hash','focal_pid','focal_site','cluster','introduction_status'):
                if row[key]!=baseline[key]:raise RuntimeError('paired pre-intervention mismatch: '+key)
            comparisons+=1
    return dict(matched_pairs=comparisons,full_pre_intervention_reports_identical=True)


def summarize(rows,cells,seeds):
    metrics=sorted({key for r in rows for key in r['metrics']})
    blocks=[]
    for cell in cells:
        for seed in range(seeds):
            selected=[r for r in rows if r['condition_id']==cell['condition_id'] and r['seed']==seed]
            if len(selected)!=3 or {r['rotation'] for r in selected}!={0,1,2}:raise RuntimeError('incomplete seed rotations')
            values={}
            for metric in metrics:
                data=[r['metrics'].get(metric) for r in selected]
                values[metric]=mean(data) if all(_numeric(x) for x in data) else None
            blocks.append(dict(condition_id=cell['condition_id'],seed=seed,metrics=values))
    index={(b['condition_id'],b['seed']):b['metrics'] for b in blocks}
    contrasts=[]
    for cell in cells:
        if cell['arm']=='neutral':continue
        for metric in metrics:
            if metric.startswith('descriptive_'):continue
            differences=[]
            for seed in range(seeds):
                a=index[(cell['condition_id'],seed)].get(metric)
                b=index[(cell['environment']+'/'+cell['baseline'],seed)].get(metric)
                differences.append(a-b if _numeric(a) and _numeric(b) else None)
            contrasts.append(dict(condition_id=cell['condition_id'],baseline=cell['environment']+'/'+cell['baseline'],
                metric=metric,primary=metric in PRIMARY_METRICS,**paired_statistics(differences,seeds)))
    levels=[]
    for cell in cells:
        selected=[b for b in blocks if b['condition_id']==cell['condition_id']]
        levels.append(dict(condition_id=cell['condition_id'],metrics={metric:dict(
            mean=mean([b['metrics'][metric] for b in selected]) if all(_numeric(b['metrics'][metric]) for b in selected) else None,
            missing_seed_blocks=sum(not _numeric(b['metrics'][metric]) for b in selected)) for metric in metrics}))
    # Secondary exposure-conditioned averages: paired rotation differences inside seed.
    # These are explicitly not all-assignment estimands and retain exposure denominators.
    exposure=[]
    rawindex={(r['condition_id'],r['seed'],r['rotation']):r for r in rows}
    for cell in cells:
        if cell['arm']=='neutral' or cell['panel']=='resources':continue
        for metric in PRIMARY_METRICS:
            seedvalues=[];counts=[]
            for seed in range(seeds):
                diffs=[]
                for rotation in range(3):
                    a=rawindex[(cell['condition_id'],seed,rotation)]
                    b=rawindex[(cell['environment']+'/'+cell['baseline'],seed,rotation)]
                    x,y=a['metrics'].get(metric),b['metrics'].get(metric)
                    if a['introduction_status']=='introduced' and _numeric(x) and _numeric(y):diffs.append(x-y)
                counts.append(len(diffs));seedvalues.append(mean(diffs) if diffs else None)
            exposure.append(dict(condition_id=cell['condition_id'],metric=metric,
                eligible_rotations_per_seed=counts,**paired_statistics(seedvalues,seeds)))
    role_contrasts=[]
    if cells[0]['panel']=='roles':
        for cell in cells:
            if cell['arm']=='neutral':continue
            for role in (0,1):
                for metric in PRIMARY_METRICS:
                    values=[];counts=[]
                    for seed in range(seeds):
                        diffs=[]
                        for rotation in range(3):
                            a=rawindex[(cell['condition_id'],seed,rotation)]
                            b=rawindex[(cell['environment']+'/'+cell['baseline'],seed,rotation)]
                            x,y=a['metrics'].get(metric),b['metrics'].get(metric)
                            if a['focal_reproductive_role']==role and a['introduction_status']=='introduced' and _numeric(x) and _numeric(y):diffs.append(x-y)
                        counts.append(len(diffs));values.append(mean(diffs) if diffs else None)
                    role_contrasts.append(dict(condition_id=cell['condition_id'],role=role,metric=metric,
                        eligible_rotations_per_seed=counts,**paired_statistics(values,seeds)))
    return dict(seed_blocks=blocks,condition_means=levels,paired_comparisons=contrasts,
        role_conditioned_comparisons=role_contrasts,
        exposure_conditioned_comparisons=exposure,
        analysis_unit='independent seed; rotations averaged within seed, null if any rotation undefined',
        exposure_conditioned_limit='secondary means over viable paired rotations only, with exposure counts; not all-site effect')


def run_panel(panel,seeds,burn_in=BURN_IN,follow_up=FOLLOW_UP,workers=1,output_path=None,progress=None):
    for value in (seeds,burn_in,follow_up,workers):
        if type(value) is not int or value<1:raise ValueError('positive integer run dimensions required')
    cells=design(panel);provenance=source_provenance()
    jobs=[(cell,seed,rotation,burn_in,follow_up) for cell in cells for seed in range(seeds) for rotation in range(3)]
    compact=[];full=[] if output_path is None else None
    output=Path(output_path) if output_path is not None else None
    if output: output.parent.mkdir(parents=True,exist_ok=True)
    handle=None
    raw_paths=[]
    pool=ProcessPoolExecutor(max_workers=workers) if workers>1 else None
    try:
        iterator=pool.map(_job,jobs,chunksize=1) if pool else map(_job,jobs)
        for i,row in enumerate(iterator,1):
            if output:
                if (i-1)%RAW_SHARD_WORLDS==0:
                    if handle:handle.close()
                    shard=output.with_name(output.name.removesuffix('.jsonl.gz')+f'_part{len(raw_paths)+1:03d}.jsonl.gz')
                    raw_paths.append(shard)
                    handle=gzip.GzipFile(filename=str(shard),mode='wb',mtime=0)
                handle.write(_canonical(row)+b'\n')
            else:full.append(row)
            compact.append({k:v for k,v in row.items() if k not in ('audit','origin_path','institution_path','marginal_origin_paths','config')})
            if progress:progress(panel,i,len(jobs))
    finally:
        if handle:handle.close()
        if pool:pool.shutdown(wait=True)
    if source_provenance()!=provenance:raise RuntimeError('source changed during panel; invalid batch')
    result=dict(schema=SCHEMA,panel=panel,design=cells,seeds=seeds,rotations=3,burn_in=burn_in,follow_up=follow_up,
        world_runs=len(compact),provenance=provenance,accounting=validate_accounting(compact),
        matching=validate_matching(compact,cells),**summarize(compact,cells,seeds),
        introduction_status_counts=dict(Counter(r['introduction_status'] for r in compact)),
        viability=[dict(condition_id=r['condition_id'],seed=r['seed'],rotation=r['rotation'],
            status=r['introduction_status'],**r['pre_intervention_viability']) for r in compact],
        activation={key:sum(r['metrics'].get(key,0) for r in compact)
            for key in compact[0]['metrics'] if key.startswith('reproductive.')},
        limits=['Hypothetical inherited dispositions, no human genetic or ethnic inference',
            'Finite pilot and nonstationary stocks do not establish evolutionary stability',
            'Kin clusters do not reproduce/fission as biological groups',
            'Institution replacement is a finite 1/3 intervention, not rare mutation',
            'Null contrasts, resident extinction and non-exposure are not evidence of ESS'])
    if output:
        if any(p.stat().st_size>MAX_RAW_SHARD_BYTES for p in raw_paths):raise RuntimeError('predeclared raw shard size cap exceeded')
        result['raw_artifacts']=[dict(filename=p.name,bytes=p.stat().st_size,
            sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in raw_paths]
    else:result['runs']=full
    return result


def freeze_design(output_dir,individual_seeds=8,secondary_seeds=4,burn_in=BURN_IN,follow_up=FOLLOW_UP):
    counts={panel:individual_seeds if panel=='individual' else secondary_seeds for panel in PANELS}
    output=Path(output_dir)/'reproductive_ecology_v010_design.json'
    if output.exists():raise FileExistsError('never silently replace frozen design')
    freeze=dict(schema=SCHEMA,frozen_utc=datetime.now(timezone.utc).isoformat(),
        provenance=source_provenance(),python_version=platform.python_version(),
        designs={panel:design(panel) for panel in PANELS},seeds=counts,
        burn_in=burn_in,follow_up=follow_up,
        total_world_runs=sum(len(design(panel))*counts[panel]*3 for panel in PANELS),
        primary_metrics=PRIMARY_METRICS,
        detailed_audit_subset='seed0,rotation0,eachcondition',
        raw_shard_worlds=RAW_SHARD_WORLDS,max_raw_shard_bytes=MAX_RAW_SHARD_BYTES,
        replay_subset=[dict(panel='individual',condition_id='abundant/rare_high_fertility',seed=individual_seeds-1,rotation=2),
            dict(panel='kin',condition_id='constrained/rare_high_investment',seed=secondary_seeds-1,rotation=2),
            dict(panel='roles',condition_id='abundant/rare_high_pair_capacity',seed=secondary_seeds-1,rotation=2),
            dict(panel='bundles',condition_id='abundant/rare_high_fertility_investment',seed=secondary_seeds-1,rotation=2),
            dict(panel='institutions',condition_id='abundant/neo_monarchy_to_resident_vote',seed=secondary_seeds-1,rotation=2),
            dict(panel='resources',condition_id='scarce/renewable_only',seed=secondary_seeds-1,rotation=2)],
        outcome_based_retuning=False)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(freeze,indent=2,allow_nan=False)+'\n')
    return freeze


def replay_world(raw_path,cell,seed,rotation,burn_in=BURN_IN,follow_up=FOLLOW_UP):
    raw_path=Path(raw_path)
    paths=[raw_path] if raw_path.exists() else sorted(raw_path.parent.glob(raw_path.name.removesuffix('.jsonl.gz')+'_part*.jsonl.gz'))
    old=None
    for path in paths:
        with gzip.open(path,'rt') as handle:
            old=next((row for row in map(json.loads,handle) if row['condition_id']==cell['condition_id'] and row['seed']==seed and row['rotation']==rotation),None)
        if old is not None:break
    if old is None:raise ValueError('replay world absent')
    new=_job((cell,seed,rotation,burn_in,follow_up))
    if json.loads(_canonical(new))!=old:raise RuntimeError('exact replay mismatch')
    return dict(panel=cell['panel'],condition_id=cell['condition_id'],seed=seed,rotation=rotation,
        full_report_sha256=old['full_report_sha256'],exact_match=True)


def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--individual-seeds',type=int,default=8)
    parser.add_argument('--secondary-seeds',type=int,default=4)
    parser.add_argument('--burn-in',type=int,default=BURN_IN)
    parser.add_argument('--follow-up',type=int,default=FOLLOW_UP)
    parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[1]/'examples')
    args=parser.parse_args(argv)
    start=time.monotonic()
    freeze=freeze_design(args.output_dir,args.individual_seeds,args.secondary_seeds,args.burn_in,args.follow_up)
    prefix=args.output_dir/'reproductive_ecology_v010_'
    progresspath=Path(str(prefix)+'progress.jsonl')
    def progress(panel,index,total):
        if index==total or index%24==0:
            record=dict(panel=panel,completed=index,total=total,elapsed_seconds=time.monotonic()-start)
            with progresspath.open('a') as f:f.write(json.dumps(record)+'\n')
            print(json.dumps(record),flush=True)
    artifacts=[]
    for panel in PANELS:
        if source_provenance()!=freeze['provenance']:raise RuntimeError('source changed after freeze')
        raw=Path(str(prefix)+panel+'.jsonl.gz')
        result=run_panel(panel,freeze['seeds'][panel],args.burn_in,args.follow_up,args.workers,raw,progress)
        summarypath=Path(str(prefix)+panel+'_summary.json')
        summarypath.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        artifacts.extend([args.output_dir/r['filename'] for r in result['raw_artifacts']]+[summarypath])
    exactpath=Path(str(prefix)+'exact_games.json')
    exactpath.write_text(json.dumps(exact_game_assays(),indent=2,allow_nan=False)+'\n');artifacts.append(exactpath)
    replays=[]
    for spec in freeze['replay_subset']:
        cell=next(c for c in design(spec['panel']) if c['condition_id']==spec['condition_id'])
        replays.append(replay_world(Path(str(prefix)+spec['panel']+'.jsonl.gz'),cell,spec['seed'],spec['rotation'],args.burn_in,args.follow_up))
    manifest=dict(schema=SCHEMA,provenance=freeze['provenance'],elapsed_seconds=time.monotonic()-start,replays=replays,
        artifacts=[dict(filename=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in artifacts])
    Path(str(prefix)+'artifacts.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(completed=True,elapsed_seconds=time.monotonic()-start,worlds=freeze['total_world_runs'])),flush=True)

if __name__=='__main__':main()
