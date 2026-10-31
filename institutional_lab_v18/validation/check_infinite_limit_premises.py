"""Portable configuration/source-binding audit, not a stochastic-refinement proof.
From any cwd: python /path/to/validation/check_infinite_limit_premises.py [--write]
--write refreshes the exact-bound artifact; default verifies its current identity.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from decimal import Decimal, localcontext
from fractions import Fraction
import argparse
import hashlib
import json
from dataclasses import asdict
from institutional_lab import recruitment_experiments as historical
from institutional_lab import full_stress_experiments as integrated
from institutional_lab.recruitment_ecology import RecruitmentWorld
from institutional_lab.multilevel import REGIMES


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def audit():
    studies = {}
    for name, module, expected in [('historical_recruitment', historical, 48), ('integrated_full_stress', integrated, 54)]:
        cells = module.design()
        assert len(cells) == expected, (name, len(cells))
        records = []
        for cell in cells:
            c = module.config(cell)
            assert (c.groups_per_society, c.group_capacity, c.maximum_age, c.partnership_limit) == (2, 24, 24, 2)
            assert c.reproductive_enabled
            assert max(c.fertility_probability_low, c.fertility_probability_high) < Fraction(2, 3)
            assert c.reproductive_roles in ('symmetric', 'complementary')
            records.append(dict(cell=cell, effective_config=asdict(c)))
        studies[name] = dict(cells_checked=len(cells), seeds=list(module.SEEDS), design_config_sha256=digest(records),
            roles=sorted({r['effective_config']['reproductive_roles'] for r in records}),
            exit_probabilities=sorted({r['effective_config']['exit_probability'] for r in records}),
            reproductive_mutations=sorted({r['effective_config']['reproductive_mutation'] for r in records}))
    mro = [cls.__name__ for cls in RecruitmentWorld.__mro__]
    assert '_ReproductiveKernel' in mro
    exponent = 144 * 24
    denominator = 3 ** exponent
    assert len(str(denominator)) == 1649
    with localcontext() as ctx:
        ctx.prec = 60
        logq = -Decimal(exponent) * Decimal(3).log10()
        logexpect = Decimal(24).log10() - logq
    modules = ['recruitment_ecology', 'recruitment_experiments', 'full_stress_experiments',
        'reproductive_ecology', 'multilevel', 'viability_baselines', 'viable_invasion_experiments',
        'social_genetics', 'resistance', 'coevolution', 'strategic', 'conflict']
    names = ['institutional_lab/' + n + '.py' for n in modules]
    names += ['validation/check_infinite_limit_premises.py', 'docs/INFINITE_HORIZON_ANALYSIS.md']
    return dict(schema='institutional-lab/infinite-limit-audit/v13',
        scope='ideal conditionally fresh uniform RNG; unchanged closed demographic transition rules',
        probabilistic_bridge='Human mathematical/source audit; not inferred from finite tests or proved for every PRNG seed',
        studies=studies, population_cap=144, block_ticks=24, max_pair_fertility_draws_per_tick=144,
        conservative_failure_probability='1/3', extinction_block_probability_lower_bound='1/3^3456',
        extinction_block_probability_denominator=str(denominator), denominator_digits=len(str(denominator)),
        log10_probability_lower_bound=str(logq), expected_extinction_time_upper_bound='24*3^3456',
        log10_expected_extinction_time_upper_bound=str(logexpect), mro=mro,
        source_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in names})


def exercise_no_birth_block():
    # Forced fertility failure is a deterministic mechanism test, NOT sampling
    # or a proof that a seeded PRNG will ever realize this event.
    for cell in integrated.design():
        rotation = cell['rotation']
        world = RecruitmentWorld(13000, integrated.config(cell), regimes=REGIMES[rotation:] + REGIMES[:rotation])
        world.reproductive_rng.random = lambda: .999999
        for _ in range(24):
            world.step()
        assert not world.living(), cell
        assert sum(society['births'] for society in world.societies) == 0, cell
        world.step()
        assert not world.living(), cell
    print('PASS: forced fertility failure, all 54 integrated configs: no births, empty by tick24 and at tick25 (mechanism test only).')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--exercise', action='store_true', help='Also run deterministic forced-fertility-failure mechanism checks')
    args = parser.parse_args()
    result = audit()
    target = ROOT / 'validation' / 'infinite_limit_bounds.json'
    if args.write:
        target.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    else:
        assert json.loads(target.read_text()) == result, 'Audit artifact stale: inspect changes before --write'
    if args.exercise:
        exercise_no_birth_block()
    print('PASS: historical 48 + integrated 54 effective configs; M=144, L=24, fertility<2/3; q=1/3^3456 (ideal RNG only).')


if __name__ == '__main__':
    main()
