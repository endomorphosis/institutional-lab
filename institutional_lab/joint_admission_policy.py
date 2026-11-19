"""Exact serial-priority admission, distinct from feasible matching frontiers."""
from fractions import Fraction as F
from itertools import permutations
from math import factorial
from .joint_exit_allocation import _inputs,analyze,verify


def _rules(rows,preferences,priority):
    ids=[r['id'] for r in rows]
    if len(rows)>8:raise ValueError('Exact random-priority enumeration supports at most8 residents')
    if not isinstance(preferences,dict) or set(preferences)!=set(ids):raise ValueError('Preferences for every resident required')
    for row in rows:
        ds=preferences[row['id']]
        if not isinstance(ds,(tuple,list)) or any(type(d) is not str for d in ds) or len(ds)!=len(set(ds)) or set(ds)!=set(row['destinations']):
            raise ValueError('Strict preference permutation of eligible destinations required')
    if not isinstance(priority,(tuple,list)) or any(type(r) is not str for r in priority) or len(priority)!=len(ids) or set(priority)!=set(ids):
        raise ValueError('Priority must be a permutation of all resident IDs')
    return {r:list(ds) for r,ds in preferences.items()},tuple(priority)


def _serial(rows,caps,preferences,priority):
    available=dict(caps);losses={r['id']:r['loss'] for r in rows};assignment=[]
    for resident in priority:
        for destination in preferences[resident]:
            if available[destination]:
                available[destination]-=1
                assignment.append(dict(resident=resident,destination=destination))
                break
    return dict(priority=list(priority),assignment=assignment,count=len(assignment),
                loss=sum(losses[a['resident']] for a in assignment))


def compare(residents,capacities,preferences,priority,*,gain):
    rows,caps=_inputs(residents,capacities);preferences,priority=_rules(rows,preferences,priority)
    if type(gain) is not int or not 0<=gain<=10**9:raise ValueError('Nonnegative bounded integer gain required')
    certificate=analyze(rows,caps)
    if not verify(rows,caps,certificate):raise ArithmeticError('Feasible frontier certificate failed')
    fixed=_serial(rows,caps,preferences,priority)
    frequencies={};admitted={r['id']:0 for r in rows};max_count=certificate['maximum_exit_count'];missed=0
    for order in permutations(r['id'] for r in rows):
        outcome=_serial(rows,caps,preferences,order);k=outcome['count'];loss=outcome['loss']
        bounds=certificate['frontier'][k]
        if not bounds['minimum']['loss']<=loss<=bounds['maximum']['loss']:
            raise ArithmeticError('Realized allocation outside feasible count frontier')
        key=(k,loss)
        if key not in frequencies:frequencies[key]=dict(orders=0,witness=outcome)
        frequencies[key]['orders']+=1
        for a in outcome['assignment']:admitted[a['resident']]+=1
        missed+=int(k<max_count)
    total=factorial(len(rows))
    distribution=[dict(count=k,loss=loss,probability=F(record['orders'],total),**record)
                  for (k,loss),record in sorted(frequencies.items())]
    expected_loss=sum((d['probability']*d['loss'] for d in distribution),F(0))
    expected_count=sum((d['probability']*d['count'] for d in distribution),F(0))
    probabilities={r:F(n,total) for r,n in admitted.items()}
    if sum(probabilities.values(),F(0))!=expected_count or sum((r['loss']*probabilities[r['id']] for r in rows),F(0))!=expected_loss:
        raise ArithmeticError('Lottery marginal reconciliation failed')
    return dict(schema='institutional-lab/joint-admission-policy/v1',residents=rows,capacities=caps,
        preferences=preferences,gain=gain,feasible_certificate=certificate,
        fixed_priority=dict(**fixed,extraction_minus_restraint=gain-fixed['loss'],weak_restraint=gain<=fixed['loss']),
        random_priority=dict(total_orders=total,distribution=distribution,admission_probabilities=probabilities,
            expected_count=expected_count,expected_loss=expected_loss,extraction_minus_restraint=gain-expected_loss,
            ex_ante_weak_restraint=gain<=expected_loss,
            probability_weak_restraint=sum((d['probability'] for d in distribution if gain<=d['loss']),F(0)),
            probability_below_maximum_count=F(missed,total)),
        scope='Each resident greedily takes its highest-ranked available eligible destination; no reassignment or rerouting. '
              'Uniform lottery over all resident orders, not over feasible matchings. Preferences/eligibility fixed; all residents apply. '
              'Expected incentive threshold assumes risk-neutral owner and an order draw unobserved when choosing extraction. '
              'Maximum feasible count is not guaranteed; no simulator household/funding or empirical behavior equivalence.' )
