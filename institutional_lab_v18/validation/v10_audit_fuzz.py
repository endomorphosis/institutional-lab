"""Deterministic adversarial configurations; validation, not research replicates."""
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from institutional_lab.reproductive_ecology import ReproductiveWorld,ReproductiveConfig,REPRODUCTIVE_LOCI

def main():
    rng=Random(981671)
    source=Path(__file__).resolve().parents[1]/'institutional_lab/reproductive_ecology.py'
    digest=sha256(source.read_bytes()).hexdigest()
    records=[]
    for i in range(60):
        config=ReproductiveConfig(environment=('abundant','constrained','scarce')[i%3],
            horizon=15,defection_temptation=rng.choice((1,2,5,8)),
            social_genetics_enabled=rng.choice((True,False)),
            coevolution_enabled=rng.choice((True,False)),
            resistance_enabled=rng.choice((True,False)),
            strategic_enabled=rng.choice((True,False)),
            conflict_enabled=rng.choice((True,False)),
            renewable_regrowth_fraction=rng.choice((0.,.05,.2,.8,1.)),
            harvest_reserve_fraction=rng.choice((0.,.1,.25,.9,1.)),
            resource_planning_enabled=rng.choice((True,False)),
            private_capital_enabled=rng.choice((True,False)),
            state_capital_enabled=rng.choice((True,False)),
            state_reserve_enabled=rng.choice((True,False)),
            initial_minerals=rng.choice((0,1,12)),capital_cost_food=rng.choice((0,2,5)),
            bond_maintenance_cost=rng.choice((0,1,3)),
            capital_lifetime=rng.choice((1,4,8)),
            fertility_probability_low=rng.choice((0.,.25,1.)),
            fertility_probability_high=rng.choice((0.,.65,1.)),
            reproductive_mutation=rng.choice((0.,.01,1.)),
            partnership_limit=rng.choice((1,2)),cross_group_mating=rng.choice((True,False)),
            reproductive_roles=rng.choice(('symmetric','complementary')),
            reserve_enforcement_probability=rng.choice((0.,.8,1.)),
            reserve_enforcement_cost=rng.choice((0,1,3)),
            status_threshold=rng.choice((-2,0,2)),
            initial_food=rng.choice((0,6,20)),
            investment_endowment=rng.choice((0,2,5)),
            care_budget_low=rng.choice((0,1,4)),care_budget_high=rng.choice((0,3,6)))
        world=ReproductiveWorld(9000+i,config)
        for tick in range(config.horizon):
            world.step()
            assert world.initial_inventory+world.growth_total==world.inventory()+sum(world.outflows.values())
            assert world.initial_minerals==sum(world.minerals)+len(world.capital)
            assert sum(s['initial_population']+s['births']-s['deaths'] for s in world.societies)==len(world.living())
            assert world.reproductive_metrics['capital_food_cost']==world.outflows['reproductive_capital']
            assert world.reproductive_metrics['bond_food_cost']==world.outflows['reproductive_bonds']
            for locus in REPRODUCTIVE_LOCI:
                counts={a:sum(g[locus]==a for g in world.initial_reproductive_genomes.values()) for a in (0,1)}
                for event in world.reproductive_trait_events:
                    if event['event']=='reproductive_birth':counts[event['genome'][locus]]+=1
                    elif event['event']=='reproductive_death':counts[event['genome'][locus]]-=1
                assert counts=={a:sum(world.reproductive_genomes[p.pid][locus]==a for p in world.living()) for a in (0,1)}
        records.append(dict(seed=9000+i,config=asdict(config),population=len(world.living()),births=world.reproductive_metrics['births'],deaths=world.reproductive_metrics['deaths']))
    assert digest==sha256(source.read_bytes()).hexdigest(),'source changed during audit'
    result=dict(engine_sha256=digest,worlds=len(records),ticks=sum(x['config']['horizon'] for x in records),records=records,passed=True)
    target=Path(__file__).with_suffix('.json');target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}))
if __name__=='__main__':main()
