"""Reproduce exact resident planning comparisons with no empirical inputs."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_resident_planning import plan_bilateral_residents
from validation.bilateral_resident_dynamics.run_checks import residents


def investment_resident():
    return [dict(residents(3)[0], utility=((0, 0), (2, 2)), moving_cost=3)]


def evaluate():
    def run(people=None, **kwargs):
        arguments = dict(policies=('XR', 'RX', 'RX'), admission_slots=(2, 2),
                         extraction_gains=(3, 3))
        arguments.update(kwargs)
        return plan_bilateral_residents(residents(1)[:1] if people is None else people, **arguments)
    scenarios = dict(
        preserve_liquidity=run(),
        investment_move=run(investment_resident(), policies=('RR',)*3),
        discounted_investment=run(investment_resident(), policies=('RR',)*3,
            resident_discounts={'resident_0': Fraction(1,4)}),
        zero_discount=run(resident_discounts={'resident_0': 0}),
        future_tie_stay=run([dict(investment_resident()[0], liquid_resources=4, moving_cost=4)],
            policies=('RR',)*2),
        future_tie_move=run([dict(investment_resident()[0], liquid_resources=4, moving_cost=4)],
            policies=('RR',)*2, tie_break='move'),
        two_residents=run(residents(1)),
        closed_destination=run(admission_slots=(2, 0)),
        free_moves=run([dict(residents(0)[0], moving_cost=0)]),
        signed_accounts=run([dict(r, owner_net_receipts=(-2, 3)) for r in residents(2)],
            exposures=(Fraction(1,2), 0), policy_biases=(-1, 2), owner_discounts=(Fraction(1,2), 0),
            resident_discounts={'resident_0': Fraction(2,3), 'resident_1': 1}),
        zero_horizon=run(policies=()),
    )
    return dict(schema='institutional-lab/bilateral-resident-planning-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, forward_looking_residents=True,
        joint_owner_resident_equilibrium_solved=False, admission_competition_modeled=False,
        empirical_data_used=False, preferences_estimated=False,
        causal_institutional_ranking_established=False, whole_society_validated=False,
        limitations=[
            'Every policy schedule, utility, discount and budget is stipulated, with admission competition explicitly excluded.',
            'Foresight may preserve liquidity by foregoing an immediate exit, or justify moving despite a current utility loss. These are conditional examples, not measured behavior.',
            'No joint owner-household equilibrium, credible policy commitment, empirical calibration, causal ranking or new Lean theorem is established.'])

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
