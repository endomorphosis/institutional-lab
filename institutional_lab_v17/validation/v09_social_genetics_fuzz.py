"""Deterministic, independent v0.9 invariant stress test (not efficacy evidence).

Run from the repository root:
  python validation/v09_social_genetics_fuzz.py

Only compact case metadata and invariant results are retained. The seed,
configuration overrides, source hashes and this runner reproduce each case.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from random import Random
import sys
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from institutional_lab.social_genetics import (  # noqa: E402
    SOCIAL_LOCI, SocialGeneticsConfig, SocialGeneticsWorld,
)


def sources():
    names = [f'institutional_lab/{name}.py' for name in
        ('social_genetics', 'resistance', 'coevolution', 'strategic', 'conflict', 'multilevel')]
    names.append('validation/v09_social_genetics_fuzz.py')
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names}


def case_overrides(rng, horizon):
    return dict(environment=rng.choice(('abundant', 'constrained', 'scarce')), horizon=horizon,
        social_expression=rng.choice(('off', 'individual', 'state', 'both')),
        social_assortment=rng.choice(('marker', 'tag', 'kin')),
        social_linkage=rng.choice(('linked', 'unlinked')),
        social_recombination=rng.choice((0., .02, .5)),
        social_recognition_error=rng.choice((0., .05, .5, 1.)),
        social_mutation=rng.choice((0., .2, 1.)), social_genetic_weight=rng.choice((0., 1.)),
        social_help_strength=rng.choice((0., .5, 1.)),
        social_exploitation_strength=rng.choice((0., 2., 100.)),
        social_resistance_strength=rng.choice((0., 8., 100.)),
        social_state_transfer=rng.choice((1, 2, 10)), social_state_cost=rng.choice((1, 3)),
        social_defense_cost=rng.choice((1, 5)), social_defense_units=rng.choice((1, 10)),
        initial_food=rng.choice((0, 6, 20)), casualty_probability=rng.choice((0., .1, 1.)),
        coevolution_enabled=rng.choice((True, False)), resistance_enabled=rng.choice((True, False)),
        strategic_enabled=rng.choice((True, False)), conflict_enabled=rng.choice((True, False)))


def assert_invariants(world):
    """Recompute rather than accepting the engine's pass/fail alone."""
    world.check()
    if world.inventory() + sum(world.outflows.values()) != world.initial_inventory + world.growth_total:
        raise AssertionError('physical resource identity')
    if len(world.living()) != sum(s['initial_population'] + s['births'] - s['deaths'] for s in world.societies):
        raise AssertionError('demographic identity')
    births = [e for e in world.social_trait_events if e['event'] == 'social_trait_birth']
    deaths = [e for e in world.social_trait_events if e['event'] == 'social_trait_death']
    if len(births) != len({e['pid'] for e in births}) or len(deaths) != len({e['pid'] for e in deaths}):
        raise AssertionError('duplicate birth or death event')
    for locus in SOCIAL_LOCI:
        ledger = world.social_trait_ledger[locus]
        ones = (world.initial_social_trait_counts[locus]['1'] + ledger['birth_inherited_1']
            + ledger['mutation_0_to_1'] - ledger['mutation_1_to_0'] - ledger['deaths_1']
            + ledger['intervention_0_to_1'] - ledger['intervention_1_to_0'])
        if ones != sum(world.social_genomes[p.pid][locus] for p in world.living()):
            raise AssertionError('allele identity: ' + locus)
        if ledger['birth_inherited_1'] != sum(e['inherited'][locus] for e in births):
            raise AssertionError('birth event reconstruction: ' + locus)
        if ledger['deaths_1'] != sum(e['genome'][locus] for e in deaths):
            raise AssertionError('death event reconstruction: ' + locus)
    for loan in world.credits:
        if loan['principal'] != loan['outstanding'] + loan['repaid'] + loan['written_off']:
            raise AssertionError('credit principal identity')
    if [sum(s['holdings'].values()) for s in world.societies] != world.initial_share_totals:
        raise AssertionError('ownership share identity')
    for row in world.social_selection_decomposition[-len(SOCIAL_LOCI):]:
        if row['residual'] is not None and abs(row['residual']) > 1e-10:
            raise AssertionError('Price residual')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worlds', type=int, default=60)
    parser.add_argument('--horizon', type=int, default=20)
    parser.add_argument('--seed', type=int, default=90210)
    parser.add_argument('--output', type=Path, default=ROOT / 'validation/v09_social_genetics_fuzz.json')
    args = parser.parse_args()
    if args.worlds < 1 or args.horizon < 1 or args.seed < 0:
        parser.error('worlds/horizon must be positive and seed nonnegative')
    rng = Random(args.seed)
    before = sources()
    report = dict(schema='institutional-lab/social-genetics-independent-fuzz/v1',
        purpose='Implementation invariants, not ecological efficacy or a regime ranking',
        generator_seed=args.seed, world_seed_base=5000, planned_worlds=args.worlds,
        ticks_per_world=args.horizon, source_sha256_before=before, cases=[], failures=[])
    for index in range(args.worlds):
        overrides = case_overrides(rng, args.horizon)
        row = dict(index=index, world_seed=5000 + index, overrides=overrides, completed_ticks=0)
        world = None
        try:
            world = SocialGeneticsWorld(row['world_seed'], SocialGeneticsConfig(**overrides))
            for _ in range(args.horizon):
                world.step()
                assert_invariants(world)
                row['completed_ticks'] += 1
            row.update(status='passed', births=world.social_metrics['births'],
                deaths=world.social_metrics['deaths'], final_population=len(world.living()),
                physical_balance=world.initial_inventory + world.growth_total - world.inventory() - sum(world.outflows.values()),
                maximum_absolute_price_residual=max((abs(e['residual']) for e in world.social_selection_decomposition
                    if e['residual'] is not None), default=0.),
                social_event_counts=dict(Counter(e['event'] for e in world.social_events)))
        except Exception as error:
            row.update(status='failed', error=repr(error), tick=getattr(world, 'tick', None),
                       traceback=traceback.format_exc())
            report['failures'].append(index)
        report['cases'].append(row)
    after = sources()
    report.update(source_sha256_after=after, source_unchanged=before == after,
        completed_worlds=sum(c['status'] == 'passed' for c in report['cases']),
        completed_ticks=sum(c['completed_ticks'] for c in report['cases']),
        births=sum(c.get('births', 0) for c in report['cases']),
        deaths=sum(c.get('deaths', 0) for c in report['cases']))
    report['passed'] = not report['failures'] and report['source_unchanged']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({key: report[key] for key in
        ('passed', 'completed_worlds', 'completed_ticks', 'births', 'deaths', 'source_unchanged', 'failures')}))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
