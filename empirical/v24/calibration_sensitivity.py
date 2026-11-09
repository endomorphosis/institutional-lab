"""Pre-origin pooled-window sensitivity propagated into conditional institutions."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.empirical_labor_exit_bridge import evaluate_labor_exit
from institutional_lab.empirical_exit_finite_support import evaluate_finite_support_exit
from institutional_lab.empirical_institutional_revision import DirectPVGame, revision_assessment
from empirical.v22.evaluate import ROOT,TRAIN,CORE,STATES,load_rows
from empirical.v22.fetch_sources import verify_sources
from empirical.v23.ingest import verify as verify_capacity

WINDOWS=(12,18,24)


def fit_window(path,months):
    if type(months) is not int or months not in WINDOWS:
        raise ValueError('window must be one of exact integer 12, 18, 24')
    load_rows(path)
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    calendar=TRAIN[-months:];training=[r for r in rows if r['month'] in calendar]
    if tuple(r['month'] for r in training)!=calendar:raise ValueError('contiguous pre-origin training calendar required')
    for row in training:
        for key in CORE:
            if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',row[key]) is None:
                raise ValueError('training core masses require bounded plain decimals')
    cells={key:sum((F(row[key]) for row in training),F(0)) for key in CORE}
    exposures=tuple(sum(cells[s+t] for t in STATES) for s in STATES)
    if min(exposures)<=0:raise ValueError('positive origin exposures required')
    matrix=tuple(tuple(cells[s+t]/exposures[i] for t in STATES) for i,s in enumerate(STATES))
    return matrix,_jsonable(dict(training_months=calendar,forecast_origin='2023-12',
        source_core_rows_sha256=_hash([{k:r[k] for k in ('month',)+CORE} for r in training]),
        pooled_core_mass_thousands=cells,origin_exposure_thousands=exposures,matrix=matrix,
        interpretation='Exact normalization of rounded decimal survey masses, not exact population probabilities; pooled model only'))


def assessment(path,profile):
    fits={}
    for window in WINDOWS:
        matrix,fit=fit_window(path,window);cases={}
        for name,slots,allowed in (('departure_blocked',1000,False),('slot_limited',100,True),('ample_slots',1000,True)):
            bridge=evaluate_labor_exit(profile,transition_matrix=matrix,initial_state_shares=(F(3,5),F(1,20),F(7,20)),
                net_rewards=(6,1,2),discount=F(19,20),horizon=12,low_demand_share=F(2,5),high_demand_share=F(4,5),
                adult_equivalent_mass=1000,moving_cost_usd=500,slots=slots,extraction_gain_pv=1000,
                departure_allowed=allowed,assume_cps_transitions_transfer=True,assume_emergency_capacity_transfers=True)
            values=tuple(map(F,bridge['labor_value_calculation']['state_owner_pv']))
            support=evaluate_finite_support_exit(profile,state_values=values,state_shares=tuple(map(F,bridge['initial_state_shares'])),
                **{k:F(v) for k,v in bridge['scenario'].items()},departure_allowed=allowed,assume_emergency_capacity_transfers=True)
            endpoints={}
            for i,endpoint in enumerate(('lower','upper')):
                revision=revision_assessment(DirectPVGame(F(support['net_owner_loss_pv'][i])/1000,g=1))
                endpoints[endpoint]=dict(revision_assay_sha256=_hash(revision),
                    attainable_witness_sha256=_hash(support['witnesses'][endpoint]),
                    mean_honor_strategy_fraction=revision['mean_honor_strategy_fraction'],
                    stationary_distribution_approx=[float(F(v)) for v in revision['stationary']],
                    parameters=revision['parameters'],N=revision['N'],mutation=revision['mutation'])
            cases[name]=dict(classification=support['classification'],net_owner_loss_pv=support['net_owner_loss_pv'],
                finite_support_assay_sha256=_hash(support),labor_outer_bridge_sha256=_hash(bridge),
                scenario=bridge['scenario'],departure_allowed=allowed,endpoints=endpoints)
        fits[f'pooled_{window}']=dict(fit=fit,state_owner_pv=list(map(str,values)),
            state_shares=bridge['initial_state_shares'],net_rewards=['6','1','2'],discount='19/20',horizon=12,cases=cases)
    sensitivity={}
    for environment in next(iter(fits.values()))['cases']:
        classifications={name:fit['cases'][environment]['classification'] for name,fit in fits.items()}
        endpoints={}
        for endpoint in ('lower','upper'):
            values={name:F(fit['cases'][environment]['endpoints'][endpoint]['mean_honor_strategy_fraction']) for name,fit in fits.items()}
            lo,hi=min(values.values()),max(values.values())
            endpoints[endpoint]=dict(minimum_approx=float(lo),maximum_approx=float(hi),
                minimizing_fit_ids=[k for k,v in values.items() if v==lo],maximizing_fit_ids=[k for k,v in values.items() if v==hi])
        sensitivity[environment]=dict(classifications=classifications,
            same_classification_across_tested_windows=len(set(classifications.values()))==1,
            endpoint_mean_honor_sensitivity=endpoints)
    return dict(schema='institutional-lab/calibration-institutional-sensitivity/v1',fits=fits,sensitivity=sensitivity,
        capacity_profile_sha256=_hash(profile),whole_society_validated=False,calendar_time_calibrated=False,
        assumptions=['Only pooled pre-origin training window varies: 12/18/24 months ending December 2023. No 2024 outcomes select fits.',
            'Initial E/U/N shares, net rewards, discount, horizon, nested demand, relocation cost and gain fixed across all fits.',
            'CPS transitions transported to synthetic cohort; SHED emergency capacity transported to relocation. No common-population joint is identified.',
            'Signed already-discounted loss and gain normalized by same 1000 adult-equivalent mass; direct PV mapping has no second discount.',
            'Revision N=4, mutation=1/100, L=10, B=1, S=0, offset=20 fixed. Payoffs decision-date PV per adult-equivalent; strategy updates not months.',
            'Fixed external capacity is not jointly cleared; repeated strategy comparisons are not repeated fiscal cash-flow charges.'],
        limitations=['Descriptive sensitivity across runner-defined pooled fits, not confidence/credible/causal bounds, probabilistic averaging or out-of-sample robustness.',
            'All source data already inspected and revised-vintage. Adaptive-window sensitivity is deliberately excluded rather than rationalizing float estimates.',
            'Classification agreement covers only these three windows and stipulated assumptions, not model validity. Strict restraint describes the one-shot owner exit-payoff inequality, not observed behavior or stationary all-H.',
            'Loss endpoints and stationary summaries are stress scenarios; they do not bound stationary uncertainty.',
            'All exact arithmetic is reused unchanged. Stationary distributions displayed as binary64 approximations; exact revision hashes enable reproduction.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        labor=verify_sources();capacity=verify_capacity();path=ROOT/'sources/monthly.csv'
        result=assessment(path,load_capacity_profile())
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=labor,capacity=capacity,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result['sensitivity'],indent=2))

if __name__=='__main__':main()
