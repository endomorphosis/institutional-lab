"""Exact common-gain regret contrast including threshold jumps and one-sided limits."""
from fractions import Fraction as F


def _exact(x):
    if type(x) not in (int,F) or max(F(x).numerator.bit_length(),F(x).denominator.bit_length())>256:
        raise ValueError('Require bounded exact values')
    return F(x)


def analyze(records, *, gain_cap=6):
    """Regret(first)-regret(second) over one common gain in [0,cap].

    Each forecast retains on ties. Oracle terms cancel, so the contrast is
    second evaluated payoff minus first evaluated payoff. Weighted cases need
    not be independent. Breakpoint jumps must not be silently interpolated.
    """
    if not isinstance(records,(list,tuple)) or not 1<=len(records)<=256:raise ValueError('Require1..256 cases')
    cap=_exact(gain_cap)
    if cap<=0:raise ValueError('Positive gain cap required')
    rows=[]
    for row in records:
        if not isinstance(row,dict) or set(row)!={'first_prediction','second_prediction','observed_value','weight'}:raise ValueError('Exact case schema required')
        r={k:_exact(v) for k,v in row.items()}
        if r['weight']<0 or any(not 0<=r[k]<=cap for k in ('first_prediction','second_prediction','observed_value')):
            raise ValueError('Nonnegative weights and in-range values required')
        rows.append(r)
    if sum(r['weight'] for r in rows)!=1:raise ValueError('Weights must sum exactly to1')
    breaks=sorted({F(0),cap}|{r[k] for r in rows for k in ('first_prediction','second_prediction')})
    def value(g):
        return sum(r['weight']*((r['observed_value'] if g<=r['second_prediction'] else g)-
                               (r['observed_value'] if g<=r['first_prediction'] else g)) for r in rows)
    points=[{'gain':g,'difference':value(g)} for g in breaks]
    intervals=[];candidates=[{'gain':p['gain'],'difference':p['difference'],'side':'at','attained':True} for p in points]
    integral=F(0)
    for lo,hi in zip(breaks,breaks[1:]):
        mid=(lo+hi)/2
        slope=sum(r['weight']*(int(mid>r['second_prediction'])-int(mid>r['first_prediction'])) for r in rows)
        intercept=value(mid)-slope*mid
        left=slope*lo+intercept;right=slope*hi+intercept
        intervals.append({'lower':lo,'upper':hi,'endpoints':'open','slope':slope,'intercept':intercept,
                          'right_limit_at_lower':left,'left_limit_at_upper':right})
        integral+=(hi-lo)*(left+right)/2
        candidates.extend([{'gain':lo,'difference':left,'side':'from_above','attained':False},
                           {'gain':hi,'difference':right,'side':'from_below','attained':False}])
        if slope==0:candidates.append({'gain':mid,'difference':left,'side':'at','attained':True})
    def extreme(want_min):
        target=(min if want_min else max)(c['difference'] for c in candidates)
        ties=[c for c in candidates if c['difference']==target]
        # Prefer an actual gain if the same bound is attained anywhere.
        witness=min(ties,key=lambda c:(not c['attained'],c['gain'],c['side']))
        return witness
    lower=extreme(True);upper=extreme(False)
    return {'schema':'institutional-lab/gain-robustness/v1','gain_cap':cap,'records':rows,
            'breakpoint_values':points,'open_intervals':intervals,'infimum':lower,'supremum':upper,
            'uniform_gain_mean_difference':integral/cap,
            'gainwise_order':'first_no_worse' if upper['difference']<=0 else 'second_no_worse' if lower['difference']>=0 else 'ranking_changes',
            'scope':'One common gain across weighted cases. Infimum/supremum may be limiting rather than attained because choices jump at forecast thresholds. '
                    'Gainwise weak order implies order under every probability distribution on this gain interval, including point masses, for the fixed other assumptions.'}
