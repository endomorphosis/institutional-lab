"""Reproduce constructed single-resident joint equilibria, not empirical claims."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_joint_policy import solve_bilateral_joint_policy
from validation.bilateral_resident_dynamics.run_checks import residents


def evaluate():
    def run(people=None, **kwargs):
        args = dict(horizon=2, admission_slots=(1,1), extraction_gains=(1,1))
        args.update(kwargs)
        return solve_bilateral_joint_policy(residents(2)[:1] if people is None else people, **args)
    indifferent = [dict(residents(0)[0],utility=((0,0),(0,0)),moving_cost=0)]
    scenarios = dict(
        joint_incentives=run(),
        final_period=run(horizon=1),
        myopic_resident_discount=run(resident_discount=0),
        mixed_owners=run([dict(residents(0)[0],utility=((2,-2),(4,1)),
            owner_net_receipts=(4,4),moving_cost=0)],horizon=3,extraction_gains=(2,2)),
        current_loss_move=run([dict(residents(3)[0],utility=((2,-2),(1,0)),
            owner_net_receipts=(-3,4),moving_cost=3)],horizon=3,extraction_gains=(2,3)),
        resident_tie_stay=run(indifferent,horizon=1),
        resident_tie_move=run(indifferent,horizon=1,tie_break='move'),
        reversed_owner_selection=run(equilibrium_order=('XX','XR','RX','RR')),
        closed_destination=run(admission_slots=(1,0)),
        signed_discounted_accounts=run([dict(residents(2)[0],owner_net_receipts=(-2,3))],
            owner_discounts=(Fraction(1,2),0),resident_discount=Fraction(2,3),
            exposures=(Fraction(1,2),0),policy_biases=(-1,2)),
        zero_horizon=run(horizon=0),
    )
    return dict(schema='institutional-lab/bilateral-joint-policy-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, selected_joint_equilibrium_solved=True,
        single_resident_only=True, forward_looking_residents=True,
        empirical_data_used=False, preferences_estimated=False,
        causal_institutional_ranking_established=False, whole_society_validated=False,
        limitations=[
            'Exactly one resident and two owners optimize under full public information, finite horizons and stipulated state-dependent continuation selection.',
            'Policies are not committed paths: resident migration deviations change future owner incentives. Resident tie strategies can change owner values.',
            'No multi-household equilibrium, empirical calibration, causal ranking, infinite-horizon result, evolutionary stability or new Lean theorem is established.'])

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
