"""Retrospective leave-one-state-out coefficient transfer, not an untouched holdout."""
from fractions import Fraction as F
from math import fsum
import hashlib
import json
from .ingest import AGES, ROOT, load_verified
from .geographic import STATES, extract_panel, load_state_prior
from .temporal import CATS, _counts, _score
from .shrinkage import load_calibration, constrained_coefficient, calibrate

METHODS = ('state_age', 'rest_national_age', 'fixed_half', 'global_weight_rest_prior', 'crossfit')

def training_counts(panel, held_out):
    if held_out not in STATES:
        raise ValueError('Unknown excluded state')
    states = tuple(s for s in STATES if s != held_out)
    if not all(s in panel for s in states):
        raise ValueError('Require every nonexcluded state')
    # Deliberately never consume excluded-state or supplied national rows.
    return {s: _counts(panel[s]) for s in states}

def rest_profile(counts):
    totals = {a: {c: sum(counts[s][a][c] for s in counts) for c in CATS} for a in AGES}
    return {a: {c: F(totals[a][c],sum(totals[a].values())) for c in CATS} for a in AGES}

def fit_fold(prior, outcomes, held_out):
    old, observed = training_counts(prior,held_out), training_counts(outcomes,held_out)
    national = rest_profile(old)
    total = sum(sum(r.values()) for rows in observed.values() for r in rows.values())
    aa,bb = [],[]
    for s in old:
        for age in AGES:
            n, oldn = sum(observed[s][age].values()), sum(old[s][age].values())
            for cat in CATS:
                d = F(old[s][age][cat],oldn)-national[age][cat]
                residual = F(observed[s][age][cat],n)-national[age][cat]
                aa.append(float(F(n,total)*d*d))
                bb.append(float(F(n,total)*d*residual))
    return constrained_coefficient(fsum(aa),fsum(bb))

def predict(prior, held_out, alpha, global_alpha):
    if any(type(x) not in (int,F) or not 0<=x<=1 for x in (alpha,global_alpha)):
        raise ValueError('Require exact convex weights')
    national = rest_profile(training_counts(prior,held_out))
    local_counts = _counts(prior[held_out])
    local = {a:{c:F(local_counts[a][c],sum(local_counts[a].values())) for c in CATS} for a in AGES}
    return {m:{a:{c:w*local[a][c]+(1-w)*national[a][c] for c in CATS} for a in AGES}
            for m,w in zip(METHODS,(F(1),F(0),F(1,2),global_alpha,alpha))}

def evaluate():
    older, old_blobs = load_calibration()
    prior, prior_blobs = load_state_prior()
    global_alpha = F(calibrate(older,prior)['state_weight'])
    weights = {s:fit_fold(older,prior,s) for s in STATES}
    models = {s:predict(prior,s,weights[s],global_alpha) for s in STATES}
    target_blobs = load_verified(ROOT)  # All coefficients and predictions already fixed.
    target = extract_panel(target_blobs['acsdt1y2024-b07001.dat'],target_blobs['B07001.json'])
    counts = {s:_counts(target[s]) for s in STATES}
    populations = {s:sum(sum(r.values()) for r in counts[s].values()) for s in STATES}
    total = sum(populations.values())
    exact, by_state = {},{}
    for s in STATES:
        exact[s]={}
        for m in METHODS:
            scores = {a:_score(models[s][m][a],{c:F(counts[s][a][c],sum(counts[s][a].values())) for c in CATS}) for a in AGES}
            exact[s][m]={k:sum(F(sum(counts[s][a].values()),populations[s])*scores[a][k] for a in AGES)
                         for k in ('total_variation','excess_brier')}
        by_state[s]={'state_weight':str(weights[s]),'scores':{m:{k:float(v) for k,v in x.items()} for m,x in exact[s].items()}}
    summaries={label:{m:{k:fsum(float(w[s]*exact[s][m][k]) for s in STATES)
                         for k in ('total_variation','excess_brier')} for m in METHODS}
               for label,w in (('target_population',{s:F(populations[s],total) for s in STATES}),
                               ('equal_state',{s:F(1,len(STATES)) for s in STATES}))}
    wins={m:{k:sum(exact[s]['crossfit'][k]<exact[s][m][k] for s in STATES)
             for k in ('total_variation','excess_brier')} for m in METHODS if m!='crossfit'}
    return {'schema':'institutional-lab/geographic-coefficient-transfer/v1', 'calibration_years':[2022,2023],
            'prediction_year':2023,'evaluation_year':2024,'global_state_weight':str(global_alpha),
            'by_state':by_state,'summaries':summaries,'crossfit_lower_state_counts':wins,
            'source_sha256':{str(y):{n:hashlib.sha256(b).hexdigest() for n,b in blobs.items()}
                             for y,blobs in ((2022,old_blobs),(2023,prior_blobs),(2024,target_blobs))},
            'scope':'Each fold excludes its state from coefficient fitting and from pooled prior profiles. '
                    'Prediction intentionally retains the excluded state\'s 2023 local profile. '
                    'Global-weight comparator retains all-state coefficient fitting but uses the same excluded-state pooled prior. '
                    'Retrospective development: 2024 was already inspected, folds overlap and are not independent trials. '
                    'No untouched validation, sampling uncertainty, causal policy effect, institutional ranking or default change. '
                    'Endpoint shares are not migration hazards; geographic structural-zero limitations remain.'}

if __name__=='__main__': print(json.dumps(evaluate(),indent=2))
