"""Nested pre-origin interpolation selection on inspected rolling CPS data."""
import argparse
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor import STATES,forecast_closed
from institutional_lab.empirical_labor_adaptive import fit_adaptive
from institutional_lab.empirical_labor_blend import ALPHAS,blend_matrix,select_alpha
from .rolling_origin_evaluate import evaluate as rolling_evaluate,HORIZONS
from .evaluate import ROOT,load_rows,errors,aggregate
from .fetch_sources import verify_sources

METHODS=('selected_blend','adaptive','persistence')


def select_at_origin(rows,index):
    """Rows are validated by outer evaluator; each training slice excludes target."""
    if type(index) is not int or not 12<=index<len(rows)-1:raise ValueError('eligible outer index required')
    details=[];losses=[[] for _ in ALPHAS]
    for inner in range(index-6,index):
        training=rows[1:inner+1]
        fit=fit_adaptive(training,forecast_month=rows[inner+1]['month'],half_life_months=12.)
        initial=tuple(rows[inner][s] for s in STATES);observed=tuple(rows[inner+1][s] for s in STATES)
        candidates=[]
        for position,alpha in enumerate(ALPHAS):
            prediction=forecast_closed(initial,blend_matrix(fit['matrix'],alpha),1)['months'][0]['stocks']
            score=errors(prediction,observed)['mae'];losses[position].append(score)
            candidates.append(dict(alpha=alpha,predicted_stocks_thousands=prediction,stock_mae=score))
        details.append(dict(inner_origin=rows[inner]['month'],target_month=rows[inner+1]['month'],
            training_start=training[0]['month'],training_end=training[-1]['month'],training_month_count=len(training),
            initial_stocks_thousands=initial,observed_target_stocks_thousands=observed,adaptive_matrix=fit['matrix'],candidates=candidates))
    scores=[sum(values)/len(values) for values in losses]
    return dict(**select_alpha(scores),candidate_scores=[dict(alpha=a,mean_stock_mae=s) for a,s in zip(ALPHAS,scores)],inner_origins=details)


def summary(records):
    metrics={method:aggregate(records,method,STATES) for method in METHODS}
    return dict(origin_count=len(records),origins=[r['origin_month'] for r in records],metrics=metrics,
        comparisons={method:dict(selected_mae=metrics['selected_blend']['mae'],reference_mae=metrics[method]['mae'],
            selected_lower_mae=metrics['selected_blend']['mae']<metrics[method]['mae']) for method in ('adaptive','persistence')})


def evaluate(rows):
    baseline=rolling_evaluate(rows);by_horizon={h:[] for h in HORIZONS};selections={}
    index={r['month']:i for i,r in enumerate(rows)}
    original_endpoints={(r['origin_month'],h):r for h in HORIZONS for r in baseline['by_horizon'][str(h)]['endpoints']}
    for origin in baseline['origins']:
        month=origin['origin_month'];i=index[month];selection=select_at_origin(rows,i)
        matrix=blend_matrix(origin['matrices']['adaptive'],selection['selected_alpha'])
        selection['outer_adaptive_matrix']=origin['matrices']['adaptive'];selection['selected_matrix']=matrix
        selections[month]=selection
        forecasts=forecast_closed(origin['initial_stocks_thousands'],matrix,max(origin['eligible_horizons']))
        for h in origin['eligible_horizons']:
            old=original_endpoints[month,h];observed=old['observed_stocks_thousands']
            predictions=dict(selected_blend=forecasts['months'][h-1]['stocks'],
                adaptive=old['predicted_stocks_thousands']['adaptive'],persistence=old['predicted_stocks_thousands']['persistence'])
            record=dict(origin_month=month,target_month=old['target_month'],horizon_months=h,selected_alpha=selection['selected_alpha'],
                observed_stocks_thousands=observed,predicted_stocks_thousands=predictions)
            record.update({m:errors(p,observed) for m,p in predictions.items()});by_horizon[h].append(record)
    common={r['origin_month'] for r in by_horizon[12]}
    return dict(schema='institutional-lab/nested-labor-blend/v1',selections=selections,
        selected_alpha_counts={str(a):sum(s['selected_alpha']==a for s in selections.values()) for a in ALPHAS},
        by_horizon={str(h):dict(**summary(by_horizon[h]),endpoints=by_horizon[h]) for h in HORIZONS},
        common_origin_subset={str(h):summary([r for r in by_horizon[h] if r['origin_month'] in common]) for h in HORIZONS},
        baseline_report_sha256=hashlib.sha256(json.dumps(baseline,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        grid=ALPHAS,half_life_months=12.,inner_origins_per_outer=6,
        tie_rule='Equal computed binary64 mean scores tie toward smaller alpha; no tolerance, rounding or future outcome tie-break.',
        selection_rule='Equal-weight one-step stock MAE over six previous origins; target at most outer origin. One selected alpha frozen across all outer horizons.',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Runner-defined grid/window after source inspection, not preregistered or a new holdout. Nested chronology does not erase prior inspection.',
            'Current revised seasonally adjusted source vintage may embed later revisions; not historical real-time forecasting.',
            'Alpha is interpolation strength, not identified causal transition intensity; it can compensate for omitted scope/composition mechanisms.',
            'All paths remain closed-core; no future stocks reset paths, no total trend closure, no state-specific entrant model.',
            'Overlapping origins are dependent; no IID intervals, causal regime ranking, prospective or whole-society validity claim.'],
        units='stocks/MAEs in thousands of people; equal state and origin weights within each horizon')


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
    print(json.dumps(dict(counts=result['selected_alpha_counts'],metrics={h:r['comparisons'] for h,r in result['by_horizon'].items()}),indent=2))

if __name__=='__main__':main()
