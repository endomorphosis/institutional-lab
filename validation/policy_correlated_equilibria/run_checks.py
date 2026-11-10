"""Reproduce synthetic private policy-recommendation sets, without selection."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.policy_correlated_equilibria import (
    solve_correlated_policy_game, evaluate_bilateral_correlated_competition)
from validation.bilateral_policy_competition.run_checks import residents


def evaluate():
    scenarios = {}
    configurations = {
        'reciprocal_coordination': {},
        'valuable_incoming_residents': dict(incoming_pv=4),
        'closed_admission': dict(admission_slots=(0, 0)),
        'private_extraction_bias': dict(policy_biases=(4, 4)),
        'fractional_residual_exposure': dict(exposures=(Fraction(1, 2), Fraction(1, 2))),
        'zero_exposure_and_no_private_bias': dict(exposures=(0, 0)),
    }
    for name, configuration in configurations.items():
        kwargs = dict(admission_slots=(1, 1), extraction_gains=(3, 3))
        kwargs.update({key: value for key, value in configuration.items() if key != 'incoming_pv'})
        scenarios[name] = evaluate_bilateral_correlated_competition(
            residents(configuration.get('incoming_pv', 1)), **kwargs)
    controls = {
        'matching_pennies': {'RR': (1, -1), 'RX': (-1, 1), 'XR': (-1, 1), 'XX': (1, -1)},
        'chicken': {'RR': (6, 6), 'RX': (2, 7), 'XR': (7, 2), 'XX': (0, 0)},
    }
    return dict(schema='institutional-lab/correlated-policy-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        bilateral_scenarios=scenarios,
        algebraic_controls={name: solve_correlated_policy_game(p) for name, p in controls.items()},
        empirical_data_used=False, preferences_estimated=False, equilibrium_selected=False,
        mediator_implemented=False, causal_institutional_ranking_established=False,
        whole_society_validated=False,
        limitations=[
            'Bilateral inputs and resident continuations match the six earlier constructed scenarios. Algebraic controls are not claims about those resident scenarios.',
            'Private recommendations require an exogenous trusted device and expected cardinal utility; its existence, governance and selection are assumed, not established.',
            'All convex combinations of listed vertices are included. Ranges are conditional feasible values, not uncertainty intervals, empirical frequencies or joint extrema.',
            'Owner incentives and each resident\'s own utility are distinct; no interpersonal welfare sum or normative social ranking is supplied.',
            'No observed preferences, empirical calibration, new Lean theorem, repeated-game stability, ESS, causal regime comparison or whole-society validation is established.'])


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
