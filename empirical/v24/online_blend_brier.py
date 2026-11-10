"""Matched Brier evaluation of the unchanged online blend and its baselines."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from institutional_lab.empirical_exit_game import _hash, _jsonable
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from .online_transition_blend import evaluate as blend_evaluate
from .realized_core_brier import evaluate as core_evaluate
from .rolling_share_forecast import METHODS as BASELINES
from .transition_brier_diagnostic import brier_decomposition


METHODS = (*BASELINES, 'online_blend')
COMPONENTS = ('expected_brier', 'observed_distribution_term', 'excess_brier')
WEIGHTINGS = ('equal_row_mean', 'origin_stock_weighted_mean',
              'realized_core_origin_weighted_mean')
PREDICTION_FIELDS = ('lagged_weight', 'training_pairs', 'training_pair_count',
                     'training_numerator', 'training_denominator', 'transition_matrix')


def _endpoint_index(records):
    if not records:
        raise ValueError('nonempty matched endpoint reports required')
    indexed = {}
    origins = set()
    for record in records:
        key = (record['origin_month'], record['target_month'])
        if key in indexed or key[0] in origins:
            raise ValueError('unique origin and target endpoint pairs required')
        indexed[key] = record
        origins.add(key[0])
    return indexed


def evaluate(path):
    core = core_evaluate(path)
    blend = blend_evaluate(path)
    # Never silently intersect or zip reports with unequal endpoint coverage.
    core_index = _endpoint_index(core['endpoints'])
    blend_index = _endpoint_index(blend['endpoints'])
    if set(core_index) != set(blend_index):
        raise ValueError('identical origin and target endpoint pairs required')
    if core['forecast_report_hash'] != blend['rolling_report_hash']:
        raise ValueError('matching underlying forecast provenance required')

    records = []
    for key in sorted(core_index):
        original = core_index[key]
        prediction = blend_index[key]
        matrix = [tuple(map(F, row)) for row in prediction['transition_matrix']]
        actual = [tuple(map(F, row)) for row in original['observed_transition_rows']]
        by_state = {state: brier_decomposition(matrix[i], actual[i])
                    for i, state in enumerate('EUN')}
        weights = {
            'equal_row_mean': (F(1, 3),) * 3,
            'origin_stock_weighted_mean': tuple(map(F, original['origin_stock_weights'])),
            'realized_core_origin_weighted_mean': tuple(map(F, original['realized_core_origin_weights'])),
        }
        if F(original['realized_core_mass_thousands']) <= 0:
            raise ValueError('positive realized core mass required')
        online = dict(by_state=by_state)
        for name, values in weights.items():
            online[name] = {
                component: sum(values[i] * by_state[state][component]
                               for i, state in enumerate('EUN'))
                for component in COMPONENTS
            }
        if online['equal_row_mean']['excess_brier'] != F(prediction['equal_row_excess_brier']['online_blend']):
            raise ValueError('online blend outcome score reconciliation failed')
        # All baseline scores and frozen prediction metadata are retained as-is.
        # This report neither changes the objective nor fits another blend.
        record = dict(original)
        record['models'] = dict(original['models'], online_blend=online)
        record['online_blend_prediction'] = {name: prediction[name] for name in PREDICTION_FIELDS}
        records.append(record)

    summary = {
        weighting: {
            method: {
                component: sum(F(record['models'][method][weighting][component])
                               for record in records) / len(records)
                for component in COMPONENTS
            } for method in METHODS
        } for weighting in WEIGHTINGS
    }
    total_mass = sum(F(record['realized_core_mass_thousands']) for record in records)
    pooled = {
        method: {
            component: sum(F(record['realized_core_mass_thousands']) *
                           F(record['models'][method]['realized_core_origin_weighted_mean'][component])
                           for record in records) / total_mass
            for component in COMPONENTS
        } for method in METHODS
    }
    comparisons = {}
    for weighting in WEIGHTINGS:
        comparisons[weighting] = {}
        for baseline in BASELINES:
            deltas = [F(record['models']['online_blend'][weighting]['excess_brier']) -
                      F(record['models'][baseline][weighting]['excess_brier'])
                      for record in records]
            comparisons[weighting][baseline] = dict(
                mean_excess_brier_difference=sum(deltas) / len(deltas),
                wins=sum(delta < 0 for delta in deltas),
                ties=sum(delta == 0 for delta in deltas),
                losses=sum(delta > 0 for delta in deltas))

    return _jsonable(dict(
        schema='institutional-lab/online-blend-brier-development/v1',
        realized_core_report_hash=_hash(core), online_blend_report_hash=_hash(blend),
        forecast_report_hash=core['forecast_report_hash'], methods=METHODS,
        endpoint_count=len(records), endpoints=records, summary=summary,
        pooled_realized_core_mass_thousands=total_mass,
        pooled_realized_core_weighted_summary=pooled,
        online_blend_vs_baselines=comparisons,
        pooled_online_blend_minus_baseline_excess_brier={
            method: pooled['online_blend']['excess_brier'] - pooled[method]['excess_brier']
            for method in BASELINES},
        evaluation_role='matched_inspected_development_matrix_prediction_diagnostic',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'All four methods use identical origin/target pairs and observed rows. The existing online blend, its six-pair equal-row training objective, 0.001 grid, ties and cold-start rule are unchanged; no retrospective weights retune predictions.',
            'Equal-row and origin-stock summaries are retained alongside realized core-origin weighting. Stock weights are origin-only but do not identify the represented core population. Realized core weights use target-month survey flow masses and are retrospective outcome-dependent evaluation weights.',
            'Equal-month means give every endpoint the same weight. Pooled core scores weight endpoints by realized core mass and answer a different descriptive question. Masses are rounded seasonally adjusted survey estimates, not unique people, independent observations or precision weights.',
            'Expected multiclass Brier sums three one-hot squared errors without dividing by three; it equals the supplied observed-distribution term plus excess Brier. The observed-distribution term is algebraic, not an estimate of irreducible population uncertainty.',
            'Negative paired differences favor the online blend; counts are descriptive dependent endpoints, not IID trials, significance tests or confidence intervals. Common observed-distribution terms cancel in within-endpoint model comparisons.',
            'The blend was designed after inspecting these revised-vintage data. Origin-only computation does not establish a new holdout or historical real-time forecasting. Revised seasonal factors can incorporate later information.',
            'These transition scores do not establish individual calibration, causal institutional effects, a global model ranking, a new Lean proof or whole-society validity. Stock forecasting is a different target; identity transition scores do not invalidate stock persistence.',
        ]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    empirical = ROOT.parent.resolve()
    if output == empirical or empirical in output.parents:
        parser.error('output must be outside empirical input tree')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        proof = verify_sources()
        path = ROOT / 'sources/monthly.csv'
        result = evaluate(path)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    result['source_verification'] = dict(labor=proof, external_source_authentication=False)
    result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=1, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
