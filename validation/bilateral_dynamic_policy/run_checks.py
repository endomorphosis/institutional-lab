"""Reproduce conditional finite-horizon owner-policy equilibria."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_dynamic_policy import solve_bilateral_dynamic_policy
from validation.bilateral_resident_dynamics.run_checks import residents


def mixed_residents():
    return [dict(residents(2)[0], utility=((1, -2), (2, 0)),
                 owner_net_receipts=(-1, -2), moving_cost=2),
            dict(residents(2)[1], utility=((4, -1), (5, 0)),
                 owner_net_receipts=(5, 4), moving_cost=2)]


def evaluate():
    def run(people=None, **kwargs):
        arguments = dict(horizon=3, admission_slots=(1, 1), extraction_gains=(3, 3))
        arguments.update(kwargs)
        return solve_bilateral_dynamic_policy(residents(2) if people is None else people, **arguments)
    scenarios = dict(
        one_period_restraint_first=run(horizon=1),
        two_period_restraint_first=run(horizon=2),
        three_period_restraint_first=run(),
        three_period_extraction_first=run(equilibrium_order=('XX', 'XR', 'RX', 'RR')),
        zero_owner_discounts=run(owner_discounts=(0, 0)),
        mixed_continuations=run(mixed_residents(), extraction_gains=(3, 2)),
        no_moving_funds=run(residents(0)),
        empty_initial_jurisdiction=run(residents(2)[:1], owner_discounts=(Fraction(1, 2), 1)),
        zero_horizon=run(horizon=0),
    )
    return dict(schema='institutional-lab/bilateral-dynamic-policy-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, selected_owner_equilibrium_solved=True,
        complete_dynamic_equilibrium_set=False, forward_looking_residents=False,
        empirical_data_used=False, preferences_estimated=False,
        causal_institutional_ranking_established=False, whole_society_validated=False,
        limitations=[
            'Backward induction selects one finite-horizon owner equilibrium under explicit public-state and pure-profile ordering assumptions.',
            'Locations and moving funds persist. Resident moves remain myopic, not strategically optimal household behavior.',
            'Continuation selection changes incentives. Mixing and expected populations are model quantities, not estimated frequencies or empirical uncertainty.',
            'No infinite-horizon equilibrium, whole-society ranking, empirical calibration or new Lean theorem is established.'])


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
