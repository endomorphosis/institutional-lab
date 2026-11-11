"""Reproduce conditional joint admission risk, not empirical uncertainty."""
import argparse
import json
from pathlib import Path

from institutional_lab.bilateral_joint_distribution import _forward_distribution, analyze_bilateral_joint_distribution
from validation.bilateral_joint_residents.run_checks import evaluate as equilibria, residents


def dependence_examples():
    """Small constructed cases, found by deterministic scenario exploration."""
    negative = [dict(residents(4)[0],origin=1,utility=((5,0),(2,0)),
                     owner_net_receipts=(5,4),moving_cost=0),
                dict(residents(4)[1],utility=((3,0),(6,2)),
                     owner_net_receipts=(2,-1),moving_cost=2)]
    spending = [dict(residents(3)[0],utility=((0,0),(2,-1)),owner_net_receipts=(4,0)),
                dict(residents(3)[1],utility=((5,2),(3,-2)),owner_net_receipts=(2,4))]
    mixed = [dict(residents(4)[0],utility=((3,0),(3,-2)),owner_net_receipts=(2,1),moving_cost=2),
             dict(residents(4)[1],origin=1,utility=((5,3),(4,-1)),owner_net_receipts=(-2,-3))]
    return dict(negative_location_dependence=(negative,dict(horizon=3,admission_slots=(1,1),extraction_gains=(2,1))),
                correlated_moving_expenditure=(spending,dict(horizon=2,admission_slots=(1,1),extraction_gains=(1,1))),
                reachable_resident_mixing=(mixed,dict(horizon=3,admission_slots=(1,1),extraction_gains=(1,0))))


def evaluate():
    scenarios = {name: _forward_distribution(solution)
                 for name, solution in equilibria()['scenarios'].items()}
    scenarios.update({name: analyze_bilateral_joint_distribution(people,**configuration)
                      for name,(people,configuration) in dependence_examples().items()})
    return dict(schema='institutional-lab/bilateral-joint-distribution-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios,
        empirical_data_used=False, causal_institutional_ranking_established=False,
        complete_dynamic_equilibrium_set=False, whole_society_validated=False)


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
