"""Independent normal-Python v0.7 stress audit; run from the repository root.

PYTHONPATH=. python3 validation/v07_audit_fuzz.py > validation/v07-audit-fuzz.json
"""
import hashlib
import json
from pathlib import Path
from random import Random
from institutional_lab.coevolution import CoevolutionConfig, CoevolutionWorld, LOCI
r=Random(70231)
source_path=Path(__file__).resolve().parents[1] / 'institutional_lab' / 'coevolution.py'
source_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest()
results=[]
for i in range(150):
    wg,wc,we=r.choice(((0,0,0),(1,0,0),(0,1,0),(0,0,1),(.35,.45,.2)))
    c=CoevolutionConfig(environment=r.choice(('abundant','constrained','scarce')),
        horizon=r.choice((12,20,30)),initial_food=r.choice((0,6,20)),
        trait_genetic_weight=wg,trait_cultural_weight=wc,trait_environment_weight=we,
        trait_mutation=r.choice((0,.01,.5,1)),attitude_mutation=r.choice((0,.2,1)),
        attitude_learning=r.choice((0,.1,1)),attitude_learning_rate=r.choice((0,.25,1)),
        signal_linkage=r.choice(('disabled','tight','recombining')),signal_recombination=r.choice((0,.5)),
        signal_help_strength=r.choice((0,.5,1)),hostility_utility_scale=r.choice((0,2,20)),
        ideology_innovation=r.choice((0,.1,1)),exit_probability=r.choice((0,.1,1)),exit_cost=r.choice((0,2)),
        casualty_probability=r.choice((0,.1,1)),institutional_authorization=r.choice((False,True)),
        strategic_enabled=r.choice((False,True)),conflict_enabled=r.choice((False,True)),
        treaty_mode=r.choice(('none','cheap_talk','escrow')),
        verification_scope=r.choice(('badge_claims','all_recipients')))
    w=CoevolutionWorld(2000+i,c)
    for _ in range(c.horizon):
        w.step();w.check()
        report=w.report();l=report['ledger']
        assert l['initial']+l['renewable_input']==l['remaining']+sum(l['outflows'].values())
        births=[e for e in w.trait_events if e['event']=='trait_birth']
        deaths=[e for e in w.trait_events if e['event']=='trait_death']
        assert len(births)==sum(s['births'] for s in w.societies)
        assert len(deaths)==len({e['pid'] for e in deaths})==sum(s['deaths'] for s in w.societies)
        for locus in LOCI:
            initial=sum(g[locus] for g in w.initial_genomes.values())
            inherited=sum(e['inherited'][locus] for e in births)
            mutation=sum(e['genome'][locus]-e['inherited'][locus] for e in births)
            died=sum(e['genome'][locus] for e in deaths)
            assert initial+inherited+mutation-died==sum(w.genomes[p.pid][locus] for p in w.living())
    results.append(dict(seed=w.seed,environment=c.environment,horizon=c.horizon,
        final_population=len(w.living()),births=len(births),deaths=len(deaths),
        balance=report['ledger']['balance'],config=report['config']))
if hashlib.sha256(source_path.read_bytes()).hexdigest()!=source_sha256:
    raise RuntimeError('coevolution source changed during audit; rerun')
print(json.dumps(dict(status='passed',source_sha256=source_sha256,worlds=len(results),ticks=sum(r['horizon'] for r in results),
    exact_resource_balances=True,independent_trait_event_reconstruction=True,runs=results),sort_keys=True,indent=2))
