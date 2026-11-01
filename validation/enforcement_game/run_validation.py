"""Reproduce exact synthetic results; never calibrates or changes fixed inputs.
Run from repo root: python -m validation.enforcement_game.run_validation
"""
import hashlib
import json
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

from institutional_lab.enforcement_game import (
    EnforcementGame, enumerate_pure_nash, executor_best_responses, profiles,
    profile_outcome, solve_subgame_perfect, terminal_outcome,
)

ROOT = Path(__file__).resolve().parent
INPUT_SHA256 = '0ae1c1ef6ec9c9250d44d64a309cf61b59dfc3b3c68bcde4dfcf7fc57670a4c7'


def exact_json(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value).__name__)


def build_report():
    raw = (ROOT / 'frozen_inputs.json').read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != INPUT_SHA256:
        raise ValueError('Frozen input hash changed: explicit protocol revision required')
    data = json.loads(raw)
    report = {'schema': data['schema'], 'input_sha256': digest,
              'solution_scope': 'all feasible PURE strategy profiles; mixed equilibria not enumerated',
              'evidence_status': 'constructed synthetic structural examples, not calibrated empirical evidence',
              'stability_labels': {'normal_form': 'pure Nash for full listed action set',
                                   'sequential': 'pure SPE for full listed action set',
                                   'mixed_strategies': 'not enumerated',
                                   'full_society_equilibrium': 'not established',
                                   'evolutionary_stability': 'ESS not assessed: fitness, transmission and mutation absent',
                                   'preferences': 'unmeasured primitives; norms evolution or stability not established'},
              'cases': {}}
    for name, overrides in data['cases'].items():
        game = EnforcementGame(**(data['base'] | overrides))
        nash, spe = enumerate_pure_nash(game), solve_subgame_perfect(game)
        report['cases'][name] = {
            'parameters': asdict(game),
            'feasible_profile_count': len(profiles(game)),
            'executor_best_responses': {h: executor_best_responses(game, h) for h in ('comply', 'harm')},
            'nash': [asdict(p) for p in nash], 'spe': [asdict(p) for p in spe],
            'spe_outcomes': [asdict(profile_outcome(game, p)) for p in spe],
            'all_profile_outcomes': [{'profile': asdict(p), 'outcome': asdict(profile_outcome(game,p))} for p in profiles(game)],
            'spe_subset_nash': set(spe) <= set(nash),
        }
    return report


if __name__ == '__main__':
    target = ROOT / 'results.json'
    target.write_text(json.dumps(build_report(), indent=2, default=exact_json) + '\n')
    print(target)
