"""Prior-only categorical trend forecasts with exact simplex projection.

Fixed trend strengths are retrospective sensitivity scenarios, not tuned models.
"""
from fractions import Fraction as F
from math import fsum
import hashlib
import json
from .geographic import STATES, extract_panel, load_state_prior
from .ingest import AGES, ROOT, load_verified
from .shrinkage import load_calibration, _panel_counts
from .temporal import CATS, _score

STRENGTHS = {'state_age':F(0),'half_trend':F(1,2),'full_trend':F(1)}
METRICS = ('total_variation','excess_brier')


def project_simplex(values):
    """Unique Euclidean projection onto nonnegative unit-sum vectors, exactly."""
    values = tuple(values)
    if not values or any(type(v) not in (int,F) for v in values):
        raise ValueError('Require a nonempty vector of exact rational values')
    ordered = sorted(values,reverse=True)
    cumulative = F(0)
    threshold = None
    for size,value in enumerate(ordered,1):
        cumulative += value
        candidate = (cumulative-1)/size
        if value > candidate:
            threshold = candidate
    result = tuple(max(F(0),v-threshold) for v in values)
    if sum(result) != 1:
        raise ArithmeticError('Simplex projection did not conserve mass')
    return result


def extrapolate(older,prior,strength):
    """Extrapolate two complete category distributions, then project, not clip."""
    if type(strength) not in (int,F) or not 0 <= strength <= 1:
        raise ValueError('Require exact trend strength in [0,1]')
    for profile in (older,prior):
        if set(profile) != set(CATS) or any(type(v) not in (int,F) or v<0 for v in profile.values()) or sum(profile.values())!=1:
            raise ValueError('Require an exact five-category probability distribution')
    raw = tuple(prior[c]+strength*(prior[c]-older[c]) for c in CATS)
    projected = project_simplex(raw)
    return dict(zip(CATS,projected)), {
        'projected':raw!=projected,
        'negative_raw_categories':[c for c,v in zip(CATS,raw) if v<0],
        'l1_projection_adjustment_exact':str(sum(abs(p-v) for p,v in zip(projected,raw)))}


def fit(older_panel,prior_panel):
    """No target argument: both input panels must reconcile with national totals."""
    older,prior = _panel_counts(older_panel),_panel_counts(prior_panel)
    forecasts = {m:{} for m in STRENGTHS}
    adjustments = {m:[] for m in STRENGTHS}
    for state in STATES:
        for m in STRENGTHS:forecasts[m][state]={}
        for age in AGES:
            profiles = [{c:F(panel[state][age][c],sum(panel[state][age].values())) for c in CATS}
                        for panel in (older,prior)]
            for m,strength in STRENGTHS.items():
                prediction,diagnostic = extrapolate(*profiles,strength)
                forecasts[m][state][age]=prediction
                if diagnostic['projected']:
                    adjustments[m].append({'state':state,'age':age,**diagnostic})
    return forecasts,adjustments


def evaluate():
    older,older_blobs = load_calibration()
    prior,prior_blobs = load_state_prior()
    forecasts,adjustments = fit(older,prior)
    prediction_hashes = {m:hashlib.sha256(json.dumps(
        {s:{a:{c:str(v) for c,v in row.items()} for a,row in ages.items()} for s,ages in panel.items()},
        sort_keys=True).encode()).hexdigest() for m,panel in forecasts.items()}
    target_blobs = load_verified(ROOT)  # No target consumed before predictions freeze.
    target = _panel_counts(extract_panel(target_blobs['acsdt1y2024-b07001.dat'],target_blobs['B07001.json']))
    populations = {s:sum(sum(r.values()) for r in target[s].values()) for s in STATES}
    total = sum(populations.values())
    scores = {m:{} for m in STRENGTHS}
    state_scores = {s:{} for s in STATES}
    for m in STRENGTHS:
        for s in STATES:
            scores[m][s]={}
            for a in AGES:
                n=sum(target[s][a].values())
                result=_score(forecasts[m][s][a],{c:F(target[s][a][c],n) for c in CATS})
                scores[m][s][a]={k:result[k] for k in METRICS}
            state_scores[s][m]={k:sum(F(sum(target[s][a].values()),populations[s])*scores[m][s][a][k] for a in AGES) for k in METRICS}
    summaries = {label:{m:{k:fsum(float(weight(s,a)*scores[m][s][a][k]) for s in STATES for a in AGES)
                           for k in METRICS} for m in STRENGTHS}
                 for label,weight in (
                     ('target_population',lambda s,a:F(sum(target[s][a].values()),total)),
                     ('equal_state_target_age',lambda s,a:F(sum(target[s][a].values()),len(STATES)*populations[s])),
                     ('equal_state_age_cell',lambda s,a:F(1,len(STATES)*len(AGES))))}
    comparisons = {}
    for m in ('half_trend','full_trend'):
        comparisons[m]={}
        for k in METRICS:
            differences=[(scores[m][s][a][k]-scores['state_age'][s][a][k],s,a) for s in STATES for a in AGES]
            comparisons[m][k]={
                'improved_cells':sum(d<0 for d,_,_ in differences),
                'tied_cells':sum(d==0 for d,_,_ in differences),
                'worsened_cells':sum(d>0 for d,_,_ in differences),
                'improved_states':sum(state_scores[s][m][k]<state_scores[s]['state_age'][k] for s in STATES),
                'tied_states':sum(state_scores[s][m][k]==state_scores[s]['state_age'][k] for s in STATES),
                'worsened_states':sum(state_scores[s][m][k]>state_scores[s]['state_age'][k] for s in STATES),
                'largest_cell_losses':[{'state':s,'age':a,'difference_exact':str(d),'difference':float(d)}
                                       for d,s,a in sorted(differences,reverse=True)[:10] if d>0]}
    return {'schema':'institutional-lab/residential-mobility-trend/v1',
            'input_years':[2022,2023],'evaluation_year':2024,
            'trend_strengths':{m:str(v) for m,v in STRENGTHS.items()},
            'state_count':len(STATES),'age_cell_count':len(STATES)*len(AGES),
            'forecast_sha256':prediction_hashes,'projection_adjustments':adjustments,
            'summaries':summaries,'comparisons_to_persistence':comparisons,
            'by_state':{s:{m:{k:float(v) for k,v in row.items()} for m,row in methods.items()} for s,methods in state_scores.items()},
            'source_sha256':{str(y):{n:hashlib.sha256(b).hexdigest() for n,b in blobs.items()}
                             for y,blobs in ((2022,older_blobs),(2023,prior_blobs),(2024,target_blobs))},
            'scope':'Fixed prior-only category-share trend scenarios with Euclidean simplex projection. '
                    '2024 has already been inspected: retrospective model development, not an untouched holdout. '
                    'Strengths 0, 1/2 and 1 are sensitivity scenarios, not fitted or selected on 2024. '
                    'Exact rational cell forecasts/scores; binary64 aggregated summaries. No sampling uncertainty, '
                    'independent-state trials, migration hazards, institutional/causal conclusion or simulator default change. '
                    'Cross-sectional age bins are not tracked birth cohorts; state structural-zero limitations remain.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
