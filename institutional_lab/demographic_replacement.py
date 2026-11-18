"""Female period replacement under stationary age schedules, without migration."""
import math
from .empirical_demography import DemographyProfile, annual_q_to_hazard
from .demographic_calibration import fertility_rate


def _log_exprel(z):
    if z==0:return 0.
    if z>50:return z+math.log1p(-math.exp(-z))-math.log(z)
    if z< -50:return math.log1p(-math.exp(z))-math.log(-z)
    return math.log(math.expm1(z)/z)


def renewal(qx, rates, *, steps_per_year=12, female_fraction=1000/2045):
    """Integrate piecewise-constant fertility and hazards exactly per cell.

    Fifty closed age years, subdivided equally. Rates are one value per cell;
    female qx is one per year. Fertility outside [0,50) is explicitly zero.
    """
    if type(steps_per_year) is not int or not 1<=steps_per_year<=120:
        raise ValueError('Require integer steps per year in [1,120]')
    qx=tuple(qx);rates=tuple(rates)
    if len(qx)!=50 or len(rates)!=50*steps_per_year:
        raise ValueError('Require fifty annual probabilities and a complete fertility grid')
    if (type(female_fraction) not in (int,float) or not math.isfinite(female_fraction)
            or not 0<female_fraction<=1):raise ValueError('Require female fraction in (0,1]')
    hazards=[annual_q_to_hazard(q) for q in qx]
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in rates):
        raise ValueError('Require annual birth intensities in [0,1]')
    dt=1/steps_per_year;log_survival=0.;cells=[]
    for i,rate in enumerate(rates):
        h=hazards[i//steps_per_year];age=i*dt
        if rate:cells.append((age,h,math.log(rate)+math.log(female_fraction)+log_survival))
        log_survival-=h*dt
    def log_transform(r):
        values=[base-r*age+math.log(dt)+_log_exprel(-(h+r)*dt) for age,h,base in cells]
        peak=max(values)
        return peak+math.log(math.fsum(math.exp(v-peak) for v in values))
    if not cells:
        return {'net_reproduction':0.,'log_net_reproduction':None,'intrinsic_rate_per_year':None,'annual_multiplier':None,
                'renewal_residual':None,'root_bracket':None,'replacement_fertility_multiplier':None,
                'steps_per_year':steps_per_year,'female_fraction':female_fraction}
    log_nrr=log_transform(0.);nrr=math.exp(log_nrr)
    lo,hi=-1.,1.
    while log_transform(lo)<0 and lo> -1024:lo*=2
    while log_transform(hi)>0 and hi<1024:hi*=2
    if log_transform(lo)<0 or log_transform(hi)>0:raise ValueError('Renewal root outside supported bracket')
    for _ in range(100):
        mid=(lo+hi)/2
        if log_transform(mid)>0:lo=mid
        else:hi=mid
    r=(lo+hi)/2
    return {'net_reproduction':nrr,'log_net_reproduction':log_nrr,'intrinsic_rate_per_year':r,'annual_multiplier':math.exp(r),
            'renewal_residual':math.expm1(log_transform(r)),'root_bracket':[lo,hi],
            'replacement_fertility_multiplier':math.exp(-log_nrr) if -log_nrr<709 else None,
            'steps_per_year':steps_per_year,'female_fraction':female_fraction}


def from_profile(profile, *, steps_per_year=12):
    if not isinstance(profile,DemographyProfile):raise ValueError('Require DemographyProfile')
    profile._validate_unchanged()
    if type(steps_per_year) is not int or not 1<=steps_per_year<=120:raise ValueError('Invalid resolution')
    rates=[]
    for i in range(50*steps_per_year):
        age=(i+.5)/steps_per_year
        if profile.fertility_parameters is not None and 15<=age<45:
            rate=fertility_rate(age,profile.fertility_parameters)
        else:rate=profile.fertility_per_female_year[int((age-10)//5)] if 10<=age<50 else 0.
        rates.append(rate)
    result=renewal(profile.annual_qx['female'][:50],rates,steps_per_year=steps_per_year)
    result['scope']='Synthetic newborn female under fixed period female mortality and fertility. No migration, density feedback, institutional dynamics, population momentum or empirical forecast. Rates constant within numerical cells; fitted curve sampled at cell midpoints. The 45+ reporting numerator is assigned to ages45..49 as in the source adapter.'
    return result
