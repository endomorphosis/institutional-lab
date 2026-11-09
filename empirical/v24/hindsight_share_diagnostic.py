"""Future-row closed-path diagnostic, explicitly not a usable forecast."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.shared_exit_game import _exact
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .rolling_share_forecast import evaluate as rolling_evaluate,HORIZONS
from empirical.v22.evaluate import ROOT,CORE,STATES
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    baseline=rolling_evaluate(path)  # validates complete calendar and bounded decimals
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    index={r['month']:i for i,r in enumerate(rows)}
    monthly={}
    for row in rows:
        cells=[[F(row[s+t]) for t in STATES] for s in STATES]
        if any(sum(r)<=0 for r in cells):raise ValueError('positive monthly core origin exposures required')
        monthly[row['month']]=tuple(tuple(_exact(v/sum(r),'transition probability',32) for v in r) for r in cells)
    endpoints={h:[] for h in HORIZONS}
    for origin in baseline['origins']:
        start=index[origin['origin_month']];shares=tuple(map(F,origin['initial_shares']));used=[]
        for step in range(1,min(12,len(rows)-1-start)+1):
            row=rows[start+step];used.append({key:row[key] for key in ('month',)+CORE})
            matrix=monthly[row['month']]
            shares=tuple(_exact(sum((shares[i]*matrix[i][j] for i in range(3)),F(0)),'propagated share',12000) for j in range(3))
            if min(shares)<0 or sum(shares)!=1:raise ValueError('share conservation failure')
            if step not in HORIZONS:continue
            record=next(r for r in baseline['by_horizon'][str(step)]['endpoints'] if r['origin_month']==origin['origin_month'])
            frozen=tuple(map(F,record['predicted_shares']['expanding_pooled']));observed=tuple(map(F,record['observed_shares']))
            timing=tuple(a-b for a,b in zip(frozen,shares));remaining=tuple(a-b for a,b in zip(shares,observed))
            total=tuple(a-b for a,b in zip(frozen,observed));residual=tuple(total[i]-timing[i]-remaining[i] for i in range(3))
            if any(residual):raise ValueError('signed diagnostic decomposition failure')
            endpoints[step].append(dict(origin_month=origin['origin_month'],target_month=row['month'],
                future_core_months=[r['month'] for r in used],future_core_rows_sha256=_hash(used),
                frozen_pooled_shares=frozen,hindsight_monthly_shares=shares,observed_shares=observed,
                frozen_minus_hindsight=timing,hindsight_minus_observed=remaining,frozen_minus_observed=total,reconciliation_residual=residual,
                total_variation=dict(frozen_pooled=F(record['total_variation']['expanding_pooled']),hindsight_monthly=sum(map(abs,remaining))/2,
                    persistence=F(record['total_variation']['persistence'])),
                frozen_hindsight_distance=sum(map(abs,timing))/2))
    def summary(records):
        n=len(records)
        return dict(origin_count=n,origins=[r['origin_month'] for r in records],
            mean_total_variation={method:sum((r['total_variation'][method] for r in records),F(0))/n for method in ('frozen_pooled','hindsight_monthly','persistence')},
            hindsight_vs_frozen_wins=sum(r['total_variation']['hindsight_monthly']<r['total_variation']['frozen_pooled'] for r in records),
            hindsight_vs_persistence_wins=sum(r['total_variation']['hindsight_monthly']<r['total_variation']['persistence'] for r in records))
    common={r['origin_month'] for r in endpoints[12]}
    return _jsonable(dict(schema='institutional-lab/hindsight-share-diagnostic/v1',evaluation_role='hindsight_diagnostic_not_forecast_or_holdout',
        by_horizon={str(h):dict(summary=summary(records),endpoints=records) for h,records in endpoints.items()},
        common_origin_subset={str(h):summary([r for r in records if r['origin_month'] in common]) for h,records in endpoints.items()},
        forecast_valid=False,held_out_validation_established=False,whole_society_validated=False,
        limitations=['Hindsight path uses future outcome-month marginal transition rows that were unavailable at its origin. It is not an implementable forecast or fair competing model.',
                     'Both paths are closed normalized-share paths. Actual monthly core rows condition on represented-universe exposures, not necessarily prior stock counts.',
                     'Signed identity is arithmetic, not causal attribution to stationarity, scope, survey error or any mechanism. Absolute/TV errors do not add.',
                     'Monthly rows are survey-estimated revised-vintage values, not ground-truth individual transitions. No parameter uncertainty or source authentication beyond retained integrity.',
                     'Previously inspected development data and overlapping windows, not independent trials, holdout evidence or society validation.']))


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
