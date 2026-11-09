"""Derived labor-rate scores for unchanged origin-only share forecasts."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.labor_rate_metrics import labor_rates
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .rolling_share_forecast import evaluate as rolling_evaluate,HORIZONS,METHODS
from .share_trend_forecast import evaluate as trend_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources

RATE_NAMES=('unemployment_rate','labor_force_participation','employment_population_ratio')
ALL_METHODS=METHODS+('share_trend',)


def summarize(records):
    result={}
    for rate in RATE_NAMES:
        models={}
        for method in ALL_METHODS:
            valid=[r for r in records if r['observed_rates'][rate] is not None and r['predicted_rates'][method][rate] is not None]
            errors=[F(r['predicted_rates'][method][rate])-F(r['observed_rates'][rate]) for r in valid]
            models[method]=dict(scored_origin_count=len(valid),scored_origins=[r['origin_month'] for r in valid],
                unscored_origins=[r['origin_month'] for r in records if r not in valid],
                mean_absolute_error=sum(map(abs,errors),F(0))/len(errors) if errors else None,
                mean_signed_error=sum(errors,F(0))/len(errors) if errors else None)
        sets=[m['scored_origins'] for m in models.values()]
        result[rate]=dict(models=models,identical_scored_origin_sets=all(s==sets[0] for s in sets),
            note='Compare model means only on equal scored origin sets; no zero imputation for undefined unemployment rates.')
    return dict(origin_count=len(records),origins=[r['origin_month'] for r in records],rates=result)


def evaluate(path):
    original=rolling_evaluate(path);trend=trend_evaluate(path);by_horizon={}
    for h in HORIZONS:
        trend_rows={r['origin_month']:r for r in trend['by_horizon'][str(h)]['endpoints']};records=[]
        for row in original['by_horizon'][str(h)]['endpoints']:
            extra=trend_rows[row['origin_month']]
            if row['target_month']!=extra['target_month'] or row['observed_shares']!=extra['observed_shares']:raise ValueError('forecast reports are not aligned')
            predictions=dict(row['predicted_shares'],share_trend=extra['trend']['forecast_shares'])
            records.append(dict(origin_month=row['origin_month'],target_month=row['target_month'],
                observed_rates=labor_rates(tuple(map(F,row['observed_shares']))),
                predicted_rates={name:labor_rates(tuple(map(F,shares))) for name,shares in predictions.items()}))
        by_horizon[str(h)]=dict(summary=summarize(records),endpoints=records)
    common={r['origin_month'] for r in by_horizon['12']['endpoints']}
    return _jsonable(dict(schema='institutional-lab/labor-rate-development-metrics/v1',evaluation_role='exploratory_previously_inspected_development_not_holdout',
        underlying_forecast_hashes=dict(rolling_share=_hash(original),share_trend=_hash(trend)),by_horizon=by_horizon,
        common_origin_subset={h:summarize([r for r in row['endpoints'] if r['origin_month'] in common]) for h,row in by_horizon.items()},
        definitions=dict(unemployment_rate='U/(E+U), undefined if E+U=0',labor_force_participation='(E+U)/(E+U+N)',employment_population_ratio='E/(E+U+N)'),
        units='dimensionless rates and signed/absolute rate errors; multiply by100 for percentage points',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Targets are ratios of retained seasonally adjusted E/U/N stock estimates, not separately fetched published headline rates; rounding/adjustment can differ.',
                     'Unemployment share U/(E+U+N) is not the unemployment rate. Rate errors and share-TV errors are not interchangeable or additively decomposable.',
                     'No forecast, matrix, window or default model changes. Zero labor-force predictions yield undefined unemployment rates, explicitly unscored with coverage.',
                     'All inspected revised-vintage periods, overlapping windows and all rates retained without metric-based selection. No IID inference or new holdout.',
                     'Forecasts cover the represented age16+ civilian noninstitutional universe, not all residents or a calibrated institutional population.']))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
