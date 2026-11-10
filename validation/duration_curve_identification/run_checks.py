"""Reproduce exact synthetic duration-prefix identification examples."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from institutional_lab.duration_curve_identification import identify_duration_from_prevalent_survival as identify
from institutional_lab.duration_identification import prevalent_survival_bounds


def evaluate():
    e=F(1,2)
    curve=[F(1,2)**t for t in range(4)]
    invalid=[]
    examples=[('nonconvex_prefix',[1,F(1,2),F(2,5),F(1,10)],None),
              ('positive_flat_terminal_segment',[1,F(1,2),F(1,4),F(1,4)],None),
              ('joint_cap_violation',[1,F(1,2),F(1,5),F(3,20)],4)]
    for label,prefix,cap in examples:
        bounds=prevalent_survival_bounds(e,horizon=3,maximum_duration=cap)
        if not all(F(bounds['lower'][t]) <= x <= F(bounds['upper_supremum'][t])
                   and (bounds['upper_attained'][t] or x < F(bounds['upper_supremum'][t]))
                   for t,x in enumerate(prefix)):
            raise ValueError('synthetic counterexample violates an individual bound')
        try:
            identify(e,prefix,maximum_duration=cap)
        except ValueError as error:
            invalid.append(dict(label=label,prevalent_survival=list(map(str,prefix)),
                                maximum_duration=cap,individually_within_sharp_bounds=True,
                                compatible=False,rejection=str(error)))
        else:
            raise ValueError('synthetic incompatible prefix was accepted')
    return dict(
        schema='institutional-lab/duration-curve-identification-examples/v1',
        evaluation_role='synthetic_conditional_model_examples_no_empirical_inputs',
        stationary_exit_probability=str(e),supplied_prefix=list(map(str,curve)),
        constant_hazard_next_step_reference='1/16',
        unrestricted=identify(e,curve),capped=identify(e,curve,maximum_duration=7),
        individually_feasible_but_jointly_incompatible=invalid,
        empirical_data_used=False,held_out_validation_established=False,
        duration_calibration_established=False,stationarity_empirically_established=False,
        sampling_uncertainty_quantified=False,whole_society_validated=False,
        limitations=[
            'All rates, curves and caps are stipulated synthetic examples, not CPS measurements, forecasts or estimated duration data.',
            'The geometric prefix does not identify a geometric continuation; different exact spell laws reproduce its entire finite history.',
            'Identification requires exact stationary renewal assumptions and excludes sampling error, measurement error and calendar nonstationarity.',
            'The optional cap is an additional hard support assumption. It is neither an observed maximum nor administrative censoring.',
            'Algebra and executable exact checks are not a new Lean theorem, empirical validation or causal effect.'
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
