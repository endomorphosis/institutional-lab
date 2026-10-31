"""Actual bounded transitions; candidate worlds never call policy planning."""
import gzip,json,traceback
from dataclasses import replace
from pathlib import Path
from . import design,ledgers,scoring
from .state import clone_world,planning_seeds,typed,digest,state_hash,global_state,require,write_json,checked_report,RNG_FIELDS
from institutional_lab.circular_recruitment import exact_json


def physical_hash(w):
    from .state import RNG_FIELDS
    return digest(typed({k:v for k,v in w.__dict__.items() if k not in RNG_FIELDS and k not in ('mechanism_config','mechanism_actions')}))


def configure(snapshot,condition,seeds=None):
    require(condition in design.CONDITIONS,'unfrozen condition')
    before=physical_hash(snapshot)
    world=clone_world(snapshot,seeds)
    world.mechanism_config=replace(world.mechanism_config,**design.CONDITIONS[condition])
    world.set_actions([dict(rebate=0,divert=False) for _ in range(3)])
    require(physical_hash(world)==before,'case changed physical/person/history state')
    return world


def action_vector(site,rebate,divert):
    require(type(site) is int and site in range(3),'focal site')
    actions=[dict(rebate=0,divert=False) for _ in range(3)]
    actions[site]=dict(rebate=rebate,divert=divert)
    return actions


def joint_actions(permutation,decisions):
    require(tuple(permutation) in design.PERMUTATIONS,'unfrozen permutation')
    actions=[]
    for site,objective in enumerate(permutation):
        selected=decisions[site]['selected'][objective]
        actions.append(dict(rebate=selected['choice'],divert=selected['divert']))
    return actions


def trajectory(world,actors,horizon,initial_actions,destination,metadata):
    destination=Path(destination);require(not destination.exists(),'attempt exists; never overwrite')
    destination.mkdir(parents=True)
    write_json(destination/'attempt.json',dict(status='started',**metadata,horizon=horizon))
    initial_tick=world.tick;global_hash=digest(global_state());initial_hash=None
    try:
        world.set_actions(initial_actions);initial_hash=state_hash(world)
        require(metadata.get('initial_actions',initial_actions)==initial_actions,'joint action metadata mismatch')
        write_json(destination/'initialization.json',dict(metadata,initial_tick=initial_tick,initial_state_hash=initial_hash,physical_hash=physical_hash(world),globals_hash=global_hash,
            mechanism_config=typed(world.mechanism_config),initial_actions=initial_actions,actors=actors,initial_rng_hashes={name:digest(typed(getattr(world,name))) for name in RNG_FIELDS}))
        with gzip.open(destination/'ticks.jsonl.gz','wt') as out:
            for offset in range(horizon):
                actions=[dict(rebate=a['rebate'],divert=a['divert'] if offset==0 else False) for a in initial_actions]
                world.set_actions(actions);before=ledgers.capture(world);world.step();world.check();row=ledgers.row(world,before)
                require(digest(global_state())==global_hash,'global config mutated by transition')
                row['relative_tick']=offset+1;row['announced_actions']=actions
                out.write(json.dumps(exact_json(row),separators=(',',':'))+'\n');out.flush()
        payoff=scoring.payoff_table(world,actors,horizon)
        payoff['provenance']=metadata
        write_json(destination/'payoffs.json.gz',payoff)
        before_report=state_hash(world);report=checked_report(world);after_report=state_hash(world)
        report_check=dict(before=before_report,after=after_report,globals_before=global_hash,globals_after=digest(global_state()),includes_all_rng=True)
        require(before_report==after_report and report_check['globals_before']==report_check['globals_after'],'report integrity')
        write_json(destination/'report_check.json',report_check)
        write_json(destination/'endpoint_report.json.gz',report)
        write_json(destination/'endpoint_state.json.gz',dict(world=typed(world.__dict__),globals_hash=global_hash,state_hash=state_hash(world)))
        write_json(destination/'completion.json',dict(status='complete',ticks=horizon,initial_tick=initial_tick,final_tick=world.tick,initial_state_hash=initial_hash,final_state_hash=state_hash(world),payoff_hash=digest(exact_json(payoff)),report_check=report_check,metadata=metadata))
        return payoff
    except BaseException:
        write_json(destination/'failure.json',dict(status='quarantined',initial_tick=initial_tick,actual_ticks=world.tick-initial_tick,initial_state_hash=initial_hash,traceback=traceback.format_exc()))
        raise


def run_branch(snapshot,context,spec,destination,snapshot_hash,source_hash):
    require(context['seed']==snapshot.seed,'state seed mismatch')
    require(spec['kind'] in ('planning','evaluation'),'unknown branch purpose')
    seeds=planning_seeds(context['seed'],spec['stream']) if spec['kind']=='planning' else None
    world=configure(snapshot,context['condition'],seeds)
    actors=scoring.actors_at_decision(snapshot)
    metadata=dict(context=context,branch=spec,base_snapshot_hash=snapshot_hash,base_physical_hash=physical_hash(snapshot),source_hash=source_hash,
        actors_hash=digest(exact_json(actors)),planning_seeds=seeds,continuation='fixed rebate; honest executive after first transitioned tick')
    metadata['cache_key']=digest(dict(source_hash=source_hash,snapshot=snapshot_hash,context=context,branch=spec,streams=seeds))
    return trajectory(world,actors,spec['horizon'],action_vector(context['site'],spec['rebate'],spec['divert']),destination,metadata)


def run_joint(snapshot,cell,decisions,destination,snapshot_hash,source_hash,commitment_hash):
    require(cell['seed']==snapshot.seed,'joint state seed mismatch')
    actions=joint_actions(cell['permutation'],decisions)
    world=configure(snapshot,cell['condition'])
    actors=scoring.actors_at_decision(snapshot)
    metadata=dict(joint=cell,base_snapshot_hash=snapshot_hash,base_physical_hash=physical_hash(snapshot),source_hash=source_hash,
        actors_hash=digest(exact_json(actors)),planning_commitment_hash=commitment_hash,initial_actions=actions,
        continuation='fixed primary planning rebate; planned first executive response then honest; no replanning')
    return trajectory(world,actors,12,actions,destination,metadata)
