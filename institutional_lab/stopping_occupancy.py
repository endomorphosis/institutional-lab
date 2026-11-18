"""Forward policy occupancy and exact finite-horizon performance-difference audit."""
from fractions import Fraction as F
from .stopping_exit import _matrix,_number,evaluate_policy


def _sum(values):
    return sum(values,F(0))


def audit(path,receipts,gain,policy,initial,*,discount=F(19,20)):
    path=tuple(_matrix(m) for m in path);receipts=tuple(map(_number,receipts))
    policy=tuple(tuple(row) for row in policy)
    gain,discount=map(_number,(gain,discount));initial=tuple(map(_number,initial))
    if len(initial)!=3 or min(initial)<0 or _sum(initial)!=1:raise ValueError('Initial probability row required')
    evaluated=evaluate_policy(path,receipts,gain,policy,discount=discount)
    # Compute the hindsight value-to-go at every time, independently of policy occupancy.
    oracle=(F(0),)*3;backward=[]
    for matrix in reversed(path):
        cont=tuple(discount*_sum(p*(r+v) for p,r,v in zip(row,receipts,oracle)) for row in matrix)
        values=tuple(max(gain,v) for v in cont)
        backward.append((values,cont));oracle=values
    mass=initial;layers=[];receipt_pv=F(0);extraction_pv=F(0);regret=F(0)
    for time,matrix in enumerate(path):
        remaining=len(path)-time;actions=policy[remaining-1]
        values,cont=backward[remaining-1]
        gaps=tuple(v-(c if a=='retain' else gain) for v,c,a in zip(values,cont,actions))
        oracle_actions=tuple('retain' if c>=gain else 'extract' for c in cont)
        contributions=tuple(discount**time*m*g for m,g in zip(mass,gaps))
        extracted=tuple(m if a=='extract' else F(0) for m,a in zip(mass,actions))
        next_mass=tuple(_sum(m*row[j] for m,row,a in zip(mass,matrix,actions) if a=='retain') for j in range(3))
        receipts_now=discount**(time+1)*_sum(m*r for m,r in zip(next_mass,receipts))
        extraction_now=discount**time*gain*_sum(extracted)
        layers.append(dict(time=time,remaining=remaining,opening_mass=mass,actions=actions,
            hindsight_actions=oracle_actions,one_step_hindsight_gaps=gaps,
            discounted_regret_contributions=contributions,extracted_mass=extracted,closing_mass=next_mass,
            discounted_receipts=receipts_now,discounted_extraction=extraction_now,
            disagreeing_mass=_sum(m for m,a,b in zip(mass,actions,oracle_actions) if a!=b),
            positive_gap_mass=_sum(m for m,g in zip(mass,gaps) if g>0)))
        mass=next_mass;receipt_pv+=receipts_now;extraction_pv+=extraction_now;regret+=_sum(contributions)
    value=_sum(p*v for p,v in zip(initial,evaluated['values']))
    hindsight=_sum(p*v for p,v in zip(initial,evaluated['hindsight_values']))
    if receipt_pv+extraction_pv!=value or regret!=hindsight-value:
        raise ArithmeticError('Forward value/performance-difference reconciliation failed')
    if _sum(_sum(row['extracted_mass']) for row in layers)+_sum(mass)!=1:
        raise ArithmeticError('Stopping probability reconciliation failed')
    return dict(layers=layers,discounted_receipts=receipt_pv,discounted_extraction=extraction_pv,
                value=value,hindsight_value=hindsight,regret=regret,
                terminal_unextracted_mass=_sum(mass))
