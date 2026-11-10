"""Reproduce persistent-resident scenarios without empirical calibration."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_resident_dynamics import simulate_bilateral_residents


def residents(funds=1):
    return [dict(id='resident_'+str(i), origin=i, utility=((4, 0), (4, 0)),
                 owner_net_receipts=(4, 1) if i == 0 else (1, 4),
                 moving_cost=1, liquid_resources=funds, departure_allowed=True,
                 admissible=True, priority=i) for i in (0, 1)]


def evaluate():
    def run(people=None, **kwargs):
        arguments = dict(policies=('XR', 'RX', 'XR', 'RX'), admission_slots=(2, 2),
                         extraction_gains=(3, 3))
        arguments.update(kwargs)
        return simulate_bilateral_residents(residents() if people is None else people, **arguments)
    scenarios = dict(
        depleted_moving_funds=run(),
        funds_for_four_moves=run(residents(4)),
        first_path=run(residents(2), policies=('XR', 'RX', 'RR'), admission_slots=(1, 1)),
        reordered_path=run(residents(2), policies=('RX', 'XR', 'RR'), admission_slots=(1, 1)),
        closed_admission=run(admission_slots=(0, 0)),
        zero_moving_cost=run([dict(r, moving_cost=0, liquid_resources=0) for r in residents()]),
        signed_receipts_and_discount=run([dict(r, owner_net_receipts=(-2, 3)) for r in residents(4)],
            exposures=(Fraction(1, 2), 0), policy_biases=(-1, 2),
            owner_discounts=(Fraction(1, 2), 0)),
        empty_initial_jurisdiction=run(residents()[:1], policies=('XR', 'RR', 'RX')),
        no_periods=run(policies=()),
    )
    return dict(schema='institutional-lab/bilateral-resident-dynamics-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, empirical_data_used=False, preferences_estimated=False,
        dynamic_equilibrium_solved=False, causal_institutional_ranking_established=False,
        whole_society_validated=False,
        limitations=[
            'Explicit paths are constructed examples, not selected equilibria, forecasts, measured migration or calibrated budget dynamics.',
            'Finite funds can block later strictly preferred moves. Policy order and priority can change destinations under identical final policies.',
            'Current receipts replace the one-shot future-PV input; no repeated receipt of existing capital values is assumed.',
            'Fixed population identities persist without birth, death, household formation, employment, income or endogenous policy. No real-world ranking or new Lean theorem is established.'])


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
