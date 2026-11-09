"""Exact rolling-origin normalized-stock-share development evaluation."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from institutional_lab.cohort_share_forecast import forecast_shares
from institutional_lab.empirical_exit_game import _hash,_jsonable
from empirical.v22.evaluate import ROOT,MONTHS,CORE,STATES,load_rows
from empirical.v22.fetch_sources import verify_sources

HORIZONS=(1,3,6,12)
METHODS=('expanding_pooled','lagged','persistence')


def evaluate(path):
    load_rows(path)
    with Path(path).open(newline='') as stream:raw=list(csv.DictReader(stream))
    rows=[]
    for r in raw:
        row={'month':r['month']}
        for key in STATES+CORE:
            if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',r[key]) is None:raise ValueError('bounded plain nonnegative decimal stocks/core masses required')
            row[key]=F(r[key])
        if sum(row[s] for s in STATES)<=0:raise ValueError('positive stock total required')
        rows.append(row)
    def fit(training):
        mass=[[sum((r[s+t] for r in training),F(0)) for t in STATES] for s in STATES]
        if any(sum(row)<=0 for row in mass):raise ValueError('positive origin core exposure required')
        return tuple(tuple(v/sum(row) for v in row) for row in mass)
    def shares(row):
        total=sum(row[s] for s in STATES)
        return tuple(row[s]/total for s in STATES)
    by_horizon={h:[] for h in HORIZONS};origins=[]
    for index in range(12,len(rows)-1):
        training=rows[1:index+1];initial=shares(rows[index])
        matrices={'expanding_pooled':fit(training),'lagged':fit([rows[index]]),'persistence':((1,0,0),(0,1,0),(0,0,1))}
        origins.append(dict(origin_month=rows[index]['month'],training_months=[r['month'] for r in training],initial_shares=initial,
            matrices=matrices,training_core_sha256=_hash([{key:r[key] for key in ('month',)+CORE} for r in training])))
        for h in HORIZONS:
            if index+h>=len(rows):continue
            observed=shares(rows[index+h]);predictions={name:forecast_shares(initial,matrix,h) for name,matrix in matrices.items()}
            errors={name:sum((abs(a-b) for a,b in zip(predicted,observed)),F(0))/2 for name,predicted in predictions.items()}
            by_horizon[h].append(dict(origin_month=rows[index]['month'],target_month=rows[index+h]['month'],observed_shares=observed,predicted_shares=predictions,total_variation=errors))
    def summary(records):
        n=len(records)
        means={name:sum((r['total_variation'][name] for r in records),F(0))/n for name in METHODS}
        comparisons={}
        for name in METHODS[:-1]:
            delta=[r['total_variation'][name]-r['total_variation']['persistence'] for r in records]
            comparisons[name]=dict(mean_tv_difference=sum(delta,F(0))/n,wins=sum(v<0 for v in delta),ties=sum(v==0 for v in delta),losses=sum(v>0 for v in delta))
        return dict(origin_count=n,origins=[r['origin_month'] for r in records],mean_total_variation=means,versus_persistence=comparisons)
    common={r['origin_month'] for r in by_horizon[12]}
    return _jsonable(dict(schema='institutional-lab/rolling-share-forecast/v1',states=STATES,horizons=HORIZONS,
        evaluation_role='exploratory_previously_inspected_development_not_holdout',origins=origins,
        by_horizon={str(h):dict(summary=summary(records),endpoints=records) for h,records in by_horizon.items()},
        common_origin_subset={str(h):summary([r for r in records if r['origin_month'] in common]) for h,records in by_horizon.items()},
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['All source periods already inspected and revised-vintage; not a new holdout, prospective forecast or regime-robustness test.',
                     'Origin-specific matrices and initial shares freeze at each origin; no target observations update that origin forecast.',
                     'Overlapping windows and reused stocks are dependent; wins/losses are descriptive, not independent trials or p-values.',
                     'Shares normalize away observed total changes, but omitted external-universe mechanisms still affect composition. TV is not stock-level MAE.',
                     'Different horizons use different eligible origins; common-origin summaries retain the same13 origins. No pooled heterogeneous-horizon score or tuning.',
                     'Exact arithmetic prevents numerical error, not structural error; no causal or whole-society validation.']))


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
