"""Reproduce synthetic bilateral policy-competition examples, not new evidence."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition


def residents(incoming_pv=1):
    return [dict(id='resident_'+str(i), origin=i, utility=((4, 0), (4, 0)),
                 owner_net_pv=(4, incoming_pv) if i == 0 else (incoming_pv, 4),
                 moving_cost=1, liquid_resources=1, departure_allowed=True,
                 admissible=True, priority=i) for i in (0, 1)]


def evaluate():
    common = residents()
    scenarios = {
        'reciprocal_coordination': evaluate_bilateral_competition(
            common, admission_slots=(1, 1), extraction_gains=(3, 3)),
        'valuable_incoming_residents': evaluate_bilateral_competition(
            residents(4), admission_slots=(1, 1), extraction_gains=(3, 3)),
        'closed_admission': evaluate_bilateral_competition(
            common, admission_slots=(0, 0), extraction_gains=(3, 3)),
        'private_extraction_bias': evaluate_bilateral_competition(
            common, admission_slots=(1, 1), extraction_gains=(3, 3), policy_biases=(4, 4)),
        'fractional_residual_exposure': evaluate_bilateral_competition(
            common, admission_slots=(1, 1), extraction_gains=(3, 3),
            exposures=(Fraction(1, 2), Fraction(1, 2))),
        'zero_exposure_and_no_private_bias': evaluate_bilateral_competition(
            common, admission_slots=(1, 1), extraction_gains=(3, 3), exposures=(0, 0)),
    }
    return dict(schema='institutional-lab/bilateral-policy-competition-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, empirical_data_used=False, preferences_estimated=False,
        causal_institutional_ranking_established=False, mixed_equilibria_computed=False,
        whole_society_validated=False,
        limitations=[
            'The examples are deliberately constructed illustrations, not a new scientific assay, prevalence estimate or empirical calibration.',
            'Reciprocal destination policy and the value of incoming residents alter owner incentives; feasible individual exit alone does not select a restraint equilibrium.',
            'All pure policy equilibria, including ties, are retained. Their counts are not probabilities and there is no equilibrium-selection rule.',
            'The two strict pure equilibria in reciprocal_coordination do not exhaust its mixed equilibria. No dynamic stability, coalition-proofness, ESS or real-world regime conclusion is asserted.',
            'Exact scenario arithmetic is not a new Lean theorem or a refinement proof for the integrated engine.'
        ])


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
