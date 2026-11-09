"""Prequential transition-loss blend, with unchanged comparators and stock scores."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_game import _hash, _jsonable
from .rolling_share_forecast import evaluate as rolling_evaluate
from .transition_brier_diagnostic import evaluate as brier_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def blend_weight(numerator, denominator):
    if type(numerator) not in (int,F) or type(denominator) not in (int,F) or denominator<0:
        raise ValueError('exact numerator and nonnegative denominator required')
    if denominator==0:return F(0)
    optimum=min(F(1),max(F(0),F(numerator)/denominator))
    scaled=1000*optimum;low=scaled.numerator//scaled.denominator
    # Nearest grid point minimizes the quadratic; exact halfway ties go lower.
    index=low+int(scaled-low>F(1,2))
    return F(index,1000)


def evaluate(path):
    rolling=rolling_evaluate(path);scores=brier_evaluate(path)
    origins={r['origin_month']:r for r in rolling['origins']}
    stocks={r['origin_month']:r for r in rolling['by_horizon']['1']['endpoints']}
    training=[];contributions=[];records=[]
    for row in scores['endpoints']:
        origin=origins[row['origin_month']];stock=stocks[row['origin_month']]
        if any(t['target_month']>row['origin_month'] for t in training):raise ValueError('future training outcome')
        numerator=sum((v[0] for v in contributions[-6:]),F(0));denominator=sum((v[1] for v in contributions[-6:]),F(0))
        alpha=blend_weight(numerator,denominator)
        pooled=[[F(v) for v in r] for r in origin['matrices']['expanding_pooled']]
        lagged=[[F(v) for v in r] for r in origin['matrices']['lagged']]
        actual=[[F(v) for v in r] for r in row['observed_transition_rows']]
        matrix=[[p+alpha*(l-p) for p,l in zip(pr,lr)] for pr,lr in zip(pooled,lagged)]
        # Convex fractions can exceed source-input bit caps. Propagation here is
        # one exact step of validated normalized matrices, not a source refit.
        if any(min(r)<0 or sum(r)!=1 for r in matrix):raise ValueError('invalid blended row')
        weights=tuple(map(F,origin['initial_shares']))
        predicted=tuple(sum(weights[i]*matrix[i][j] for i in range(3)) for j in range(3))
        observed=tuple(map(F,stock['observed_shares']))
        excess=sum(sum((matrix[i][j]-actual[i][j])**2 for j in range(3)) for i in range(3))/3
        record=dict(origin_month=row['origin_month'],target_month=row['target_month'],lagged_weight=alpha,
            training_pairs=list(training[-6:]),training_pair_count=len(training[-6:]),training_numerator=numerator,training_denominator=denominator,
            transition_matrix=matrix,one_month_shares=predicted,
            equal_row_excess_brier=dict(online_blend=excess,**{m:F(v['equal_row_mean']['excess_brier']) for m,v in row['models'].items()}),
            stock_total_variation=dict(online_blend=sum(abs(a-b) for a,b in zip(predicted,observed))/2,**{m:F(v) for m,v in stock['total_variation'].items()}))
        records.append(record)
        # Update only after the current prediction; its outcome can first train
        # the following origin. Common observed-distribution Brier term cancels.
        addition_n=sum((lagged[i][j]-pooled[i][j])*(actual[i][j]-pooled[i][j]) for i in range(3) for j in range(3))/3
        addition_d=sum((lagged[i][j]-pooled[i][j])**2 for i in range(3) for j in range(3))/3
        contributions.append((addition_n,addition_d))
        training.append(dict(origin_month=row['origin_month'],target_month=row['target_month']))
    summary={metric:{m:sum(r[metric][m] for r in records)/len(records) for m in records[0][metric]}
        for metric in ('equal_row_excess_brier','stock_total_variation')}
    return _jsonable(dict(schema='institutional-lab/online-transition-blend/v1',rolling_report_hash=_hash(rolling),brier_report_hash=_hash(scores),
        endpoints=records,summary=summary,held_out_validation_established=False,whole_society_validated=False,
        limitations=['Lagged weight minimizes the most recent up-to-six available past pairs of equal-row excess Brier on the fixed 0.001-spaced convex pooled/lagged weight grid (1001 candidates); exact halfway ties choose lower lagged weight. Past matrices remain as actually available at their origins; not refitted with future rows.',
            'Evaluation begins Dec2022. With no past scored pairs or zero contrast curvature use pooled (weight zero); ties use that same deterministic fallback.',
            'No current target outcome enters its weight. The method and objective were designed after inspecting this revised-vintage development sample, so this is not prospective or pristine holdout validation.',
            'Stock TV is separately retained; optimizing transition discrepancy need not improve aggregate stock predictions. Neither metric identifies causal institutional performance.',
            'Rounded empirical transition rows and origin stocks have differing populations; no individual calibration, uncertainty interval or whole-society claim. Existing defaults unchanged.']))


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
