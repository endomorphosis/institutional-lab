"""Sharp duration-survival identification regions on inspected aggregate rows."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from institutional_lab.duration_identification import prevalent_survival_bounds
from institutional_lab.empirical_exit_game import _hash
from institutional_lab.stationary_duration_labor import stationary_duration_labor
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from .calibration_sensitivity import fit_window


def evaluate(path):
    matrix, fit = fit_window(path, 24)
    reference = stationary_duration_labor((matrix,))
    by_state = {}
    for i, state in enumerate('EUN'):
        e = 1 - matrix[i][i]
        mean = 1 / e
        minimum_cap = (mean.numerator + mean.denominator - 1) // mean.denominator
        by_state[state] = dict(
            unrestricted=prevalent_survival_bounds(e),
            capped_sensitivity=[prevalent_survival_bounds(e, maximum_duration=multiple * minimum_cap)
                                for multiple in (1, 2, 10)],
            constant_hazard_reference=reference['by_state'][state]['no_first_exit_probability']['prevalent_spell'])
    return dict(
        schema='institutional-lab/duration-identification-diagnostic/v1',
        evaluation_role='sharp_model_identification_bounds_on_inspected_pooled_rows',
        source_fit=fit, source_fit_sha256=_hash(fit), by_state=by_state,
        reference_stationary_state_shares=reference['state_shares'],
        units=dict(probabilities='dimensionless', duration='model periods; one imposed source month per step'),
        held_out_validation_established=False, duration_calibration_established=False,
        stationarity_empirically_established=False, sampling_uncertainty_quantified=False,
        whole_society_validated=False,
        limitations=[
            'The unchanged revised Jan2022-Dec2023 pooled rounded CPS rows are inspected development inputs. Stationarity is imposed, not established by source stocks or monthly flows.',
            'These are identification regions conditional on exact aggregate rates and renewal assumptions, not confidence intervals, estimated duration distributions or empirical prediction intervals.',
            'Maximum-duration sensitivity caps equal 1, 2 and 10 times the smallest feasible integer cap. They are arbitrary assumptions, not observed censoring, data-supported thresholds or a preferred model.',
            'Unrestricted upper bounds at horizons above one are unattained suprema unless exit is certain. Every displayed lower bound and capped upper bound has an exact sparse attaining distribution.',
            'Choosing exit destination independently of duration in proportions P_ij/(1-P_ii) preserves the complete stationary aggregate rows and their invariant state shares for each constructed law. No assertion is made about observed stock shares.',
            'First-exit survival excludes returns and differs from endpoint retention and new-spell survival. Sharp pointwise bounds do not permit arbitrary cross-horizon combinations.',
            'The admissible class includes all positive-integer finite-mean laws, beyond the 12-age geometric-tail API. No new data, forecast, causal result, whole-society validation or Lean theorem.'
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    repository = ROOT.parent.parent.resolve()
    for protected in (repository / 'empirical', repository / 'history'):
        if output == protected or protected in output.parents:
            parser.error('output must be outside empirical input and historical trees')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        proof = verify_sources()
        path = ROOT / 'sources/monthly.csv'
        result = evaluate(path)
        result['source_verification'] = dict(labor=proof, external_source_authentication=False)
        result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('x') as stream:
            stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
