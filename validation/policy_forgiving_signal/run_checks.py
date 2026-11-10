"""Reproduce stipulated public-forgiveness examples, not new evidence."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from institutional_lab.policy_forgiving_signal import evaluate_bilateral_forgiving_signal_competition
from validation.bilateral_policy_competition.run_checks import residents


def evaluate():
    alarms = dict(RR=F(4,5), RX=F(4,5), XR=F(4,5), XX=F(1,10))
    scenarios = {label: evaluate_bilateral_forgiving_signal_competition(
        residents(4), admission_slots=(1,1), extraction_gains=(3,3),
        alarm_probabilities=alarms, recovery_probability=recovery)
        for label,recovery in (('absorbing',0), ('mean_five_punishment_episodes',F(1,5)),
                               ('one_punishment_episode',1))}
    return dict(schema='institutional-lab/forgiving-signal-policy-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        scenarios=scenarios, empirical_data_used=False, preferences_estimated=False,
        monitoring_estimated=False, recovery_estimated=False, equilibrium_selected=False,
        causal_institutional_ranking_established=False, whole_society_validated=False,
        limitations=[
            'The valuable-incoming-resident example, monitoring rates and recovery rates are stipulated, not calibrated. Every pure target/pure Nash punishment pair is retained, including infeasible plans.',
            'State shares and separate resident episode averages condition on obedience. They are not unconditional predictions, interpersonal welfare, policy recommendations or persistent resident trajectories.',
            'Recovery uses an action-independent public coin after a punishment episode. Its credibility or political implementation is assumed, not established.',
            'No empirical data, new Lean theorem, causal institutional ranking or whole-society validation is supplied.'])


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
