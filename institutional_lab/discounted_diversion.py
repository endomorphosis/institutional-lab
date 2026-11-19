"""Exact finite-horizon cash objectives from frozen realized receipt timelines."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json

SOURCE=Path(__file__).resolve().parents[1]/'validation/settled_audit_factorial/report.json'
DISCOUNTS=(Fraction(0),Fraction(1,2),Fraction(9,10),Fraction(1))


def polynomial_value(coefficients,discount):
    if not isinstance(discount,Fraction) or not 0<=discount<=1:raise ValueError('Exact discount in [0,1] required')
    value=Fraction(0)
    for c in reversed(coefficients):
        if type(c) is not int:raise ValueError('Integer cash coefficients required')
        value=value*discount+c
    return value


def multiply(a,b):
    result=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):result[i+j]+=x*y
    return result


def positivity_certificate(coefficients):
    # Coefficient identity: 4P = (1-x)((2x²-1)²+3), exact including trailing zero.
    square=multiply([-1,0,2],[-1,0,2]);square[0]+=3
    factored=multiply([1,-1],square)
    scaled=[4*x for x in coefficients]
    n=max(len(factored),len(scaled))
    if scaled+[0]*(n-len(scaled)) != factored+[0]*(n-len(factored)):
        raise ValueError('Timeline does not match the stated factorization')
    return dict(scaled_coefficients=scaled,factored_coefficients=factored,
        identity='4 P(x) = (1-x) ((2 x^2-1)^2+3)',
        domain='0 <= x <= 1',sign='strictly positive for x < 1; zero at x = 1',
        basis='Exact coefficient multiplication plus elementary ordered-field positivity; not a Lean proof or simulator refinement.')


def rational(value):
    return dict(numerator=value.numerator,denominator=value.denominator)


def evaluate():
    data=SOURCE.read_bytes();report=json.loads(data);conditions=[]
    for condition in report['conditions']:
        timelines=condition['fixed_executive_receipt_timelines'];rows=[]
        for gate in (0,1):
            control,treatment=timelines[gate],timelines[gate+2]
            components=tuple(control[0]['components'])
            coefficients=[b['total']-a['total'] for a,b in zip(control,treatment)]
            if [r['tick'] for r in control]!=list(range(1,8)) or [r['tick'] for r in treatment]!=list(range(1,8)):
                raise ValueError('Expected onset plus six followup ticks')
            component_coefficients={c:[b['components'][c]-a['components'][c] for a,b in zip(control,treatment)] for c in components}
            if any(sum(component_coefficients[c][i] for c in components)!=v for i,v in enumerate(coefficients)):
                raise ArithmeticError('Components do not reconcile')
            prefixes=[]
            for horizon in range(1,8):
                evaluations=[]
                for discount in DISCOUNTS:
                    ctrl=polynomial_value([r['total'] for r in control[:horizon]],discount)
                    treat=polynomial_value([r['total'] for r in treatment[:horizon]],discount)
                    delta=polynomial_value(coefficients[:horizon],discount)
                    if treat-ctrl!=delta:raise ArithmeticError('Cash difference mismatch')
                    evaluations.append(dict(discount=rational(discount),no_request_cash=rational(ctrl),request_cash=rational(treat),
                        request_increment=rational(delta),cash_objective_preference='request' if delta>0 else 'no_request' if delta<0 else 'tie',
                        component_increments={c:rational(polynomial_value(v[:horizon],discount)) for c,v in component_coefficients.items()}))
                prefixes.append(dict(horizon=horizon,increment_coefficients=coefficients[:horizon],evaluations=evaluations))
            rows.append(dict(exit_gate=bool(gate),increment_coefficients=coefficients,component_coefficients=component_coefficients,prefixes=prefixes))
        conditions.append(dict(audit_effective=condition['audit_effective'],exit_conditions=rows))
    certificate=positivity_certificate(conditions[1]['exit_conditions'][1]['increment_coefficients'])
    return dict(schema='institutional-lab/discounted-diversion/v1',source_sha256=hashlib.sha256(data).hexdigest(),
        timing='Onset tick1 exponent0; tick t exponent t-1. Each prefix has zero terminal value.',
        conditions=conditions,audited_exit_on_full_horizon_certificate=certificate,
        scope='Post hoc exact cash-objective analysis of inspected frozen trajectories, not ex ante expectations, fitted discount preferences, empirical evidence or optimal simulated behavior. No future cash/salvage after prefix; negative increments retained.')

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
