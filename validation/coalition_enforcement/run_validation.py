"""Deterministic exact synthetic benchmark; inputs frozen before first solve."""
import hashlib
import json
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path
from institutional_lab.coalition_enforcement_game import (
    SecurityActor, CoalitionEnforcementGame, continuation_profiles, continuation_nash,
    terminal_outcome, enumerate_pure_nash, solve_subgame_perfect, profile_outcome,
    profitable_coalition_deviations,
)
ROOT = Path(__file__).resolve().parent
INPUT_SHA256 = '35557c1c55017611a53731743bef4351d6a06d2cdfb7cb7b1e54e5af01799fc4'


def exact_json(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value).__name__)


def load_cases():
    raw = (ROOT/'frozen_inputs.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != INPUT_SHA256:
        raise ValueError('Frozen inputs changed: explicit protocol revision required')
    return {name: CoalitionEnforcementGame(**(params | {'actors': tuple(SecurityActor(**a) for a in params['actors'])}))
            for name, params in json.loads(raw)['cases'].items()}


def build_report():
    report = dict(schema='coalition-enforcement-v1', input_sha256=INPUT_SHA256,
                  evidence_status='Constructed exact synthetic cases; not calibrated historical evidence',
                  solution_scope='All pure complete-plan Nash and SPE; all simultaneous continuation pure Nash',
                  exclusions=['mixed equilibria not enumerated', 'coalition-proof equilibrium not established',
                              'ESS not assessed: no fitness, mutation, or transmission model',
                              'no whole-society equilibrium', 'no cash seizures or pooled funding'],
                  coalition_deviation_criterion='Every coalition member strictly improves under a joint feasible deviation, without side payments; continuation strong-Nash diagnostic only',
                  cases={})
    for name, game in load_cases().items():
        ne = {h: continuation_nash(game,h) for h in ('comply','harm')}
        nash, spe = enumerate_pure_nash(game), solve_subgame_perfect(game)
        report['cases'][name] = dict(parameters=asdict(game), continuation_nash=ne,
            pure_status={h:'found' if ne[h] else 'no_pure_equilibrium' for h in ne},
            continuation_tables={h:[dict(actions=p,outcome=asdict(terminal_outcome(game,h,p)))
                                     for p in continuation_profiles(game)] for h in ne},
            profitable_joint_deviations_at_nash={h:[dict(actions=p,deviations=[asdict(d) for d in profitable_coalition_deviations(game,h,p)]) for p in ne[h]] for h in ne},
            normal_form_nash_count=len(nash), spe_count=len(spe), spe_subset_nash=set(spe)<=set(nash),
            spe=[asdict(p) for p in spe], spe_outcomes=[asdict(profile_outcome(game,p)) for p in spe])
    return report


if __name__ == '__main__':
    path = ROOT/'results.json'
    path.write_text(json.dumps(build_report(),indent=2,default=exact_json)+'\n')
    print(path)
