"""Fixed novel seed-zero manifest, no historical study imports."""
import argparse
import gzip
import hashlib
from dataclasses import asdict
import json
from pathlib import Path
import traceback
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from .scenarios import BASE, CASES
from .audit import activation, digest, events, json_safe, numerical_audit, snapshot


def build_case(case):
    settings = dict(BASE, private_tax_per_adult=1, distribution_cash_limit=8)
    settings.update(case.overrides)
    if case.name == 'ablate_migration': settings['exit_enabled'] = False
    initial = {'gene': 1, 'culture': 'C'} if case.name == 'ablate_private' else None
    if case.name == 'ablate_private': settings['private_tax_per_adult'] = 0
    return IntegratedSocietyWorld(seed=0, config=IntegratedConfig(**settings), initial_override=initial)


def witnesses(world, history):
    def rows(stream, name):
        return [e for e in getattr(world, stream, ()) if e.get('event') == name]
    births = rows('reproductive_events', 'birth')
    inherited = [set(e['pid'] for e in rows(stream, name)) for stream, name in (
        ('trait_events','trait_birth'), ('social_trait_events','social_trait_birth'),
        ('reproductive_trait_events','reproductive_birth'))]
    dividends = rows('mechanism_events','cash_dividend')
    residence = {int(pid): p['group'] for pid,p in history[0]['opening_people'].items()} if history else {}
    cross = False
    for tick in range(1, world.tick + 1):
        for e in dividends:
            if e['tick'] == tick and residence.get(e['pid'],e['group']) != e['group']: cross = True
        for e in rows('mechanism_events','migration_committed'):
            if e['tick'] == tick:
                for pid in e['household']: residence[pid] = e['destination']
    return dict(
        private_harvest=any(h['private_harvesters'] for h in history),
        cooperative_harvest=any(h['cooperative_harvesters'] for h in history),
        tax=any(e['cause']=='explicit_private_tax' and e['amount']>0 for e in world.adapter_ledger.events),
        dividend=any(e['amount']>0 for e in dividends),
        industry=bool(rows('circular_events','plan_committed')),
        raid=bool(rows('conflict_events','raid')), theft=bool(rows('conflict_events','theft')),
        conflict_exclusion=any(h['displaced'] for h in history),
        extraction=any(e.get('plan',{}).get('total',0)>0 for e in rows('resistance_events','extraction')),
        participation=any(e.get('joined') for e in rows('resistance_events','participation')),
        coalition=bool(rows('resistance_events','coalition_contest')),
        turnover=any(e.get('installed') and e.get('old_controller')!=e.get('controller') for e in rows('resistance_events','replacement')),
        repression=world.outflows.get('political_repression',0)>0,
        plural_bond=any(h['degree_two'] for h in history), birth=bool(births),
        endowment=any(e.get('endowment',0)>0 for e in births),
        all_trait_births=bool(births) and all(e['pid'] in set.intersection(*inherited) for e in births),
        migration=bool(rows('mechanism_events','migration_committed')), cross_site_dividend=cross,
        claim_succession=any(e.get('beneficiary') is not None for e in rows('mechanism_events','claim_succession')),
        successor_dividend=any(s.get('beneficiary') is not None and any(
            d['group']==s['group'] and d['slot_id']==s['slot_id'] and d['pid']==s['beneficiary']
            and d['tick']>=s['tick'] for d in dividends)
            for s in rows('mechanism_events','claim_succession')),
        aid=any(e.get('food',0)>0 for e in rows('conflict_events','aid')),
        spoof=any(e.get('spoofed') for e in rows('conflict_events','badge')),
        verification=bool(rows('conflict_events','verification')),
        social_state_authorization=any(e.get('authorized') for e in rows('social_events','state_decision')))


def run_case(case):
    record = dict(name=case.name, purpose=case.purpose, seed=0, ticks_requested=case.ticks,
        required_witnesses=list(case.required), classification='engineering diagnostic; not empirical replicate or ESS',
        scripted_actions=[], status='error')
    try:
        world = build_case(case)
        opening=snapshot(world)
        record.update(config=asdict(world.config), opening=opening, opening_hash=digest(opening))
        history=[]
        for _ in range(case.ticks):
            world.step()
            audit=numerical_audit(world)
            current=[e for e in world.reproductive_events if e['event']=='harvest' and e['tick']==world.tick and e['amount']>0]
            audit.update(tick=world.tick, private_harvesters=[e['pid'] for e in current if not world.people[e['pid']].last_cooperated],
                cooperative_harvesters=[e['pid'] for e in current if world.people[e['pid']].last_cooperated],
                displaced=sorted(world._displaced),
                degree_two=[p.pid for p in world.living() if sum(p.pid in pair for pair in world.pairs)==2])
            if not history: audit['opening_people']=opening['people']
            history.append(audit)
        found=witnesses(world,history)
        missing=[name for name in case.required if not found[name]]
        json.dumps(json_safe(world.report()),allow_nan=False)
        record.update(status='blocked' if missing else 'passed', missing_witnesses=missing,
            witnessed=found, history=history, activation=activation(world),
            final=snapshot(world), final_hash=digest(snapshot(world)), events=events(world),
            adapter_journal=world.adapter_ledger.report(), phase_events=world.phase_events,
            observation_semantics='phase-net stock differences and actual observed meals, NOT causal receipts')
    except Exception as exc:
        record.update(error=repr(exc), traceback=traceback.format_exc())
    return json_safe(record)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    before_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('institutional_lab').glob('*.py'))}
    results=[run_case(case) for case in CASES]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    code_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
        sorted(Path('institutional_lab').glob('*.py'))}
    source_stable=before_hashes==code_hashes
    full=dict(schema='integrated-development/v1',source_stable_during_run=source_stable,code_sha256=code_hashes,results=results)
    detail_path=args.output.with_suffix('.full.json.gz')
    detail_path.write_bytes(gzip.compress(json.dumps(full,separators=(',',':'),allow_nan=False).encode(),mtime=0))
    summaries=[{k:v for k,v in r.items() if k not in ('events','opening','final','adapter_journal')} for r in results]
    args.output.write_text(json.dumps(dict(schema='integrated-development/v1',source_stable_during_run=source_stable,code_sha256=code_hashes,detail_file=detail_path.name,
        results=summaries),indent=2,allow_nan=False)+'\n')
    for r in results: print(r['name'],r['status'],r.get('missing_witnesses',r.get('error','')))
    if not source_stable: print('SOURCE_CHANGED_DURING_RUN: repeat after implementation is stable')
    return int(not source_stable or any(r['status']!='passed' for r in results))

if __name__=='__main__': raise SystemExit(main())
