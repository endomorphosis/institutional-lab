"""Measured demographic/household/economic baseline, not a causal society ABM.

Run from a source checkout: python -m institutional_lab.empirical_society
Data are explicit inputs; no network request or historical study is launched.
"""
from copy import deepcopy
from pathlib import Path
import argparse
import hashlib
import json
import math

from .empirical_demography import DemographyConfig, NetInternationalMigration, load_profile, project_months
from .empirical_households import fit_household_marginals, synthesize_households
from .empirical_economics import calibrated_economic_snapshot, expected_income_bin_counts

SCHEMA = 'institutional-lab/empirical-society-baseline/v1'


def population_share_allocation(profile):
    """Explicit neutral allocation assumption, not observed migrant age/sex."""
    total = math.fsum(n for counts in profile.population.values() for n in counts)
    if total <= 0:
        raise ValueError('positive population required for population-share migration assumption')
    return {sex: [n / total for n in counts] for sex, counts in profile.population.items()}


def migration_for_period(profile, period, source, weights=None, *, allocation_basis=None):
    if period['net_domestic_migration'] != 0:
        raise ValueError('this national bridge requires zero national net domestic migration')
    if period['residual'] != 0:
        raise ValueError('statistical residual is not migration; nonzero residual needs a separate operator')
    if weights is None:
        weights = population_share_allocation(profile)
        allocation_basis = 'ASSUMED fixed initial resident population age/source-sex shares; not observed net-migrant ages or behavioral propensities'
    elif not isinstance(allocation_basis,str) or not allocation_basis.strip():
        raise ValueError('custom migration weights require explicit allocation_basis')
    return NetInternationalMigration(
        annual_persons=period['net_international_migration'],
        age_sex_weights=weights,
        allocation_basis=allocation_basis,
        provenance=dict(source=source, reference_period=period['start_date']+' to '+period['end_date'],
                        observation_start_date=period['start_date'], observation_end_date=period['end_date'],
                        component='net international migration, not gross arrivals or domestic moves',
                        status='sourced aggregate total with assumed temporal and age/source-sex allocation'))


def _targets(root):
    from empirical.v21.ingest import build_targets
    values = build_targets(Path(root))
    household = values['household_targets.json']
    economic = values['economic_targets.json']
    migration = values['migration_targets.json']
    fertility = values['fertility_2023.json']
    geography = 'United States (50 states and District of Columbia)'
    if any(value.get('geography') != geography for value in (household,economic,migration,fertility)):
        raise ValueError('incompatible source geography; national United States required')
    if any(value.get('geo_id') != '0100000US' or value.get('year') != 2024 for value in (household,economic)):
        raise ValueError('matching national ACS2024 household/economic targets required')
    if migration.get('vintage') != 2024 or fertility.get('year') != 2023:
        raise ValueError('specified population vintage or fertility year mismatch')
    return values


def _source_context(targets):
    return {name: dict(metadata={key: value[key] for key in
        ('year','geo_id','geography','dataset','vintage','source_url') if key in value},
        derived_payload_sha256=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest())
        for name,value in targets.items()}


def run_baseline(demography_root, data_root, *, months=12, steps_per_year=12,
                 migration_mode='persistence', household_closure=False, include_pums=True):
    """Couple demographic mass to explicit optional household marginal closure.

    Income shares may follow household count but no wages/formation/behavior
    transition is fitted. Employment remains an observed cross-sectional target.
    """
    if migration_mode not in ('none', 'persistence'):
        raise ValueError('migration_mode must be none or persistence')
    if type(include_pums) is not bool:
        raise ValueError('include_pums must be boolean')
    if type(household_closure) is not bool:
        raise ValueError('household_closure must be boolean')
    targets = _targets(data_root)
    profile = load_profile(demography_root)
    migration_data = targets['migration_targets.json']
    latest = migration_data['periods'][-1]
    source = migration_data['source_url']
    flow = migration_for_period(profile, latest, source) if migration_mode == 'persistence' else None
    projection = project_months(profile, months, DemographyConfig(
        start_date=f'{profile.year}-07-01', steps_per_year=steps_per_year), migration=flow)
    household_fit = fit_household_marginals(targets['household_targets.json']['calibration_targets'])
    observed_households = synthesize_households(household_fit)
    economic_data = targets['economic_targets.json']
    economic = calibrated_economic_snapshot(economic_data['income'], economic_data['employment'])
    result = dict(schema=SCHEMA, software_increment='0.21 development',
                  scope='Empirically anchored expected-mass baseline with explicitly assumed links; not a calibrated causal whole-society model',
                  whole_society_validated=False, integrated_synthetic_engine_coupled=False,
                  physical_household_reconstruction_supported=False,
                  person_weighted_joint_microstructure_identified=False,
                  cross_weight_joint_compatibility='not_established',
                  demographic_projection=projection,
                  household_marginal_calibration=household_fit,
                  household_source_state=observed_households,
                  economic_calibration=economic,
                  source_context=_source_context(targets),
                  source_manifest_sha256=hashlib.sha256((Path(data_root)/'manifest.json').read_bytes()).hexdigest(),
                  links=dict(migration_to_population='explicit substep flow with age/source-sex allocation assumption',
                             population_to_households='disabled unless household_closure=True',
                             households_to_income='observed bin marginals only; no observed size/type-income joint distribution here',
                             employment_to_population='not extrapolated; observed civilian16+ status targets only'),
                  limitations=['Migration total reused outside observation interval is scenario forcing, not a fitted migration-choice model.',
                               'ACS and Census population scopes/weighting/reference periods differ; matching rounded totals does not establish joint compatibility.',
                               'Effective 7+ occupancy is an algebraic cross-table closure parameter, not observed physical household occupancy.',
                               'No household formation, income mobility, wages, taxes, conflict or institutional effects are calibrated.'])
    joint_profile = None
    if include_pums:
        from empirical.v21.pums.verify import verify_source_artifacts
        from .empirical_household_joint import load_household_joint, summarize_household_joint
        pums_root = Path(data_root)/'pums'
        proof = verify_source_artifacts(pums_root)
        joint_profile = load_household_joint(pums_root/'acs2024_pums_household_size.json')
        result['measured_household_joint'] = summarize_household_joint(joint_profile,
            resident_person_control=observed_households['household_population'])
        result['pums_source_verification'] = proof
        result['measured_household_weighted_joint_available'] = True
        result['links']['households_to_income'] = 'Measured PUMS reported-NP/type/adjusted-income joint, alongside separate full-sample ACS marginal fit; no equality forced between their estimates'
    else:
        result['measured_household_weighted_joint_available'] = False
    if household_closure:
        initial = synthesize_households(household_fit, projection['initial_population'], reweight=True)
        final = synthesize_households(household_fit, projection['final_population'], reweight=True)
        result['household_closure'] = dict(initial=initial, final=final,
            interpretation='Opt-in algebraic marginal rescaling, not physical household formation or individual reconstruction')
        result['economic_closure'] = dict(
            initial=expected_income_bin_counts(economic['income_calibration'], initial['total_households']),
            final=expected_income_bin_counts(economic['income_calibration'], final['total_households']),
            interpretation='Fixed observed income-bin shares scaled by expected household count; no income mobility or size-income association inferred')
        result['links']['population_to_households'] = 'opt-in algebraic mass closure, physical reconstruction unsupported'
        if joint_profile is not None:
            result['scaled_household_joint'] = summarize_household_joint(joint_profile,
                scale_by_households=final['total_households'],resident_person_control=final['household_population'])
    return result


def retrospective_assessment(demography_root, data_root, *, steps_per_year=12):
    from empirical.v21.ingest import load_demography_profile_2023
    targets = _targets(data_root)
    profile = load_demography_profile_2023(Path(demography_root), Path(data_root))
    periods = targets['migration_targets.json']['periods']
    observed = next(p for p in periods if p['end_date'] == '2024-07-01')
    prior = next(p for p in periods if p['end_date'] == '2023-07-01')
    source = targets['migration_targets.json']['source_url']
    if not math.isclose(math.fsum(n for a in profile.population.values() for n in a),observed['start_population'],abs_tol=1e-6,rel_tol=0):
        raise ValueError('retrospective initial population must match same-vintage observed start')
    weights = population_share_allocation(profile)
    cases = {}
    for name, period in (('prior_period_migration_persistence', prior), ('target_period_migration_forcing', observed)):
        report = project_months(profile, 12, DemographyConfig(start_date='2023-07-01',steps_per_year=steps_per_year),
                                migration=migration_for_period(profile, period, source, weights,
                                    allocation_basis='ASSUMED fixed initial 2023 resident population age/source-sex shares, held identical across both cases; not measured migrant ages'))
        errors = {key: observed[target]-report[key] for key,target in (
            ('births','births'),('deaths','deaths'),('final_population','end_population'))}
        decomposition = errors['births']-errors['deaths']+(observed['net_international_migration']-period['net_international_migration'])+observed['residual']
        if not math.isclose(errors['final_population'],decomposition,rel_tol=1e-10,abs_tol=1e-5):
            raise ValueError('retrospective stock-error decomposition failed')
        cases[name] = dict(projection=report, observed_minus_modeled=errors,
                           endpoint_error_from_component_errors=decomposition,
                           uses_target_period_migration_information=name=='target_period_migration_forcing')
    reference_predictions = {
        'no_population_change': observed['start_population'],
        'prior_absolute_population_change_persistence': observed['start_population']+(prior['end_population']-prior['start_population'])}
    references = {name: dict(predicted_end_population=value,observed_minus_modeled=observed['end_population']-value)
                  for name,value in reference_predictions.items()}
    return dict(schema='institutional-lab/empirical-society-retrospective/v1',
                assessment='already-inspected retrospective reconstruction; not pristine holdout or real-time historical forecast',
                observed_census_components=deepcopy(observed), cases=cases, source_context=_source_context(targets),
                simple_references=references,
                reference_selection='Transparent retrospective reference comparisons added after examining A/B outputs, not preregistered holdouts',
                prior_migration_case_beats_prior_population_change_persistence=(abs(cases['prior_period_migration_persistence']['observed_minus_modeled']['final_population']) < abs(references['prior_absolute_population_change_persistence']['observed_minus_modeled'])),
                definition_caveats=['Initial 2023 population is revised Vintage2024 and final vital statistics were published later.',
                                    'Fixed calendar2023 rate schedules are not observed July2023-to-July2024 rates.',
                                    'Census component estimates and CDC rates use differing reference periods/denominators.',
                                    'Target-period migration forcing uses known outcome-period information; both share fixed assumed age/source-sex allocation.',
                                    'Birth/death errors also change through migration exposure; no parameters tuned to match endpoint.'],
                whole_society_validated=False)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demography-root',type=Path,default=Path('empirical/v20'))
    parser.add_argument('--data-root',type=Path,default=Path('empirical/v21'))
    parser.add_argument('--months',type=int,default=12)
    parser.add_argument('--steps-per-year',type=int,choices=(12,24,48,96),default=12)
    parser.add_argument('--migration',choices=('none','persistence'),default='persistence')
    parser.add_argument('--household-closure',action='store_true',help='Opt in to algebraic household mass closure; NOT physical household reconstruction')
    parser.add_argument('--no-pums',action='store_true',help='Explicitly omit the separately measured household-weighted joint profile')
    parser.add_argument('--retrospective',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(argv)
    try:
        if args.output:
            output=args.output.resolve()
            if any(output.is_relative_to(root.resolve()) for root in (args.data_root,args.demography_root)):
                raise ValueError('output must be outside all input source directories')
        if args.retrospective:
            if args.household_closure or args.months != 12 or args.migration != 'persistence':
                raise ValueError('retrospective fixes horizon and migration cases and does not use household closure')
            result=retrospective_assessment(args.demography_root,args.data_root,steps_per_year=args.steps_per_year)
        else:
            result=run_baseline(args.demography_root,args.data_root,months=args.months,
                                steps_per_year=args.steps_per_year,migration_mode=args.migration,household_closure=args.household_closure,include_pums=not args.no_pums)
        text=json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(text)
        else:
            print(text,end='')
    except (OSError,ValueError,TypeError,KeyError,OverflowError) as error:
        parser.error(str(error))

if __name__=='__main__':
    main()
