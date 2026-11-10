"""Reproduce synthetic repeated-policy plans with explicit reset-game assumptions."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.policy_repeated_game import solve_repeated_policy_game
from validation.bilateral_policy_competition.run_checks import evaluate as pure_examples


def evaluate():
    scenarios = {}
    for name, continuation in pure_examples()['scenarios'].items():
        payoffs = {p: tuple(Fraction(x) for x in row['owner_payoffs'])
                   for p, row in continuation['outcomes'].items()}
        scenarios[name] = dict(
            continuation_input_sha256=continuation['input_sha256'],
            repeated_game=solve_repeated_policy_game(payoffs))
    controls = {
        'prisoners_dilemma': dict(RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1)),
        'tempting_punishment': dict(RR=(2,2), RX=(0,1), XR=(1,0), XX=(4,4)),
        'heterogeneous_patience_only': dict(RR=(3,2), RX=(0,1), XR=(5,0), XX=(2,4)),
        'matching_pennies': dict(RR=(1,-1), RX=(-1,1), XR=(-1,1), XX=(1,-1)),
    }
    return dict(schema='institutional-lab/repeated-policy-plan-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        bilateral_scenarios=scenarios,
        algebraic_controls={name: solve_repeated_policy_game(p) for name, p in controls.items()},
        empirical_data_used=False, preferences_estimated=False,
        equilibrium_selected=False, causal_institutional_ranking_established=False,
        whole_society_validated=False,
        limitations=[
            'Bilateral examples reuse the same one-period inputs, reset exogenously between periods. They do not simulate carried-over resident location, resources or financial stocks.',
            'Abstract payoff controls are not observed or calibrated jurisdictions. Conditional repeated-game incentives are not new empirical evidence.',
            'Every target and pure Nash punishment pair is retained, including infeasible plans. These do not exhaust subgame-perfect equilibria.',
            'Public perfect monitoring, fixed owners, geometric patience and credible permanent reversion are assumptions; no discount factor or plan is selected.',
            'Content hashes identify normalized inputs, not authentication, preregistration or executable identity. No new Lean theorem or causal regime ranking is established.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    root = Path(__file__).resolve().parents[2]
    for protected in (root/'empirical', root/'history'):
        if output == protected or protected in output.parents:
            parser.error('output must be outside empirical input and historical trees')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        result = evaluate()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('x') as stream:
            stream.write(json.dumps(result, indent=2, allow_nan=False)+'\n')
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
