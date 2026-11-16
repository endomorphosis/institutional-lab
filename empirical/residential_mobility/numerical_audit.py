"""Exact-arithmetic audit of the existing binary64 calibration, not a new fit."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import json
from .geographic import STATES, fit_state_baselines, load_state_prior
from .ingest import AGES, GEO_ID
from .shrinkage import CATS, _panel_counts, calibrate, load_calibration


def exact_minimizer(a, b):
    if type(a) not in (int, F) or type(b) not in (int, F) or a < 0:
        raise ValueError('Require exact coefficients and nonnegative curvature')
    if a == 0:
        if b != 0:
            raise ValueError('Zero curvature requires zero cross term')
        return F(0)
    return min(F(1), max(F(0), F(b) / a))


def decimal_string(x):
    with localcontext() as ctx:
        ctx.prec = 50
        return str(Decimal(x.numerator) / Decimal(x.denominator))


def audit(prior, observed):
    models = fit_state_baselines(prior)
    counts = _panel_counts(observed)
    total = sum(sum(row.values()) for row in counts[GEO_ID].values())
    a = b = F(0)
    for state in STATES:
        for age in AGES:
            row = counts[state][age]
            n = sum(row.values())
            for cat in CATS:
                p = models[state]['national_age'][age][cat]
                d = models[state]['state_age'][age][cat] - p
                a += F(n, total) * d*d
                b += F(n, total) * d*(F(row[cat], n)-p)
    optimal = exact_minimizer(a, b)
    existing = F(calibrate(prior, observed)['state_weight'])
    # Difference of C-2*b*x+a*x*x; valid at interior and constrained boundaries.
    gap = (existing-optimal)*(a*(existing+optimal)-2*b)
    if gap < 0:
        raise AssertionError('Exact constrained optimum has negative regret')
    return {'schema':'institutional-lab/mobility-numerical-audit/v1',
            'transition':[2022,2023], 'display_precision':50,
            'existing_state_weight':str(existing),
            'exact_state_weight_decimal':decimal_string(optimal),
            'absolute_weight_error_decimal':decimal_string(abs(existing-optimal)),
            'exact_objective_regret_decimal':decimal_string(gap),
            'nonnegative_regret_verified_exactly':True,
            'scope':'Numerical audit only; no sampling uncertainty, holdout, causal or institutional claim. Existing fit unchanged.'}


def main():
    print(json.dumps(audit(load_calibration()[0], load_state_prior()[0]), indent=2))


if __name__ == '__main__':
    main()
