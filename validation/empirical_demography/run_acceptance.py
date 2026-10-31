"""Reproduce bounded numerical checks; never run historical society studies.

From repository root: python -m validation.empirical_demography.run_acceptance
Results concern numerical convergence, not empirical prediction uncertainty.
"""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_demography import DemographyConfig, load_profile, project_months
from empirical.v20.source_data import verify_sources

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def summary(report):
    keys = ('initial_population', 'final_population', 'births', 'deaths', 'stock_balance_residual')
    return {key: report[key] for key in keys}


def run():
    data = ROOT/'empirical/v20'
    verify_sources(data)
    profiles = {'table': load_profile(data), 'fitted': load_profile(data/'fitted_profile.json')}
    results = {}
    for name, profile in profiles.items():
        resolutions = {}
        for steps in (12, 24, 48, 96):
            report = project_months(profile, 12, DemographyConfig(steps_per_year=steps))
            resolutions[str(steps)] = summary(report)
            if abs(report['stock_balance_residual']) > 1e-5:
                raise RuntimeError('population stock balance failed')
        reference = resolutions['96']
        differences = {key: resolutions['12'][key]-reference[key] for key in ('births','deaths','final_population')}
        # Declared numerical tolerances, not predictive error bars.
        tolerance = 1.0 if name == 'table' else 5.0
        if any(abs(value) > tolerance for value in differences.values()):
            raise RuntimeError('monthly versus 96-step convergence failed: '+name)
        results[name] = dict(resolutions=resolutions, monthly_minus_96_step=differences,
                             numerical_tolerance_persons=tolerance)
    base = profiles['table']
    sensitivity = []
    for scale in (.75, 1., 1.25):
        scenario = replace(base, terminal_ex={sex: value*scale for sex,value in base.terminal_ex.items()},
                           provenance={**base.provenance, 'tail_sensitivity_assumption': scale})
        sensitivity.append(dict(e100_multiplier=scale, **summary(project_months(scenario))))
    assessment = json.loads((data/'fertility_assessment.json').read_text())
    result = dict(schema='institutional-lab/demography-acceptance/v1',
                  whole_society_validated=False, demographic_component_coupled_to_society=False,
                  source_manifest_sha256=hashlib.sha256((data/'source_manifest.json').read_bytes()).hexdigest(),
                  scenario='July 2024 to July 2025, fixed period rates, no migration; not calendar 2024 totals',
                  convergence=results, terminal_tail_sensitivity=sensitivity,
                  sensitivity_interpretation='Arbitrary assumption stress range, not a confidence interval or alternative calibrated model',
                  retrospective_2025_assessment=assessment,
                  numerical_checks_passed=True,
                  limits=['Source consistency and numerical accuracy do not establish causal validity.',
                          'Known-year retrospective evaluation is not pristine holdout validation.',
                          'Economic, conflict, institutional and inherited behavioral mechanisms remain unidentified.'])
    (OUT/'acceptance.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result

if __name__ == '__main__':
    result=run()
    print(json.dumps({'numerical_checks_passed': result['numerical_checks_passed'],
                      'whole_society_validated':False,
                      'candidate_failure':result['retrospective_2025_assessment']['candidate_failure']},indent=2))
