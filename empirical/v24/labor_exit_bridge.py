"""Verified-source conditional labor-value/exit stress scenarios, not regime ranks."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
import re
from pathlib import Path
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_labor_exit_bridge import evaluate_labor_exit
from empirical.v22.evaluate import ROOT as LABOR_ROOT,TRAIN,CORE,STATES,load_rows
from empirical.v22.fetch_sources import verify_sources
from empirical.v23.ingest import verify as verify_capacity


def fit_exact_core(path):
    # Existing loader validates complete retained schema, dates and numeric fields.
    load_rows(path)
    with Path(path).open(newline='') as stream:rows=list(csv.DictReader(stream))
    training=[r for r in rows if r['month'] in TRAIN]
    if tuple(r['month'] for r in training)!=TRAIN:raise ValueError('exact training calendar required')
    # Never let a tiny scientific exponent construct an enormous Fraction.
    # Retained source uses plain finite decimals; exact parser has a fixed budget.
    for row in training:
        for key in CORE:
            if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',row[key]) is None:
                raise ValueError('core mass must be bounded plain decimal (10 integer,6 fractional digits)')
    cells={key:sum((F(row[key]) for row in training),F(0)) for key in CORE}
    exposures=tuple(sum(cells[s+t] for t in STATES) for s in STATES)
    if any(v<=0 for v in exposures):raise ValueError('positive exact core exposures required')
    matrix=tuple(tuple(cells[s+t]/exposures[i] for t in STATES) for i,s in enumerate(STATES))
    return matrix,dict(training_months=TRAIN,origin_exposure_thousands=tuple(map(str,exposures)),
                       interpretation='Exact rational normalization of published rounded decimal survey masses, not exact underlying population probabilities')


def assessment(labor_path,capacity_profile):
    matrix,fit=fit_exact_core(labor_path)
    identity=((1,0,0),(0,1,0),(0,0,1));cases={}
    for method,p in (('fitted_core',matrix),('identity_persistence',identity)):
        cases[method]={}
        for name,slots,allowed in (('departure_blocked',1000,False),('slot_limited',100,True),('ample_slots',1000,True)):
            cases[method][name]=evaluate_labor_exit(capacity_profile,transition_matrix=p,
                initial_state_shares=(F(3,5),F(1,20),F(7,20)),net_rewards=(6,1,2),discount=F(19,20),horizon=12,
                low_demand_share=F(2,5),high_demand_share=F(4,5),adult_equivalent_mass=1000,
                moving_cost_usd=500,slots=slots,extraction_gain_pv=1000,departure_allowed=allowed,
                assume_cps_transitions_transfer=True,assume_emergency_capacity_transfers=True)
    return dict(schema='institutional-lab/labor-exit-stress-assessment/v1',exact_labor_fit=fit,cases=cases,
        interpretation='Runner-defined conditional stress scenarios after data inspection; not empirical fiscal calibration, causal regime comparison or model selection',
        scenarios_held_fixed='same synthetic shares, NET rewards, demand, relocation cost, discount, horizon and gain across labor matrices; only permission/slots vary across exit environments',
        no_probabilistic_model_averaging=True,whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=LABOR_ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        labor_proof=verify_sources();capacity_proof=verify_capacity();path=LABOR_ROOT/'sources/monthly.csv'
        result=assessment(path,load_capacity_profile())
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=labor_proof,capacity=capacity_proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({method:{name:case['outer_envelope_classification'] for name,case in cases.items()} for method,cases in result['cases'].items()},indent=2))


if __name__=='__main__':main()
