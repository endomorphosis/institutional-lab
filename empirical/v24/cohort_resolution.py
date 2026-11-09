"""Descriptive finite-cohort resolution sensitivity, not a convergence claim."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.cohort_resolution import normalize_runs,RESOLUTIONS
from institutional_lab.cohort_ensemble import run_ensemble
from institutional_lab.lottery_cohort import lottery_ensemble
from institutional_lab.empirical_exit_game import _hash
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    matrix,fit=fit_window(path,24);cases={}
    for n in RESOLUTIONS:
        construction=source_cohorts(path,n=n);shares=tuple(map(F,construction['exact_stock_shares']));counts=construction['integer_state_counts']
        config=dict(labor_matrix=matrix,net_rewards=(6,1,2),discount=F(19,20),initial_horizon=12,gains_per_resident=(40,40),ticks=6,
            destination_capacity=n//4,epsilon=F(1,10),initial_profile='HH')
        results={}
        for name,case in construction['cases'].items():
            results[name]={}
            for rule,runner in (('priority',run_ensemble),('uniform_lottery',lottery_ensemble)):
                raw=runner(case['residents'],seeds=list(range(8)),configuration=config)
                normalized=normalize_runs([tuple(map(F,r['outcomes'])) for r in raw['runs']],n=n)
                results[name][rule]=dict(raw_ensemble_sha256=_hash(raw),raw_configuration_sha256=raw['configuration_sha256'],
                    trajectory_sha256=[r['trajectory_sha256'] for r in raw['runs']],seeds=[r['seed'] for r in raw['runs']],normalized=normalized)
        cases[str(n)]=dict(construction=construction,destination_capacity=n//4,integer_shares=[str(F(c,n)) for c in counts],
            signed_share_errors=[str(F(c,n)-p) for c,p in zip(counts,shares)],absent_states=[s for s,c in zip('EUN',counts) if c==0],results=results)
    return dict(schema='institutional-lab/cohort-resolution-assessment/v1',cases=cases,exact_pre_origin_fit=fit,
        fixed_settings=dict(net_rewards=[6,1,2],gains_per_resident=[40,40],discount='19/20',initial_horizon=12,epsilon='1/10',initial_profile='HH',ticks=6,seeds=list(range(8))),
        assumptions=['Runner-defined resolutions 20/40/100, eight declared seeds 0..7, six opportunities, capacity exactly n/4 and owners n/2.',
            'Same December 2023 stock shares, pre-origin transition fit and fiscal/noise assumptions. No outcome-based population-size selection.'],
        limitations=['Descriptive finite-resolution scenarios, not continuum convergence, empirical uncertainty or a selected accurate cohort size.',
            'Rounding may erase rare states and change ownership-state and priority associations. Both ownership assignments remain synthetic.',
            'Two common owner policies persist at every resolution; residents do not become independent as n grows.',
            'Per-initial-person normalization removes arithmetic scale, not stochastic, behavioral or compositional differences. Shared seeds are not matched causal contrasts.',
            'CPS marginals do not identify the joint cohort or fiscal mechanisms; earlier core forecasts lost to persistence. No 2024 outcomes feed construction or fitting.'],
        whole_society_validated=False,calendar_time_calibrated=False)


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
    print(json.dumps({n:dict(counts=c['construction']['integer_state_counts'],absent=c['absent_states'],per_capita_total={o:{r:float(F(v['normalized']['summary']['mean'][5])) for r,v in rules.items()} for o,rules in c['results'].items()}) for n,c in result['cases'].items()}))

if __name__=='__main__':main()
