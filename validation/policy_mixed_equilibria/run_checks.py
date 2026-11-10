"""Reproduce complete synthetic policy Nash sets; no equilibrium selection."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.policy_mixed_equilibria import solve_two_policy_game
from validation.bilateral_policy_competition.run_checks import evaluate as pure_examples


def evaluate():
    scenarios = {}
    for name, continuation in pure_examples()['scenarios'].items():
        payoffs = {p: tuple(Fraction(x) for x in row['owner_payoffs'])
                   for p, row in continuation['outcomes'].items()}
        scenarios[name] = dict(
            continuation_input_sha256=continuation['input_sha256'],
            nash_set=solve_two_policy_game(payoffs))
    # Algebraic controls, not asserted to arise from these resident scenarios.
    controls = {
        'matching_pennies': {'RR': (1, -1), 'RX': (-1, 1),
                             'XR': (-1, 1), 'XX': (1, -1)},
        'boundary_continuum': {'RR': (0, 0), 'RX': (0, 0),
                               'XR': (-1, 0), 'XX': (1, 0)},
    }
    return dict(schema='institutional-lab/policy-mixed-equilibria-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        bilateral_scenarios=scenarios,
        algebraic_controls={name: solve_two_policy_game(p) for name, p in controls.items()},
        empirical_data_used=False, preferences_estimated=False,
        equilibrium_selected=False, causal_institutional_ranking_established=False,
        whole_society_validated=False,
        limitations=[
            'The six bilateral scenarios are unchanged constructed examples; controls are abstract payoff tables, not additional observed or calibrated jurisdictions.',
            'All independent mixed and pure Nash equilibria are represented. Cells can be continua; neither cell counts nor mixing probabilities are observed frequencies.',
            'Rulers maximize expected cardinal payoff. Residents respond after the realized policies, not to averaged utilities before uncertainty resolves.',
            'Content hashes identify normalized inputs, not authentication, preregistration, executable identity or prospective evidence.',
            'No selection, dynamic stability, ESS, causal regime comparison, new Lean theorem or whole-society validation is established.'])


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
