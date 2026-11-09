"""Origin-only anchored share trend benchmark on inspected development data."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.share_trend_forecast import forecast_share_trend
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .rolling_share_forecast import evaluate as rolling_evaluate,HORIZONS
from empirical.v22.evaluate import ROOT,STATES
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    original=rolling_evaluate(path)
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    index={r['month']:i for i,r in enumerate(rows)}
    def shares(row):
        values=tuple(F(row[s]) for s in STATES);return tuple(v/sum(values) for v in values)
    fits={};endpoints={h:[] for h in HORIZONS}
    for origin in original['origins']:
        month=origin['origin_month'];i=index[month];training=rows[i-12:i+1];history=tuple(shares(r) for r in training)
        fit=forecast_share_trend(history,0)
        fits[month]=dict(training_months=[r['month'] for r in training],training_stock_rows_sha256=_hash([{k:r[k] for k in ('month',)+STATES} for r in training]),monthly_slope=fit['monthly_slope'],initial_shares=fit['initial_shares'])
        for h in HORIZONS:
            records=original['by_horizon'][str(h)]['endpoints'];record=next((r for r in records if r['origin_month']==month),None)
            if record is None:continue
            forecast=forecast_share_trend(history,h);observed=tuple(map(F,record['observed_shares']))
            error=sum((abs(F(a)-b) for a,b in zip(forecast['forecast_shares'],observed)),F(0))/2
            endpoints[h].append(dict(origin_month=month,target_month=record['target_month'],observed_shares=observed,trend=forecast,
                total_variation=dict(share_trend=error,persistence=F(record['total_variation']['persistence']),expanding_pooled=F(record['total_variation']['expanding_pooled']))))
    def summary(records):
        n=len(records)
        return dict(origin_count=n,origins=[r['origin_month'] for r in records],projection_count=sum(r['trend']['projection_applied'] for r in records),
            mean_total_variation={m:sum((r['total_variation'][m] for r in records),F(0))/n for m in ('share_trend','persistence','expanding_pooled')},
            comparisons={m:dict(wins=sum(r['total_variation']['share_trend']<r['total_variation'][m] for r in records),ties=sum(r['total_variation']['share_trend']==r['total_variation'][m] for r in records),losses=sum(r['total_variation']['share_trend']>r['total_variation'][m] for r in records)) for m in ('persistence','expanding_pooled')})
    common={r['origin_month'] for r in endpoints[12]}
    return _jsonable(dict(schema='institutional-lab/rolling-share-trend/v1',evaluation_role='exploratory_previously_inspected_development_not_holdout',fits=fits,
        by_horizon={str(h):dict(summary=summary(records),endpoints=records) for h,records in endpoints.items()},
        common_origin_subset={str(h):summary([r for r in records if r['origin_month'] in common]) for h,records in endpoints.items()},
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Uses only 13 stock observations ending at each origin. Window and anchored OLS rule are runner-declared after source inspection, not tuned within this runner.',
                     'Simplex projection is a numerical closure, not identified transition, scope or demographic dynamics. It may activate on other inputs.',
                     'Revised-vintage data, seasonal adjustment and prior inspection prevent pristine holdout or real-time claims. Overlapping windows are dependent.',
                     'All horizons/origins and unfavorable scores retained; no heterogeneous-horizon headline or causal/whole-society validation.']))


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
