"""Reproduce stipulated public-monitoring policy examples, not new evidence."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from institutional_lab.policy_public_signal import solve_public_signal_policy_game
from validation.bilateral_policy_competition.run_checks import evaluate as pure_examples


def monitoring_rules():
    return {
        'certain_alarm_except_XX': dict(RR=1, RX=1, XR=1, XX=0),
        'noisy_extraction_target': dict(RR=F(4,5), RX=F(4,5), XR=F(4,5), XX=F(1,10)),
        'weak_extraction_detection': dict(RR=F(2,5), RX=F(2,5), XR=F(2,5), XX=F(3,10)),
        'uninformative': dict(RR=F(1,10), RX=F(1,10), XR=F(1,10), XX=F(1,10)),
    }


def evaluate():
    scenarios = {}
    for name, continuation in pure_examples()['scenarios'].items():
        payoffs = {p: tuple(F(x) for x in row['owner_payoffs'])
                   for p, row in continuation['outcomes'].items()}
        scenarios[name] = dict(
            continuation_input_sha256=continuation['input_sha256'],
            monitoring_scenarios={label: solve_public_signal_policy_game(
                payoffs, alarm_probabilities=rule) for label,rule in monitoring_rules().items()})
    return dict(schema='institutional-lab/public-signal-policy-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        bilateral_scenarios=scenarios, empirical_data_used=False,
        monitoring_estimated=False, preferences_estimated=False,
        equilibrium_selected=False, causal_institutional_ranking_established=False,
        whole_society_validated=False,
        limitations=[
            'Every monitoring rule is stipulated, fixed across all plans and conditional on actual actions. The first rule perfectly flags off-target actions only for target XX, not every target simultaneously.',
            'All six original bilateral examples and every pure target/pure Nash punishment pair are retained, including infeasible plans. No selected probability or plan is a recommendation.',
            'Any positive alarm probability on the target path causes almost-sure eventual reversion even when incentives support the plan. State duration is calculated under obedience, not an empirical duration estimate.',
            'The resident cohort and inputs reset every episode. Owner payoff scores containing future net PV are not repeated receipts or persistent asset valuations.',
            'Content hashes identify normalized inputs, not preregistration, authentication or executable code. No empirical evidence, new Lean theorem or causal institutional ranking is established.'])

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
