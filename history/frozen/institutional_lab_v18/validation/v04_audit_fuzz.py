"""Independent v0.4 resource/allele audit; run from project root."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from collections import Counter
from institutional_lab.multilevel import StressConfig, StressWorld, ECOLOGIES

def audit():
    totals=Counter()
    for env in ECOLOGIES:
        for seed in range(10):
            for expression in (0.,1.):
                for mutation in (0.,1.):
                    config=StressConfig(environment=env,horizon=30,
                        genetic_strength=expression,genetic_mutation=mutation,
                        accountability=(0.,.5,1.)[seed%3],exit_probability=.5,
                        institutional_learning=1.)
                    world=StressWorld(seed,config)
                    shares=[sum(s['holdings'].values()) for s in world.societies]
                    for _ in range(config.horizon):
                        world.step();world.check()
                        assert shares==[sum(s['holdings'].values()) for s in world.societies]
                        assert all(world.groups[p.group]['society']==p.society for p in world.people.values())
                        assert all(p.nutrition==0 for p in world.living() if p.age==0)
                    result=world.report();ledger=result['ledger']
                    assert ledger['initial']+ledger['renewable_input']==ledger['remaining']+sum(ledger['outflows'].values())
                    totals['runs']+=1;totals['ticks']+=config.horizon
                    totals.update(ledger['outflows'])
                    totals['diversion_attempts']+=sum(s['diversion_attempts'] for s in result['societies'])
                    totals['detected_diversion']+=sum(s['detected_diversion'] for s in result['societies'])
                    totals['biomass_limited_actions']+=sum(s['biomass_limited_actions'] for s in result['societies'])
    for channel in ('maintenance','effort','monitoring','reproduction','migration','institutional_adoption','diversion_attempts','detected_diversion','biomass_limited_actions'):
        assert totals[channel]>0,channel
    return dict(totals)

if __name__=='__main__':
    print(audit())
