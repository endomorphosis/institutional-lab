"""Reproduce constructed two-resident admission equilibria, not empirical claims."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.bilateral_joint_residents import solve_bilateral_joint_residents


def residents(funds=2):
    return [dict(id=label, origin=0, utility=((0,0),(4,4)),
        owner_net_receipts=(4,1), moving_cost=1, liquid_resources=funds,
        departure_allowed=True, admissible=True, priority=i)
        for i, label in enumerate(('a','b'))]


def evaluate():
    def run(people=None, **kwargs):
        args = dict(horizon=2, admission_slots=(1,1), extraction_gains=(1,1))
        args.update(kwargs)
        return solve_bilateral_joint_residents(residents() if people is None else people, **args)
    indifferent = [dict(r,utility=((0,0),(0,0)),moving_cost=0) for r in residents(0)]
    two_way = [dict(r,origin=i,utility=(((0,0),(4,4)) if i==0 else ((4,4),(0,0))))
               for i,r in enumerate(residents())]
    strategic = [dict(residents(3)[0],utility=((5,2),(2,1)),owner_net_receipts=(3,4)),
                 dict(residents(3)[1],utility=((2,-2),(5,3)),owner_net_receipts=(5,0))]
    mixed_owners = [dict(residents(3)[0],utility=((0,0),(2,-1)),owner_net_receipts=(4,0)),
                    dict(residents(3)[1],utility=((2,-1),(3,-2)),owner_net_receipts=(2,4),moving_cost=0)]
    mixed_residents = [dict(residents(4)[0],origin=1,utility=((2,0),(3,-2)),owner_net_receipts=(2,1),moving_cost=2),
                       dict(residents(4)[1],origin=1,utility=((5,3),(4,-1)),owner_net_receipts=(-2,-3))]
    scenarios = dict(
        mixed_resident_continuation=run(mixed_residents,horizon=3,extraction_gains=(1,0)),
        strategic_scarcity=run(strategic,extraction_gains=(3,0)),
        strategic_open=run(strategic,admission_slots=(2,2),extraction_gains=(3,0)),
        mixed_owners_scarce=run(mixed_owners),
        mixed_owners_open=run(mixed_owners,admission_slots=(2,2)),
        scarce_admission=run(horizon=1),
        open_admission=run(horizon=1,admission_slots=(2,2)),
        reversed_priority=run([dict(r,priority=1-i) for i,r in enumerate(residents())],horizon=1),
        rejected_application_tie=run(horizon=1,application_order=('AA','AS','SA','SS')),
        renewed_quota=run(),
        simultaneous_two_way=run(two_way,horizon=1),
        indifferent_stay=run(indifferent,horizon=1),
        indifferent_apply=run(indifferent,horizon=1,application_order=('AA','AS','SA','SS')),
        closed_admission=run(admission_slots=(0,0)),
        signed_discounted_accounts=run([dict(r,owner_net_receipts=(-2,3)) for r in residents()],
            exposures=(Fraction(1,2),0),policy_biases=(-1,2),owner_discounts=(Fraction(1,2),0),resident_discount=Fraction(2,3)),
        zero_horizon=run(horizon=0),
    )
    return dict(schema='institutional-lab/bilateral-joint-residents-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, selected_joint_equilibrium_solved=True,
        strategic_admission_applications=True, resident_count=2,
        empirical_data_used=False, preferences_estimated=False,
        causal_institutional_ranking_established=False, whole_society_validated=False,
        limitations=[
            'Exactly two residents and two owners optimize under full public information, fixed priorities, stipulated payoffs and finite horizons.',
            'Selectors resolve stage-game multiplicity conditional on selected future play, not the full dynamic equilibrium correspondence.',
            'No empirical calibration, causal ranking, infinite-horizon result, endogenous admission policy or new Lean theorem is established.'])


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
