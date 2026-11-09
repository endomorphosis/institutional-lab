"""Origin-only total trend closure against unchanged frozen-core baselines."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor import STATES
from institutional_lab.empirical_labor_total_trend import fit_total_trend,apply_total_trend
from institutional_lab.empirical_labor_diagnostics import decompose_endpoint
from .rolling_origin_evaluate import evaluate as rolling_evaluate,METHODS,HORIZONS
from .evaluate import ROOT,load_rows,aggregate
from .fetch_sources import verify_sources

ALL_METHODS=tuple(m+suffix for m in METHODS for suffix in ('_closed','_trend'))


def summary(records):
    metrics={}
    for method in ALL_METHODS:
        components={}
        for component in ('raw','composition'):
            vectors=[dict(error={'signed_error':r['diagnostics'][method][component+'_signed_error']}) for r in records]
            components[component]=aggregate(vectors,'error',STATES)
        totals=[r['diagnostics'][method]['total_mismatch'] for r in records]
        components['total']=dict(mae=sum(map(abs,totals))/len(totals),mean_signed_error=sum(totals)/len(totals))
        metrics[method]=components
    return dict(origin_count=len(records),origins=[r['origin_month'] for r in records],metrics=metrics,
        comparisons={m:dict(closed_stock_mae=metrics[m+'_closed']['raw']['mae'],trend_stock_mae=metrics[m+'_trend']['raw']['mae'],
            trend_stock_mae_lower=metrics[m+'_trend']['raw']['mae']<metrics[m+'_closed']['raw']['mae']) for m in METHODS})


def evaluate(rows):
    baseline=rolling_evaluate(rows);index={r['month']:i for i,r in enumerate(rows)}
    fits={origin['origin_month']:fit_total_trend(rows[index[origin['origin_month']]-12:index[origin['origin_month']]+1]) for origin in baseline['origins']}
    by_horizon={};common=set(baseline['common_origin_subset']['12']['origins']);common_sections={}
    for horizon in HORIZONS:
        endpoints=[]
        for original in baseline['by_horizon'][str(horizon)]['endpoints']:
            origin=original['origin_month'];fit=fits[origin];predictions={};diagnostics={}
            for method in METHODS:
                closed=original['predicted_stocks_thousands'][method]
                trend=apply_total_trend(closed,initial_total=fit['initial_total'],monthly_increment=fit['monthly_increment'],horizon=horizon)
                for suffix,prediction in (('_closed',closed),('_trend',trend['stocks'])):
                    name=method+suffix;predictions[name]=prediction
                    full=decompose_endpoint(prediction,original['observed_stocks_thousands'])
                    diagnostics[name]={k:full[k] for k in ('raw_signed_error','composition_signed_error','total_component_signed_error','total_mismatch')}
                    diagnostics[name]['max_absolute_reconciliation_residual']=max(map(abs,full['additive_residual']))
            endpoints.append(dict(origin_month=origin,target_month=original['target_month'],horizon_months=horizon,
                observed_stocks_thousands=original['observed_stocks_thousands'],predicted_stocks_thousands=predictions,diagnostics=diagnostics))
        by_horizon[str(horizon)]=dict(**summary(endpoints),endpoints=endpoints)
        common_sections[str(horizon)]=summary([r for r in endpoints if r['origin_month'] in common])
    return dict(schema='institutional-lab/pre-origin-total-trend/v1',total_trend_fits=fits,
        baseline_forecast_report_sha256=hashlib.sha256(json.dumps(baseline,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        by_horizon=by_horizon,common_origin_subset=common_sections,
        held_out_validation_established=False,whole_society_validated=False,
        decomposition='raw signed error = observed-total-matched composition error + forecast-share-allocated total mismatch; observed matching is diagnostic only',
        units='thousands of persons; equal origin/state weighting separately at each horizon',
        estimator_selection='Runner-defined fixed 12-month linear secant chosen after source inspection; no optimization or outcome-based choice.',
        limitations=['Forecast totals use only 13 stock observations ending at origin; no future totals, scope flows or refits inside a forecast path.',
            'This is an algebraic total/composition closure, not identified state-specific arrivals, departures, migration, aging or deaths.',
            'Core composition is unchanged. Composition errors are ex-post observed-total-matched diagnostics, not forecasts or causal transition errors.',
            'Signed decomposition is additive; component MAEs are not additive. Closed versus trend total errors are analytically common across core methods apart from float drift.',
            'All unfavorable cases retained. No heterogeneous-horizon pooled score, IID intervals, causal ranking or prospective validity.',
            'Previously inspected development data, overlapping dependent windows and revised/seasonally adjusted vintage are not a pristine holdout or historical real-time test.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        verification=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(load_rows(path))
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_manifest']=verification;result['source_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(json.dumps({h:r['comparisons'] for h,r in result['by_horizon'].items()},indent=2))

if __name__=='__main__':main()
