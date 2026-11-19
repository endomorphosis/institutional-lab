"""Endpoint counts do not identify move-event rates or institutional feasibility."""
from fractions import Fraction
import hashlib
import json
from .ingest import ROOT,AGES,extract,load_verified

TARGET_CONTRACT=dict(outcome='one_year_residential_endpoint_counts',denominator='current_alive_domestic_age1plus',
    clock='rolling_calendar_year_at_interview',geography='stable_dwelling_county_state_and_abroad',
    coverage='household_and_group_quarters',weighting='current_resident_population')
INTEGRATED_EVENT_CONTRACT=dict(outcome='completed_person_move_events',denominator='endogenous_tick_population',
    clock='simulation_ticks_without_calendar_crosswalk',geography='abstract_society_sites',
    coverage='modeled_founders_and_entrants',weighting='unweighted_simulated_person_events')


def compatibility(candidate):
    mismatches=[dict(field=k,required=v,supplied=candidate.get(k)) for k,v in TARGET_CONTRACT.items() if candidate.get(k)!=v]
    return dict(compatible_declared_contract=not mismatches,mismatches=mismatches,
        permission='endpoint_composition_check_only' if not mismatches else 'refuse_conversion_or_scoring',
        caveat='Matching declarations are necessary, not independent verification of coverage, sampling or valid geography. Never authorizes event-hazard or feasible-exit inference.')


def history_bounds(population,different_endpoint,max_moves=None):
    if type(population) is not int or type(different_endpoint) is not int or not 0<=different_endpoint<=population:
        raise ValueError('Require integer 0 <= changed <= population')
    if max_moves is not None and (type(max_moves) is not int or max_moves<0):raise ValueError('Nonnegative integer cap or None required')
    if max_moves==0 and different_endpoint:raise ValueError('Zero cap contradicts changed endpoints')
    if population==0:ever_upper=event_upper=0
    elif max_moves in (0,1):ever_upper=event_upper=different_endpoint
    else:ever_upper=population;event_upper=None if max_moves is None else population*max_moves
    def ratio(n):
        if not population:return None
        f=Fraction(n,population);return dict(numerator=f.numerator,denominator=f.denominator)
    return dict(population=population,different_endpoint=different_endpoint,max_moves=max_moves,
        ever_moved_persons=dict(lower=different_endpoint,upper=ever_upper),
        move_events=dict(lower=different_endpoint,upper=event_upper),
        ever_moved_share=dict(lower=ratio(different_endpoint),upper=ratio(ever_upper)),
        institutional_feasible_exit_share=None,
        scope='Sharp marginal history bounds for this fixed current-resident cohort, unrestricted paths among at least three dwellings; cap is an assumption, not ACS data. No origin-risk cohort, policy motive or feasible institutional exit identified.')


def evaluate():
    blobs=load_verified(ROOT);rows=extract(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])
    counts={(r['age'],r['category']):r['estimate'] for r in rows};panels=[]
    for age in ('1 year and over',*AGES):
        n=counts[age,'total'];same=counts[age,'same_house'];changed=n-same
        panels.append(dict(age=age,total=n,same_house=same,different_house=changed,
            scenarios=[history_bounds(n,changed,cap) for cap in (None,1,2)]))
    return dict(schema='institutional-lab/endpoint-event-identification/v1',
        source_hashes={name:hashlib.sha256(blob).hexdigest() for name,blob in sorted(blobs.items())},
        target_contract=TARGET_CONTRACT,integrated_event_candidate=INTEGRATED_EVENT_CONTRACT,
        integrated_event_readiness=compatibility(INTEGRATED_EVENT_CONTRACT),age_panels=panels,
        scope='Already-inspected2024 ACS weighted estimates treated as fixed endpoint counts for identification algebra, not true census counts or confidence bounds. No new historical holdout, simulator fit, policy elasticity or event-to-year conversion.')

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
