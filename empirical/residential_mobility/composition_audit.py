"""Retrospective scoring-population sensitivity, not population forecasting."""
from fractions import Fraction as F
import hashlib
import json
from .ingest import AGES, ROOT, load_verified
from .geographic import STATES, METRICS, extract_panel, load_state_prior
from .temporal import CATS, _counts, _score
from .shrinkage import METHODS, load_calibration, calibrate, blend_baselines

def cell_weights(panel):
    counts = {s: _counts(panel[s]) for s in STATES}
    masses = {(s,a): sum(counts[s][a].values()) for s in STATES for a in AGES}
    total = sum(masses.values())
    return {cell: F(n,total) for cell,n in masses.items()}

def audit(models, reference, target):
    """Same predictions and target conditional shares under two population weights."""
    prior_w, target_w = cell_weights(reference), cell_weights(target)
    counts = {s: _counts(target[s]) for s in STATES}
    losses = {m: {} for m in METHODS}
    for s,a in prior_w:
        q = {c:F(counts[s][a][c],sum(counts[s][a].values())) for c in CATS}
        for m in METHODS:
            losses[m][s,a] = _score(models[s][m][a],q)
    tv = sum(abs(target_w[c]-prior_w[c]) for c in prior_w)/2
    scores, shifts = {}, {}
    for m in METHODS:
        scores[m], shifts[m] = {}, {}
        for k in METRICS:
            before = sum(prior_w[c]*losses[m][c][k] for c in prior_w)
            after = sum(target_w[c]*losses[m][c][k] for c in prior_w)
            direct = sum((target_w[c]-prior_w[c])*losses[m][c][k] for c in prior_w)
            span = max(v[k] for v in losses[m].values())-min(v[k] for v in losses[m].values())
            assert after-before == direct
            assert abs(direct) <= tv*span
            scores[m][k] = {'prior_population':float(before),'target_population':float(after)}
            shifts[m][k] = {'target_minus_prior':float(direct),
                           'absolute_shift_bound':float(tv*span)}
    comparisons = {label:{k:float(sum(w[c]*(losses['calibrated_blend'][c][k]
                                           -losses['state_age'][c][k]) for c in w))
                          for k in METRICS}
                   for label,w in (('prior_population',prior_w),('target_population',target_w))}
    return {'scores':scores,'composition_only_shifts':shifts,
            'calibrated_minus_state_age':comparisons,
            'weight_total_variation':float(tv),
            'cell_weights':{s:{a:{'prior':str(prior_w[s,a]),'target':str(target_w[s,a])}
                               for a in AGES} for s in STATES}}

def evaluate():
    older, old_blobs = load_calibration()
    prior, prior_blobs = load_state_prior()
    fit = calibrate(older,prior)
    models = blend_baselines(prior,F(fit['state_weight']))
    target_blobs = load_verified(ROOT)
    target = extract_panel(target_blobs['acsdt1y2024-b07001.dat'],target_blobs['B07001.json'])
    return {'schema':'institutional-lab/mobility-composition-audit/v1',
            'state_weight':fit['state_weight'],'calibration_years':[2022,2023],
            'prediction_and_reference_population_year':2023,'target_year':2024,
            'audit':audit(models,prior,target),
            'source_sha256':{str(y):{n:hashlib.sha256(b).hexdigest() for n,b in blobs.items()}
                            for y,blobs in ((2022,old_blobs),(2023,prior_blobs),(2024,target_blobs))},
            'scope':'Same fitted coefficient, predictions and 2024 conditional outcomes; only state-age '
                    'scoring weights change. Prior weights are available before 2024 but this audit was '
                    'designed retrospectively, not prospectively issued or untouched validation. '
                    'Composition shifts are arithmetic reweighting, not causal demographic effects. '
                    'Bounds are deterministic score-range bounds, not uncertainty intervals. '
                    'Survey uncertainty, structural zeros and endpoint-versus-hazard limits remain. '
                    'No institutional ranking, default change, population forecast or Lean claim.'}

if __name__ == '__main__':
    print(json.dumps(evaluate(),indent=2))
