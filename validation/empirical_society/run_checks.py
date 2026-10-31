"""Reproduce numerical/source checks and retain unfavorable empirical comparisons.

This runs no historical political study and does not certify whole-society validity.
"""
from pathlib import Path
import hashlib
import json
from institutional_lab.empirical_demography import DemographyConfig, load_profile, project_months
from institutional_lab.empirical_society import run_baseline, retrospective_assessment, migration_for_period
from empirical.v21.ingest import build_targets
from empirical.v21.pums.verify import verify_source_artifacts

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent


def run():
    targets=build_targets(ROOT/'empirical/v21')
    proof=verify_source_artifacts(ROOT/'empirical/v21')
    profile=load_profile(ROOT/'empirical/v20')
    migration_data=targets['migration_targets.json']
    flow=migration_for_period(profile,migration_data['periods'][-1],migration_data['source_url'])
    convergence={}
    for k in (12,24,48,96):
        r=project_months(profile,12,DemographyConfig(steps_per_year=k),migration=flow)
        convergence[str(k)]={name:r[name] for name in ('initial_population','final_population','births','deaths','stock_balance_residual')}
        if abs(r['stock_balance_residual'])>1e-5:raise ValueError('population ledger failure')
    delta={key:convergence['12'][key]-convergence['96'][key] for key in ('final_population','births','deaths')}
    if any(abs(value)>2. for value in delta.values()):raise ValueError('migration numerical convergence exceeds two-person diagnostic tolerance')
    baseline=run_baseline(ROOT/'empirical/v20',ROOT/'empirical/v21',household_closure=True)
    retro=retrospective_assessment(ROOT/'empirical/v20',ROOT/'empirical/v21')
    if baseline['whole_society_validated'] or baseline['physical_household_reconstruction_supported']:
        raise ValueError('unsupported scientific claim')
    summary=dict(schema='institutional-lab/empirical-society-acceptance/v1',
                 numerical_checks_passed=True,whole_society_validated=False,
                 full_monorepo_regression_performed=False,
                 migration_convergence=convergence,monthly_minus_96_step=delta,
                 numerical_error_not_empirical_uncertainty=True,
                 pums_verification=proof,
                 effective_occupancy_is_not_measured_physical_occupancy=True,
                 income_model_cross_checks=baseline['economic_calibration']['income_cross_statistic_checks'],
                 prior_migration_case_beats_prior_population_change_persistence=retro['prior_migration_case_beats_prior_population_change_persistence'],
                 retrospective_endpoint_errors={name:case['observed_minus_modeled'] for name,case in retro['cases'].items()},
                 retrospective_simple_references=retro['simple_references'],
                 limits=['Static household/income reweighting is not a calibrated transition mechanism.',
                         'Population weights, housing weights and person weights remain distinct.',
                         'Full integrated repository unavailable; this is focused recovered-component verification.'])
    for name,value in (('baseline.json',baseline),('retrospective.json',retro),('acceptance.json',summary)):
        (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
    return summary

if __name__=='__main__':
    r=run()
    print(json.dumps({k:r[k] for k in ('numerical_checks_passed','whole_society_validated','full_monorepo_regression_performed','prior_migration_case_beats_prior_population_change_persistence')},indent=2))
