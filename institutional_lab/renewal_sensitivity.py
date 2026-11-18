"""Local analytic derivatives of the declared stationary female renewal model."""
import math
from .demographic_replacement import from_profile, _log_exprel
from .demographic_calibration import fertility_rate
from .empirical_demography import annual_q_to_hazard


def _mean_fraction(z):
    """Mean u/d under density proportional to exp(z*u/d), u in [0,d]."""
    if abs(z)<.1:return .5+z/12-z**3/720+z**5/30240-z**7/1209600
    if z>50:return 1-1/z
    if z< -50:return -1/z
    return 1+1/math.expm1(z)-1/z


def analyze(profile, *, steps_per_year=48):
    """Derivatives at current rates, not feasible finite policy changes.

    Fertility derivatives scale entire reporting bins multiplicatively, including
    fitted curve cells in their bins. Mortality derivatives add constant hazard
    throughout a single age year and affect survival at every subsequent age.
    """
    root=from_profile(profile,steps_per_year=steps_per_year)
    r=root['intrinsic_rate_per_year']
    if r is None:raise ValueError('Sensitivity requires positive fertility and a finite root')
    dt=1/steps_per_year;female=root['female_fraction'];log_survival=0.;cells=[]
    for i in range(50*steps_per_year):
        start=i*dt;age=i//steps_per_year;mid=start+dt/2
        h=annual_q_to_hazard(profile.annual_qx['female'][age])
        if profile.fertility_parameters is not None and 15<=mid<45:
            rate=fertility_rate(mid,profile.fertility_parameters)
        else:rate=profile.fertility_per_female_year[(age-10)//5] if age>=10 else 0.
        if rate:
            z=-(h+r)*dt
            mass=math.exp(math.log(rate)+math.log(female)+log_survival-r*start+math.log(dt)+_log_exprel(z))
            mean_age=start+dt*_mean_fraction(z)
            cells.append((age,mass,mean_age))
        log_survival-=h*dt
    total=math.fsum(mass for _,mass,_ in cells)
    # Root residual is separately retained; normalizing cancels in every derivative ratio.
    generation=math.fsum(mass*a for _,mass,a in cells)/total
    fertility=[]
    for start in range(10,50,5):
        share=math.fsum(m for age,m,_ in cells if start<=age<start+5)/total
        fertility.append({'age_start':start,'age_end_exclusive':start+5,
                          'discounted_reproduction_share':share,
                          'dr_d_log_fertility_multiplier':share/generation})
    mortality=[]
    for age in range(50):
        # Each birth's survival from age0 includes this full year if later,
        # fractional elapsed year if within it, otherwise none of this year.
        elapsed=math.fsum(m*(1 if cell_age>age else a-age if cell_age==age else 0)
                          for cell_age,m,a in cells)/total
        derivative=-elapsed/generation
        mortality.append({'age_start':age,'age_end_exclusive':age+1,
                          'discounted_expected_hazard_exposure_years':elapsed,
                          'dr_d_annual_hazard':derivative,
                          'dr_d_annual_death_probability':derivative/(1-profile.annual_qx['female'][age])})
    return {'schema':'institutional-lab/renewal-sensitivity/v1','steps_per_year':steps_per_year,
            'intrinsic_rate_per_year':r,'discounted_kernel_mass':total,
            'discounted_mean_maternal_age_years':generation,
            'uniform_log_fertility_derivative':1/generation,
            'fertility_bins':fertility,'female_mortality_years':mortality,
            'scope':'Local partial derivatives of stationary female renewal r, holding other schedules and female birth fraction fixed. '
                    'Fertility directions multiply reporting-bin rates, not fitted curve parameters. '
                    'Mortality directions change one annual constant hazard and all subsequent survival. '
                    'Not calibrated behavioral responses, finite interventions, uncertainty intervals or policy effects.'}
