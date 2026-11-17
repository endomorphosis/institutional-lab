"""Adversarial conditional-share sensitivity, not survey confidence intervals."""
from fractions import Fraction as F
import hashlib
import json
from .ingest import AGES, ROOT, load_verified
from .geographic import STATES, extract_panel, load_state_prior
from .temporal import CATS, _counts
from .shrinkage import load_calibration, calibrate, blend_baselines
from .tv_robustness import maximize

RADII = (F(0),F(1,10000),F(1,1000),F(1,100),F(1,10),F(1))

def difference_bounds(blend, local, observed, radius):
    # Difference of Brier losses is affine in the outcome distribution.
    const = sum(blend[c]**2-local[c]**2 for c in CATS)
    values = {c:-2*(blend[c]-local[c]) for c in CATS}
    upper = maximize(observed,values,radius)
    lower = maximize(observed,{c:-v for c,v in values.items()},radius)
    score = lambda r: const+sum(values[c]*r[c] for c in CATS)
    return score(lower),score(upper)

def evaluate():
    older, old_blobs = load_calibration()
    prior, prior_blobs = load_state_prior()
    fit = calibrate(older,prior)
    models = blend_baselines(prior,F(fit['state_weight']))
    blobs = load_verified(ROOT)
    target = extract_panel(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])
    counts = {s:_counts(target[s]) for s in STATES}
    masses = {(s,a):sum(counts[s][a].values()) for s in STATES for a in AGES}
    total = sum(masses.values())
    q = {(s,a):{c:F(counts[s][a][c],masses[s,a]) for c in CATS} for s,a in masses}
    results = []
    for radius in RADII:
        lows, highs = [],[]
        for s,a in masses:
            lo,hi = difference_bounds(models[s]['calibrated_blend'][a],
                                     models[s]['state_age'][a],q[s,a],radius)
            lows.append(F(masses[s,a],total)*lo)
            highs.append(F(masses[s,a],total)*hi)
        low,high = sum(lows),sum(highs)
        results.append({'per_cell_total_variation_radius':str(radius),
                        'minimum_blend_minus_local_brier':float(low),
                        'maximum_blend_minus_local_brier':float(high),
                        'blend_strictly_better_for_all_allowed_outcomes':high<0,
                        'local_strictly_better_for_some_allowed_outcomes':high>0})
    return {'schema':'institutional-lab/mobility-outcome-robustness/v1',
            'state_weight':fit['state_weight'],'calibration_years':[2022,2023],
            'prediction_year':2023,'evaluation_year':2024,'cell_count':len(masses),
            'results':results,
            'source_sha256':{str(y):{n:hashlib.sha256(b).hexdigest() for n,b in bs.items()}
                            for y,bs in ((2022,old_blobs),(2023,prior_blobs),(2024,blobs))},
            'scope':'Fixed predictions and target population weights. Each state-age conditional '
                    'outcome distribution can independently vary in a declared TV ball. These are '
                    'assumed adversarial scenarios, not estimated error or confidence intervals. '
                    'No MOE/covariance calibration, count reconciliation across cells, structural-zero '
                    'constraint, untouched validation, causal effect or institutional conclusion. '
                    'All categories allowed; bounds need not correspond to feasible survey revisions. '
                    'No model/default or Lean theorem change.'}

if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2))
