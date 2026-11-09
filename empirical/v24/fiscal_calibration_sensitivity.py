"""Pre-origin labor-window choices propagated through actual relocation and fiscal risk."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from institutional_lab.labor_exit_fiscal_moments import fiscal_moment_distribution
from institutional_lab.empirical_exit_game import _hash,_jsonable
from .calibration_sensitivity import fit_window,WINDOWS
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def _extrema(values):
    converted={k:F(v) for k,v in values.items()};lo=min(converted.values());hi=max(converted.values())
    return dict(minimum=str(lo),maximum=str(hi),minimizing_fit_ids=[k for k,v in converted.items() if v==lo],maximizing_fit_ids=[k for k,v in converted.items() if v==hi])


def assessment(path):
    fits={}
    specifications=[]
    for window in WINDOWS:
        matrix,fit=fit_window(path,window);specifications.append((f'pooled_{window}',matrix,fit))
    specifications.append(('identity_benchmark',((1,0,0),(0,1,0),(0,0,1)),dict(interpretation='Identity physical evolution AND identity-consistent valuation beliefs; diagnostic benchmark, not included in pooled-window extrema.')))
    for name,matrix,fit in specifications:
        values=labor_owner_values(matrix,(6,1,2),F(19,20),12)['state_owner_pv']
        residents=[dict(id='o0_U',owner=0,owner_pv=values[1],affordable=True,demand_H=False,demand_D=True,priority=0),
                   dict(id='o1_E',owner=1,owner_pv=values[0],affordable=True,demand_H=False,demand_D=True,priority=1)]
        cases={}
        for capacity in (0,1,2):
            result=fiscal_moment_distribution(residents,initial_labor_states={'o0_U':'U','o1_E':'E'},labor_matrix=matrix,
                net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,destination_capacity=capacity,gains_per_resident=(40,40),ticks=3)
            ledger=result['fiscal_ledger'];moments=result['fiscal_total_moments']
            cases[str(capacity)]=dict(full_assay_sha256=_hash(result),input_sha256=result['input_sha256'],
                per_resident_moved_probability=result['per_resident_moved_probability'],
                destination_occupancy_distribution=result['destination_occupancy_distribution'],expected_origin_counts=result['expected_origin_counts'],
                expected_discounted_extraction_gain=ledger['expected_discounted_extraction_gain'],
                expected_discounted_net_receipts=ledger['expected_discounted_net_receipts'],expected_discounted_total=ledger['expected_discounted_total'],
                covariance_matrix=moments['covariance_matrix'],aggregate_total_variance=moments['aggregate_total_variance'])
        fits[name]=dict(fit=fit,matrix=_jsonable(matrix),state_owner_values=_jsonable(values),cases=cases)
    pooled=[f'pooled_{window}' for window in WINDOWS];summary={}
    for capacity in ('0','1','2'):
        def collect(extractor):return _extrema({name:extractor(fits[name]['cases'][capacity]) for name in pooled})
        summary[capacity]=dict(per_resident_moved_probability={rid:collect(lambda c:c['per_resident_moved_probability'][rid]) for rid in ('o0_U','o1_E')},
            expected_discounted_extraction_gain=[collect(lambda c,i=i:c['expected_discounted_extraction_gain'][i]) for i in (0,1)],
            expected_discounted_net_receipts=[collect(lambda c,i=i:c['expected_discounted_net_receipts'][i]) for i in (0,1)],
            expected_discounted_total=[collect(lambda c,i=i:c['expected_discounted_total'][i]) for i in (0,1)],
            covariance_matrix=[[collect(lambda c,i=i,j=j:c['covariance_matrix'][i][j]) for j in (0,1)] for i in (0,1)],
            aggregate_total_variance=collect(lambda c:c['aggregate_total_variance']))
    forecast_evidence=ROOT.parent.parent/'validation/empirical_labor_window_sensitivity/development.json'
    return dict(schema='institutional-lab/coupled-fiscal-calibration-sensitivity/v1',fits=fits,pooled_window_extrema=summary,
        prior_forecast_evidence=dict(path='validation/empirical_labor_window_sensitivity/development.json',sha256=hashlib.sha256(forecast_evidence.read_bytes()).hexdigest(),
            scope='Previously inspected December 2023 single-origin endpoint evaluation: tested pooled/adaptive windows lost to persistence at h6/h12. Not annual-average errors or a new holdout; no recomputation or tuning here.'),
        fixed_assumptions=dict(initial_labor_states={'o0_U':'U','o1_E':'E'},net_rewards=[6,1,2],discount='19/20',initial_horizon=12,valuation_mode='rolling',
            gains_per_current_resident=[40,40],epsilon='1/10',initial_profile='HH',ticks=3,capacities=[0,1,2],independent_survivor_labor=True),
        limitations=['Only pre-origin pooled 12/18/24-month fits through December 2023 vary; no 2024 outcomes choose fits or parameters.',
            'Both physical evolution and valuation beliefs use each fit consistently. Identity likewise changes BOTH; unlike prior frozen-evolution-only diagnostics.',
            'Identity is excluded from calibration-window extrema. Extrema retain exact ties and are descriptive, not confidence/credible bounds or model averaging.',
            'Entrywise extrema need not describe one coherent covariance matrix, joint law or scenario; never feed envelopes into simulation.',
            'Fiscal path variation is conditional randomness, distinct from cross-fit sensitivity; neither is empirical parameter uncertainty.',
            'Same synthetic ownership/affordability/demand/priority and fiscal inputs; SHED not used. Net rewards exclude extraction; terminal PV excluded.',
            'Capacity 0 is modeled blocked exit with endogenous policy response, not an observed matched counterfactual.',
            'CPS core is empirical input, not validated forecasting: prior development comparisons lost to persistence. Revised-vintage inspected data are not a new holdout.',
            'No observed revenue, causal institution ranking, welfare or calendar-time calibration claim.'],whole_society_validated=False,calendar_time_calibrated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False);result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(json.dumps({name:{c:[float(F(v)) for v in case['expected_discounted_total']] for c,case in fit['cases'].items()} for name,fit in result['fits'].items()}))

if __name__=='__main__':main()
