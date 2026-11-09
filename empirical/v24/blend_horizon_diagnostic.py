"""Frozen-origin multi-horizon forecasts from the one-step-trained blend."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.shared_exit_game import _exact
from institutional_lab.empirical_exit_game import _hash, _jsonable
from .online_transition_blend import evaluate as blend_evaluate
from .rolling_share_forecast import evaluate as rolling_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def propagate_blend(initial, matrix, horizon):
    """Bounded derived-rational propagation; does not relax source-input guards."""
    initial=_distribution(initial)
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three derived matrix rows required')
    matrix=tuple(_distribution(row) for row in matrix)
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon in 0..12 required')
    result=initial
    for _ in range(horizon):
        result=tuple(_exact(sum(result[i]*matrix[i][j] for i in range(3)),'derived forecast',12000) for j in range(3))
        if min(result)<0 or sum(result)!=1:raise ValueError('forecast conservation failure')
    return result


def summarize(records):
    return dict(origin_count=len(records),origins=[r['origin_month'] for r in records],
        mean_total_variation={m:sum(r['total_variation'][m] for r in records)/len(records) for m in records[0]['total_variation']},
        blend_vs_persistence=dict(wins=sum(r['total_variation']['online_blend']<r['total_variation']['persistence'] for r in records),
            ties=sum(r['total_variation']['online_blend']==r['total_variation']['persistence'] for r in records),
            losses=sum(r['total_variation']['online_blend']>r['total_variation']['persistence'] for r in records)))


def evaluate(path):
    base=rolling_evaluate(path);learned=blend_evaluate(path)
    blends={r['origin_month']:r for r in learned['endpoints']};origins={r['origin_month']:r for r in base['origins']};by_horizon={}
    for h,group in base['by_horizon'].items():
        records=[]
        for r in group['endpoints']:
            b=blends[r['origin_month']]
            initial=tuple(map(F,origins[r['origin_month']]['initial_shares']));matrix=tuple(tuple(map(F,row)) for row in b['transition_matrix'])
            predicted=propagate_blend(initial,matrix,int(h));observed=tuple(map(F,r['observed_shares']))
            records.append(dict(origin_month=r['origin_month'],target_month=r['target_month'],lagged_weight=b['lagged_weight'],
                training_pairs=b['training_pairs'],blend_forecast_shares=predicted,observed_shares=observed,
                total_variation=dict(online_blend=sum(abs(a-b) for a,b in zip(predicted,observed))/2,**{m:F(v) for m,v in r['total_variation'].items()})))
        by_horizon[h]=dict(summary=summarize(records),endpoints=records)
    common={r['origin_month'] for r in by_horizon['12']['endpoints']}
    return _jsonable(dict(schema='institutional-lab/blend-horizon-development/v1',rolling_report_hash=_hash(base),blend_report_hash=_hash(learned),by_horizon=by_horizon,
        common_origin_subset={h:summarize([r for r in group['endpoints'] if r['origin_month'] in common]) for h,group in by_horizon.items()},
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Blend weights are trained only on completed past one-month transition pairs; no horizon-specific tuning or use of current/future target outcomes.',
            'Each origin freezes its matrix for the entire horizon. Later learned weights and intermediate actual stocks never update that origin forecast.',
            'The six-pair window/.001 weight grid are inherited post-inspection arithmetic choices, not validated optimal hyperparameters.',
            'All horizons and the common thirteen-origin subset retained. Overlapping endpoints/training data are dependent; no pooled multi-horizon significance claim.',
            'Closed-core propagation on revised-vintage inspected stocks; no external-universe correction, individual calibration, new holdout or causal society evidence.']))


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
