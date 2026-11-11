"""Reproduce conditional individual payoff risk, not empirical welfare evidence."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_joint_utility import _utility_distribution, analyze_bilateral_joint_utility
from validation.bilateral_joint_residents.run_checks import evaluate as equilibria
from validation.bilateral_joint_distribution.run_checks import dependence_examples


def evaluate():
    scenarios = {name: _utility_distribution(solution, Fraction(1, 10))
                 for name, solution in equilibria()['scenarios'].items()}
    scenarios.update({name: analyze_bilateral_joint_utility(people, **configuration)
                      for name, (people, configuration) in dependence_examples().items()})
    return dict(schema='institutional-lab/bilateral-joint-utility-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, empirical_data_used=False,
        interpersonal_welfare_comparison=False, causal_institutional_ranking_established=False,
        complete_dynamic_equilibrium_set=False, whole_society_validated=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.is_symlink():
        parser.error('refusing an output symlink')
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
