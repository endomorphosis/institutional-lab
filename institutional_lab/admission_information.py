"""Exact value of observing an exogenous admission draw before choosing policy."""
from fractions import Fraction as F
import json
from .joint_admission_examples import evaluate as admission_examples
from .empirical_exit_game import _jsonable


def information_value(draws, gain):
    """Natural multiplicities and signed integer losses; ties favor restraint."""
    if type(gain) is not int:raise ValueError('Integer gain required')
    rows=list(draws)
    if any(type(w) is not int or w<0 or type(loss) is not int for w,loss in rows):
        raise ValueError('Nonnegative integer weights and integer losses required')
    mass=sum(w for w,_ in rows)
    if not mass:raise ValueError('Positive total weight required for expectations')
    positive=sum(max(w*(gain-loss),0) for w,loss in rows)
    negative=sum(max(w*(loss-gain),0) for w,loss in rows)
    before=max(positive-negative,0);after=positive
    assert after-before==min(positive,negative)
    return dict(total_weight=mass,expected_extraction_advantage=F(positive-negative,mass),
        before_value=F(before,mass),after_value=F(after,mass),information_value=F(after-before,mass),
        strict_value=positive>0 and negative>0,
        common_weak_optimal_action=('either' if positive==negative==0 else
            'restraint' if positive==0 else 'extraction' if negative==0 else None),
        probability_extract_after=sum((F(w,mass) for w,loss in rows if gain>loss),F(0)))


def evaluate():
    cases=[]
    for case in admission_examples()['cases']:
        draws=[(r['orders'],r['loss']) for r in case['random_priority']['distribution']]
        cases.append(dict(name=case['name'],gain=case['gain'],draws=draws,
                          **information_value(draws,case['gain'])))
    return _jsonable(dict(schema='institutional-lab/admission-information/v1',cases=cases,
        scope='Constructed exogenous priority lottery, risk-neutral additive incremental owner payoff. '
              'Observation precedes extraction choice; loss is the fixed policy-relative extraction counterfactual. '
              'No strategic draw manipulation, endogenous response, empirical estimate or Python-to-Lean refinement.'))


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
