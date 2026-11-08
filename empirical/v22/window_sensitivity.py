"""Pre-origin window sensitivity; already-inspected development, not selection."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor import STATES, IDENTITY, core_matrix, source_accounting, fit_transitions, forecast_closed
from institutional_lab.empirical_labor_adaptive import fit_adaptive
from institutional_lab.empirical_labor_cohort import endpoint_moments
from .evaluate import ROOT, MONTHS, load_rows, errors
from .fetch_sources import verify_sources

WINDOWS=(12,18,24)
HORIZONS=(1,3,6,12)
SYNTHETIC=(600,50,350)


def evaluate(rows):
    if not isinstance(rows,(list,tuple)) or any(not isinstance(r,dict) for r in rows) or tuple(r.get('month') for r in rows)!=MONTHS:
        raise ValueError('complete chronological Dec2021-Dec2024 source period required')
    for row in rows:core_matrix(row);source_accounting(row,row)
    origin=24;initial=tuple(rows[origin][s] for s in STATES);cases={}
    reference=fit_transitions(rows[1:25])['matrix']
    for window in WINDOWS:
        training=rows[origin-window+1:origin+1]
        for estimator in ('pooled','adaptive'):
            fit=(fit_transitions(training) if estimator=='pooled' else
                 fit_adaptive(training,forecast_month='2024-01',half_life_months=12.))
            matrix=fit['matrix'];path=forecast_closed(initial,matrix,12)
            endpoints={str(h):dict(predicted_stocks_thousands=path['months'][h-1]['stocks'],
                target_month=rows[origin+h]['month'],
                observed_stocks_thousands=tuple(rows[origin+h][s] for s in STATES),
                stock_errors=errors(path['months'][h-1]['stocks'],tuple(rows[origin+h][s] for s in STATES)),
                conditional_synthetic_moments=endpoint_moments(SYNTHETIC,matrix,h)) for h in HORIZONS}
            cases[f'{estimator}_{window}']=dict(estimator=estimator,window_months=window,
                training_months=tuple(r['month'] for r in training),fit=fit,
                matrix_minus_pooled24=tuple(tuple(matrix[i][j]-reference[i][j] for j in range(3)) for i in range(3)),
                endpoints=endpoints)
    persistence={str(h):dict(predicted_stocks_thousands=initial,target_month=rows[origin+h]['month'],
        stock_errors=errors(initial,tuple(rows[origin+h][s] for s in STATES)),
        conditional_synthetic_moments=endpoint_moments(SYNTHETIC,IDENTITY,h)) for h in HORIZONS}
    spread={}
    for h in map(str,HORIZONS):
        spread[h]=dict(
            observed_stock_forecast_min=tuple(min(c['endpoints'][h]['predicted_stocks_thousands'][j] for c in cases.values()) for j in range(3)),
            observed_stock_forecast_max=tuple(max(c['endpoints'][h]['predicted_stocks_thousands'][j] for c in cases.values()) for j in range(3)),
            synthetic_expected_count_min=tuple(min(c['endpoints'][h]['conditional_synthetic_moments']['mean'][j] for c in cases.values()) for j in range(3)),
            synthetic_expected_count_max=tuple(max(c['endpoints'][h]['conditional_synthetic_moments']['mean'][j] for c in cases.values()) for j in range(3)),
            conditional_variance_by_fit={name:tuple(case['endpoints'][h]['conditional_synthetic_moments']['covariance'][j][j] for j in range(3)) for name,case in cases.items()})
    for h,summary in spread.items():
        for label,key in (('observed_stock_forecast','predicted_stocks_thousands'),('synthetic_expected_count','mean')):
            for extreme,op in (('min',min),('max',max)):
                ids=[]
                for j in range(3):
                    values={name:(case['endpoints'][h][key][j] if key!='mean' else case['endpoints'][h]['conditional_synthetic_moments']['mean'][j]) for name,case in cases.items()}
                    target=op(values.values());ids.append(tuple(name for name,value in values.items() if value==target))
                summary[label+'_'+extreme+'_fit_ids']=tuple(ids)
    matrices=dict(minimum=tuple(tuple(min(c['fit']['matrix'][i][j] for c in cases.values()) for j in range(3)) for i in range(3)),
                  maximum=tuple(tuple(max(c['fit']['matrix'][i][j] for c in cases.values()) for j in range(3)) for i in range(3)))
    for extreme,op in (('minimum',min),('maximum',max)):
        matrices[extreme+'_fit_ids']=tuple(tuple(tuple(name for name,case in cases.items()
            if case['fit']['matrix'][i][j]==op(c['fit']['matrix'][i][j] for c in cases.values()))
            for j in range(3)) for i in range(3))
    return dict(schema='institutional-lab/labor-window-sensitivity/v1',origin_month='2023-12',
        states=STATES,observed_initial_stocks_thousands=initial,synthetic_initial_counts=SYNTHETIC,
        windows=WINDOWS,horizons=HORIZONS,adaptive_half_life_months=12,cases=cases,persistence=persistence,
        deterministic_between_fit_spread=spread,matrix_entry_sensitivity_range=matrices,
        evaluation_role='already_inspected_development_sensitivity_not_model_selection',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Closed paths omit external population/survey-scope changes; endpoint errors include this omission.',
            'Adaptive half life remains12 months; changing window truncation and applying recency weights are distinct design choices.',
            'All six runner-defined fits retained; no winner selected from2024 outcomes and no default replaced.',
            'Window range is deterministic estimation/design sensitivity, not a confidence or credible interval; persistence is a separate comparator excluded from this six-fit range.',
            'MAEs score individual horizon endpoints, not the previous fixed-origin average across all12 monthly endpoints.',
            'Matrix entrywise and statewise extrema can come from different fits; they are not a jointly attainable forecast or transition matrix.',
            'Synthetic covariance conditions on one fixed fitted matrix and fixed initial counts; it excludes parameter, source and model uncertainty.',
            'Between-fit spreads are not assigned probabilities, averaged as a model ensemble, or combined with conditional variance.',
            'Observed stock forecasts use thousands of people; synthetic cohort means use persons and covariance uses persons squared. Their raw scales are not directly comparable.',
            'Revised-vintage source and previously inspected outcomes do not establish real-time predictive, causal or whole-society validity.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        manifest=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(load_rows(path))
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_manifest']=manifest;result['source_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({name:{h:round(e['stock_errors']['mae'],3) for h,e in case['endpoints'].items()} for name,case in result['cases'].items()},indent=2))


if __name__=='__main__':main()
