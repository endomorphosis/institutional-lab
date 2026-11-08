"""Ex-post total/composition decomposition of unchanged rolling-origin forecasts."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor import STATES, _sum
from institutional_lab.empirical_labor_diagnostics import decompose_endpoint, reconcile_scope_path
from .rolling_origin_evaluate import evaluate as rolling_evaluate, METHODS, HORIZONS
from .evaluate import ROOT, load_rows, aggregate
from .fetch_sources import verify_sources

COMPONENTS=('raw','composition','total_component')


def _summary(records):
    metrics={}
    for method in METHODS:
        metrics[method]={}
        for component in COMPONENTS:
            vectors=[dict(error={'signed_error':row['diagnostics'][method][component+'_signed_error']}) for row in records]
            metrics[method][component]=aggregate(vectors,'error',STATES)
    return dict(origin_count=len(records),origins=[r['origin_month'] for r in records],metrics=metrics,
                adaptive_vs_persistence={component:dict(adaptive_mae=metrics['adaptive'][component]['mae'],
                    persistence_mae=metrics['persistence'][component]['mae'],
                    adaptive_better=metrics['adaptive'][component]['mae']<metrics['persistence'][component]['mae']) for component in ('raw','composition')})


def evaluate(rows):
    original=rolling_evaluate(rows)
    index={row['month']:i for i,row in enumerate(rows)}
    by_horizon={}
    common=set(original['common_origin_subset']['12']['origins'])
    common_sections={}
    for horizon in map(str,HORIZONS):
        endpoints=[]
        for endpoint in original['by_horizon'][horizon]['endpoints']:
            start,end=index[endpoint['origin_month']],index[endpoint['target_month']]
            scope=reconcile_scope_path(rows[start:end+1])
            initial=_sum(tuple(rows[start][s] for s in STATES))
            diagnostics={}
            for method in METHODS:
                diagnostic=decompose_endpoint(endpoint['predicted_stocks_thousands'][method],endpoint['observed_stocks_thousands'])
                drift=_sum((diagnostic['predicted_total'],-initial))
                diagnostic.update(closed_forecast_total_drift=drift,
                    total_mismatch_identity_residual=_sum((diagnostic['total_mismatch'],-drift,
                        scope['cumulative_net_scope'],scope['cumulative_source_reconciliation'])))
                diagnostics[method]=diagnostic
            endpoints.append(dict(origin_month=endpoint['origin_month'],target_month=endpoint['target_month'],
                horizon_months=endpoint['horizon_months'],predicted_stocks_thousands=endpoint['predicted_stocks_thousands'],
                observed_stocks_thousands=endpoint['observed_stocks_thousands'],scope_reconciliation=scope,diagnostics=diagnostics))
        by_horizon[horizon]=dict(**_summary(endpoints),endpoints=endpoints)
        common_sections[horizon]=_summary([r for r in endpoints if r['origin_month'] in common])
    return dict(schema='institutional-lab/rolling-labor-scope-diagnostic/v1',states=STATES,
        units='thousands of people, except dimensionless forecast shares',
        evaluation_role='ex_post_previously_inspected_development_diagnostic_not_forecast',
        forecast_report_sha256=hashlib.sha256(json.dumps(original,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest(),
        forecast_information_set=original['information_set'],
        by_horizon=by_horizon,common_origin_subset=common_sections,
        decomposition='raw signed error = observed-total-matched composition error + forecast-share-allocated total mismatch',
        total_mismatch_identity='forecast total minus observed total = forecast numerical drift - cumulative observed net scope - cumulative source reconciliation',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=[
            'Mass matching consumes the observed future endpoint total; adjusted stocks are ex-post diagnostics, never forecasts.',
            'Composition discrepancy is not an isolated causal transition-model error: state-specific scope flows can change observed composition.',
            'Allocation of total mismatch by forecast shares is a declared accounting convention, not causal attribution.',
            'Signed vector errors add; their MAEs generally do not because cancellation occurs.',
            'Scope includes population controls and other survey-universe adjustments; it is not identified migration, deaths or aging.',
            'Published origin/destination reconciliation residuals remain explicit; no balancing adjustment is fitted away.',
            'Original matrices and forecast paths are unchanged; no future totals or flows enter forecasting.',
            'Previously inspected revised-vintage data and overlapping windows are not a pristine holdout or IID sample; no causal, robustness or prospective validation claim.',
        ])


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
    print(json.dumps({h:r['adaptive_vs_persistence'] for h,r in result['by_horizon'].items()},indent=2))


if __name__=='__main__':main()
