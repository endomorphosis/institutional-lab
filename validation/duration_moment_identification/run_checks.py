"""Reproduce synthetic moment bounds for exactly matching survival prefixes."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from institutional_lab.duration_moment_identification import duration_moment_bounds


def evaluate():
    curve = [1,F(1,2),F(1,4),F(1,8)]
    return dict(
        schema='institutional-lab/duration-moment-identification-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        common_prefix=list(map(str, curve)), mean_new_spell_periods='2',
        unrestricted=duration_moment_bounds(F(1,2), curve),
        arbitrary_hard_cap_scenarios=[duration_moment_bounds(F(1,2), curve, cap)
                                     for cap in (4,7,1000)],
        exhausted_prefix=duration_moment_bounds(F(1,2), [1,F(1,2),F(1,4),F(1,8),0]),
        geometric_law_reference=dict(
            new_spell_mean='2',new_spell_second_moment='6',new_spell_variance='2',
            prevalent_mean_transitions_until_first_exit='2',
            conditional_mean_additional_transitions_after_horizon_three='2',
            finite_hard_cap_compatible=False,
            role='stipulated infinite-support reference, not an estimated duration law'),
        empirical_data_used=False,held_out_validation_established=False,
        duration_calibration_established=False,stationarity_empirically_established=False,
        sampling_uncertainty_quantified=False,whole_society_validated=False,
        limitations=[
            'Exact finite prevalent-survival agreement and a known mean new-spell length do not identify duration variance or expected remaining first-exit wait.',
            'All rates, prefixes and caps are synthetic assumptions. No CPS duration data, sampling intervals, empirical calibration or causal evidence are supplied.',
            'Hard caps are support assumptions, not right-censoring boundaries or observed sample maxima. The finite prefix does not bound the unobserved tail.',
            'New-spell means and prevalent waits refer to different populations. Length-biased prevalent sampling overweights long spells.',
            'The conditional residual wait selects paths with no first exit through the supplied horizon; it is not a demographic subgroup or causal intervention.',
            'Moment intervals are linked, not independently selectable. Exact computations and algebra are not a new Lean theorem.'
        ])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    output=args.output.resolve()
    root=Path(__file__).resolve().parents[2]
    for protected in (root/'empirical',root/'history'):
        if output==protected or protected in output.parents:
            parser.error('output must be outside empirical input and historical trees')
    if output.exists(): parser.error('refusing to overwrite an existing report')
    try:
        result=evaluate()
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('x') as stream:
            stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    except (ValueError,OSError) as error:
        parser.error(str(error))


if __name__=='__main__': main()
