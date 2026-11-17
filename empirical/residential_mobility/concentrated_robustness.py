"""Minimum population-weighted outcome perturbation to erase a score advantage."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
import json
from .ingest import AGES, ROOT, load_verified
from .geographic import STATES, extract_panel, load_state_prior
from .temporal import CATS, _counts
from .shrinkage import load_calibration, calibrate, blend_baselines
from .budget_solver import minimum_budget

def decimal50(value):
    with localcontext() as ctx:
        ctx.prec=50
        return str(Decimal(value.numerator)/Decimal(value.denominator))

def evaluate():
    older, old_blobs=load_calibration()
    prior, prior_blobs=load_state_prior()
    fit=calibrate(older,prior)
    models=blend_baselines(prior,F(fit['state_weight']))
    blobs=load_verified(ROOT)
    target=extract_panel(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])
    counts={s:_counts(target[s]) for s in STATES}
    masses={(s,a):sum(counts[s][a].values()) for s in STATES for a in AGES}
    total=sum(masses.values())
    baseline=F(0)
    segments,labels=[],[]
    for (s,a),n in masses.items():
        p=models[s]['calibrated_blend'][a]
        q=models[s]['state_age'][a]
        observed={c:F(counts[s][a][c],n) for c in CATS}
        values={c:-2*(p[c]-q[c]) for c in CATS}
        constant=sum(p[c]**2-q[c]**2 for c in CATS)
        baseline+=F(n,total)*(constant+sum(values[c]*observed[c] for c in CATS))
        destination=max(CATS,key=values.__getitem__)
        for source in CATS:
            slope=values[destination]-values[source]
            if slope>0 and counts[s][a][source]>0:
                segments.append((F(counts[s][a][source],total),slope))
                labels.append((s,a,source,destination))
    if baseline>=0:
        raise ValueError('This audit requires a strict baseline blend advantage')
    solution=minimum_budget(segments,-baseline)
    if solution is None:
        raise ValueError('No admissible perturbation can erase the advantage')
    allocations=solution['allocations']
    gain=sum(x*slope for x,(_,slope) in zip(allocations,segments))
    assert gain == -baseline
    # A dual bound proves this exact budget is minimal for these segments.
    shadow=min(slope for x,(_,slope) in zip(allocations,segments) if x>0)
    excess=sum(cap*max(slope-shadow,0) for cap,slope in segments)
    assert shadow*solution['budget']+excess == gain
    changed={label[:2] for label,x in zip(labels,allocations) if x>0}
    cell_tv={cell:sum(x for label,x in zip(labels,allocations) if label[:2]==cell)
             /F(masses[cell],total) for cell in changed}
    transfers=[]
    for (s,a,source,destination),x,(_,slope) in zip(labels,allocations,segments):
        if x>0:
            transfers.append({'state':s,'age':a,'source_category':source,
                              'destination_category':destination,
                              'population_weighted_mass_decimal_50':decimal50(x),
                              'conditional_mass_decimal_50':decimal50(x/F(masses[s,a],total)),
                              'gain_per_population_weighted_mass':float(slope)})
    return {'schema':'institutional-lab/concentrated-outcome-robustness/v1',
            'state_weight':fit['state_weight'],'calibration_years':[2022,2023],
            'prediction_year':2023,'evaluation_year':2024,'cell_count':len(masses),
            'baseline_blend_minus_local_brier':float(baseline),
            'minimum_population_weighted_tv_to_tie':float(solution['budget']),
            'minimum_budget_decimal_50':decimal50(solution['budget']),
            'maximum_cell_total_variation':float(max(cell_tv.values())),
            'minimum_changed_cell_total_variation':float(min(cell_tv.values())),
            'transfers':transfers,'changed_cells':len(changed),'available_transfer_segments':len(segments),
            'used_transfer_segments':sum(x>0 for x in allocations),
            'dual_shadow_price':float(shadow),
            'exact_tie_and_dual_bound_verified':True,
            'source_sha256':{str(y):{n:hashlib.sha256(b).hexdigest() for n,b in bs.items()}
                            for y,bs in ((2022,old_blobs),(2023,prior_blobs),(2024,blobs))},
            'scope':'Fixed predictions and population weights. Outcome mass can concentrate in '
                    'selected cells without per-cell caps beyond the simplex. Budget is sum of '
                    'population weight times cell TV, not a common per-cell radius. Exact arithmetic '
                    'fractional-knapsack optimum for this unconstrained scenario, not measured error, '
                    'confidence, likely survey revision, causal effect or institution ranking. '
                    'Structural zeros, covariance and fixed national category margins are not enforced. '
                    'Decimal output is rounded; no parser refinement or new Lean theorem.'}

if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2))
