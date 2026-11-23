"""Observed vacancy stock, physical fit and selected-size rates are distinct."""
from fractions import Fraction as F
import json
from pathlib import Path

SOURCE = Path(__file__).with_name('source.json')


def overlap(total, a, b):
    """Sharp intersection bounds for two conditions given exact margins."""
    if not (0 <= a <= total and 0 <= b <= total):
        raise ValueError('Margins require a common nonnegative universe')
    return max(0,a+b-total), min(a,b)


def witness(total, a, b, intersection):
    result = [intersection,a-intersection,b-intersection,total-a-b+intersection]
    if any(x<0 for x in result):
        raise ValueError('Unrealizable joint cell')
    return result


def subtract_marginal(left, right):
    """Rectangular sensitivity of a difference, not a joint confidence interval."""
    a,ma = left
    b,mb = right
    return {'point':a-b,'marginal_rectangle':[a-ma-b-mb,a+ma-b+mb]}


def evaluate():
    fixture = json.loads(SOURCE.read_text())
    s = fixture['status']
    n = fixture['national_table_2']
    c = fixture['county_table_6_and_appendix_2']
    if sum(v[0] for k,v in s.items() if k!='total') != s['total'][0]:
        raise ArithmeticError('Vacancy status estimate categories fail reconciliation')
    status_total=s['total'][0]
    rent=s['for_rent'][0]
    large=n['three_bedrooms'][0]+n['four_plus'][0]
    vacant=n['all'][0]
    bounds={}
    for name in ('multifamily','single_family_detached'):
        x=n[name][0]
        lo,hi=overlap(vacant,large,x)
        bounds[name]=dict(low=lo,high=hi,witness_low=witness(vacant,large,x,lo),
                          witness_high=witness(vacant,large,x,hi))
    city=c['metro_division']
    smaller=c['micro_and_nonmetro']
    central=c['metro_central']
    return dict(schema='institutional-lab/acs-rental-capacity/v1',vintage=fixture['vintage'],
                sources=fixture['sources'],
                national=dict(
                    total_vacancies=status_total, vacant_for_rent=rent,
                    for_rent_share_exact=str(F(rent,status_total)),
                    gross_to_for_rent_multiplier_exact=str(F(status_total,rent)),
                    for_rent_three_plus=large,
                    three_plus_share_of_for_rent_exact=str(F(large,vacant)),
                    for_rent_joint_size_building_given_published_points=bounds,
                    studio_minus_three_bedroom_rate_in_tenths_pp=subtract_marginal(
                        n['studio'][2:],n['three_bedrooms'][2:])),
                county=dict(
                    metro_division_to_micro_three_plus_average_count_ratio_exact=str(F(city['three_plus'][0],smaller['three_plus'][0])),
                    division_minus_micro_all_rate_in_tenths_pp=subtract_marginal(city['all'][2:],smaller['all'][2:]),
                    division_minus_micro_three_plus_rate_in_tenths_pp=subtract_marginal(city['three_plus'][2:],smaller['three_plus'][2:]),
                    division_minus_central_three_plus_average_count=subtract_marginal(city['three_plus'][:2],central['three_plus'][:2]),
                    division_minus_central_three_plus_rate_in_tenths_pp=subtract_marginal(city['three_plus'][2:],central['three_plus'][2:])),
                scope='Stock estimates, not people, flows, contactable listings, affordability or actual acceptance. '
                      'Published marginal margins are not joint confidence intervals. Partial identification holds '
                      'conditional on chosen rounded point margins, not all rounded table cells.')


if __name__ == '__main__':
    print(json.dumps(evaluate(),indent=2))
