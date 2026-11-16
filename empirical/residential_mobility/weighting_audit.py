"""Calibration-objective sensitivity; not a holdout or fairness ranking."""
from fractions import Fraction as F
import json
from .geographic import STATES, fit_state_baselines, load_state_prior
from .ingest import AGES
from .shrinkage import CATS, _panel_counts, load_calibration
from .numerical_audit import exact_minimizer, decimal_string

SCHEMES = ('population', 'equal_state', 'equal_state_age')

def cell_weights(counts, scheme):
    if scheme not in SCHEMES:
        raise ValueError('Unknown calibration weighting')
    populations = {s: sum(sum(r.values()) for r in counts[s].values()) for s in STATES}
    total = sum(populations.values())
    return {(s,a): (F(sum(counts[s][a].values()),total) if scheme == 'population' else
                    F(sum(counts[s][a].values()),len(STATES)*populations[s]) if scheme == 'equal_state' else
                    F(1,len(STATES)*len(AGES))) for s in STATES for a in AGES}

def audit(prior, observed):
    models, counts = fit_state_baselines(prior), _panel_counts(observed)
    quadratics = {}
    for scheme in SCHEMES:
        weights = cell_weights(counts, scheme)
        a = b = c = F(0)
        for (s,age),w in weights.items():
            n = sum(counts[s][age].values())
            for cat in CATS:
                p = models[s]['national_age'][age][cat]
                d = models[s]['state_age'][age][cat]-p
                residual = F(counts[s][age][cat],n)-p
                a += w*d*d
                b += w*d*residual
                c += w*residual*residual
        quadratics[scheme] = (a,b,c)
    fitted = {s: exact_minimizer(a,b) for s,(a,b,c) in quadratics.items()}
    results = {}
    for scheme,(a,b,c) in quadratics.items():
        best = fitted[scheme]
        losses = {name:c-2*b*x+a*x*x for name,x in fitted.items()}
        regrets = {name:v-losses[scheme] for name,v in losses.items()}
        assert all(v >= 0 for v in regrets.values())
        results[scheme] = {'state_weight_decimal':decimal_string(best),
                          'calibration_losses':{n:decimal_string(v) for n,v in losses.items()},
                          'calibration_regrets':{n:decimal_string(v) for n,v in regrets.items()}}
    return {'schema':'institutional-lab/mobility-weighting-audit/v1','transition':[2022,2023],
            'results':results,'scope':'All fits use only 2022 profiles and 2023 observations. No 2024 outcomes used. Weights express different descriptive objectives, not a fairness verdict, sampling uncertainty or holdout. No default changed.'}

if __name__ == '__main__':
    print(json.dumps(audit(load_calibration()[0],load_state_prior()[0]),indent=2))
