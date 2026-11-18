"""Remaining discounted daughter production by female age, not welfare."""
import math
from .demographic_replacement import from_profile,_log_exprel
from .demographic_calibration import fertility_rate
from .empirical_demography import annual_q_to_hazard


def _exprel2(z):
    """(exp(z)-1-z)/z² with a cancellation-safe neighborhood of zero."""
    if abs(z)<.1:
        term=.5;total=term
        for n in range(1,12):
            term*=z/(n+2);total+=term
        return total
    return (math.expm1(z)-z)/(z*z)


def analyze(profile, *, steps_per_year=48):
    """Value at age a is discounted future daughters conditional on survival to a.

    v(a)=integral_a^50 exp(-r*(t-a))*l(t)/l(a)*f*m(t) dt.
    Fertility beyond50 is zero. Uniform female mass within each single-age bin
    is averaged analytically over constant-rate cells, not assigned to birthdays.
    """
    root=from_profile(profile,steps_per_year=steps_per_year)
    r=root['intrinsic_rate_per_year']
    if r is None:raise ValueError('Positive fertility required for renewal reproductive values')
    dt=1/steps_per_year;female=root['female_fraction'];n=50*steps_per_year
    boundaries=[0.]*(n+1);integrals=[0.]*n
    for i in range(n-1,-1,-1):
        age=i//steps_per_year;mid=(i+.5)*dt
        rate=(fertility_rate(mid,profile.fertility_parameters)
              if profile.fertility_parameters is not None and 15<=mid<45
              else profile.fertility_per_female_year[(age-10)//5] if age>=10 else 0.)
        h=annual_q_to_hazard(profile.annual_qx['female'][age]);z=-(h+r)*dt
        try:
            e=math.exp(z);exprel=math.exp(_log_exprel(z))
            boundaries[i]=e*boundaries[i+1]+female*rate*dt*exprel
            integrals[i]=dt*(boundaries[i+1]*exprel+female*rate*dt*_exprel2(z))
        except OverflowError as error:raise ValueError('Reproductive value exceeds floating-point range') from error
        if not math.isfinite(boundaries[i]) or not math.isfinite(integrals[i]):
            raise ValueError('Reproductive value exceeds floating-point range')
    # Raw v(0) should be one at the renewal root. Keep it, do not silently normalize.
    rows=[]
    for age in range(101):
        average=math.fsum(integrals[age*steps_per_year:(age+1)*steps_per_year]) if age<50 else 0.
        rows.append({'age_start':age,'age_end_exclusive':age+1 if age<100 else None,
                     'female_population':profile.population['female'][age],
                     'value_at_birthday':boundaries[age*steps_per_year] if age<50 else 0.,
                     'uniform_within_age_mean_value':average,
                     'population_weighted_value':profile.population['female'][age]*average})
    total=math.fsum(row['population_weighted_value'] for row in rows)
    population=math.fsum(profile.population['female'])
    if not math.isfinite(total) or not math.isfinite(population):raise ValueError('Population aggregate exceeds floating-point range')
    return {'schema':'institutional-lab/female-reproductive-value/v1','steps_per_year':steps_per_year,
            'intrinsic_rate_per_year':r,'newborn_value':boundaries[0],
            'female_population':population,'total_reproductive_value':total,
            'mean_value_per_current_female':total/population if population else None,
            'ages':rows,
            'scope':'Remaining discounted expected daughters conditional on female survival to current age, under stationary period rates and no migration. '
                    'Newborn value is approximately one at the renewal root. Population is uniform within each closed single-age bin. '
                    'Ages50+ have zero modeled future fertility, not zero human worth. '
                    'Not welfare, economic value, genetic fitness, actual population growth, a policy objective or a calibrated behavioral response.'}
