"""Bounded independent accounting stress audit; not empirical validation."""
from collections import Counter
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from institutional_lab.strategic import StrategicConfig, StrategicWorld


def source_hash():
    paths = ('institutional_lab/strategic.py', 'institutional_lab/conflict.py',
             'institutional_lab/multilevel.py', 'validation/v06_audit_fuzz.py')
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            for path in paths}


def main():
    before = source_hash()
    variants = (
        ('reference', {}, None),
        ('productive_peace', dict(raids_enabled=False, interpersonal_enabled=False,
            defense_investment=0, treaty_mode='none', credit_enabled=False,
            genetic_strength=0., defection_temptation=5), {'culture': 'D'}),
        ('war_and_breach', dict(institutional_authorization=False,
            opportunity_cost_weight=0., uncertainty_aversion=0., initial_food=30,
            casualty_probability=.6, raid_cost=0, treaty_negotiation_cost=0,
            treaty_bond=1, ideology_raid_values=(10.,) * 4,
            ideology_promise_costs=(0.,) * 4), None),
        ('unaffordable', dict(initial_food=0, defense_investment=100,
            treaty_bond=100, treaty_negotiation_cost=100, verification_cost=100,
            badge_cost=100, raid_cost=100), None),
        ('costless_commitments', dict(treaty_bond=0, treaty_negotiation_cost=0,
            treaty_duration=1, credit_duration=1, credit_amount=5,
            ideology_solidarity=(1.,) * 4, intelligence_noise=1.,
            policy_cultural_learning=1.), None),
    )
    outcomes, totals = [], Counter()
    for environment in ('abundant', 'constrained', 'scarce'):
        for name, options, initial in variants:
            for seed in range(8):
                config = StrategicConfig(environment=environment, horizon=45, **options)
                world = StrategicWorld(seed, config, initial_override=initial)
                for _ in range(config.horizon):
                    world.step()
                    world.check()
                report = world.report()
                ledger = report['ledger']
                if ledger['balance'] or ledger['initial'] + ledger['renewable_input'] != (
                        ledger['remaining'] + sum(ledger['outflows'].values())):
                    raise RuntimeError('independent physical identity failed')
                for loan in world.credits:
                    if loan['principal'] != loan['repaid'] + loan['written_off'] + loan['outstanding']:
                        raise RuntimeError('per-loan claim identity failed')
                for metric in ('raids', 'combat_deaths'):
                    totals[metric] += report['conflict_metrics'][metric]
                for metric in ('treaties_signed', 'treaty_breaches', 'treaty_expirations',
                               'credit_issued', 'credit_repaid', 'credit_defaulted'):
                    totals[metric] += report['strategic_metrics'][metric]
                outcomes.append(dict(environment=environment, profile=name, seed=seed,
                    final_population=report['final_population'], config=asdict(config)))
    if source_hash() != before:
        raise RuntimeError('sources changed during audit; rerun against final source')
    print(json.dumps(dict(status='passed', worlds=len(outcomes),
        checked_ticks=sum(row['config']['horizon'] for row in outcomes),
        source_sha256=before, activation_totals=dict(totals),
        boundary='Accounting/edge cases only; no empirical or equilibrium inference',
        runs=outcomes), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
