"""Ex-post labor-stock accounting diagnostics, never future-informed forecasts."""
import math
from .empirical_labor import _vector, _sum, STATES, source_accounting


def decompose_endpoint(predicted, observed):
    """Decompose signed stock errors using forecast composition as allocation.

    Both totals must be positive. Shares are formed before scaling to avoid
    overflowing the product of two large masses. Absolute errors do not add.
    """
    predicted,observed=_vector(predicted),_vector(observed)
    pt,ot=_sum(predicted),_sum(observed)
    if pt<=0 or ot<=0: raise ValueError('positive forecast and observed totals required')
    shares=tuple(v/pt for v in predicted)
    matched=tuple(v*ot for v in shares)
    composition=tuple(_sum((p,-o)) for p,o in zip(matched,observed))
    mismatch=_sum((pt,-ot))
    total_component=tuple(v*mismatch for v in shares)
    raw=tuple(_sum((p,-o)) for p,o in zip(predicted,observed))
    residual=tuple(_sum((e,-c,-t)) for e,c,t in zip(raw,composition,total_component))
    if any(abs(v)>1e-10*max(1.,pt,ot) for v in residual):
        raise ValueError('endpoint decomposition numerical reconciliation failed')
    return dict(predicted_total=pt,observed_total=ot,total_mismatch=mismatch,
                forecast_shares=shares,ex_post_mass_matched_stocks=matched,
                raw_signed_error=raw,composition_signed_error=composition,
                total_component_signed_error=total_component,additive_residual=residual,
                interpretation='Ex-post diagnostic using observed endpoint total; not a forecast or causal attribution')


def reconcile_scope_path(rows):
    """Reconcile total change over consecutive source rows; first is origin.

    Caller supplies the interval; dates must be contiguous calendar months.
    Control adjustments may be signed. They are not identified demographic flows.
    """
    from .empirical_labor_adaptive import month_index
    if not isinstance(rows,(list,tuple)) or len(rows)<2 or any(not isinstance(r,dict) for r in rows):
        raise ValueError('at least two consecutive source rows required')
    indices=[month_index(row.get('month')) for row in rows]
    if any(b!=a+1 for a,b in zip(indices,indices[1:])):raise ValueError('consecutive monthly rows required')
    months=[]
    for previous,current in zip(rows,rows[1:]):
        ledger=source_accounting(previous,current)
        initial=_sum(_vector(tuple(previous[s] for s in STATES)))
        final=_sum(_vector(tuple(current[s] for s in STATES)))
        net=_sum(tuple(current['O'+s] for s in STATES)+tuple(-current[s+'O'] for s in STATES))
        source_residual=_sum(tuple(ledger['origin_residual_thousands'])+tuple(-v for v in ledger['destination_residual_thousands']))
        change=_sum((final,-initial))
        residual=_sum((change,-net,-source_residual))
        months.append(dict(month=current['month'],net_scope=net,total_change=change,
                           source_accounting=ledger,source_reconciliation=source_residual,identity_residual=residual))
    total_change=_sum((_sum(tuple(rows[-1][s] for s in STATES)),-_sum(tuple(rows[0][s] for s in STATES))))
    net_scope=_sum(r['net_scope'] for r in months)
    source_residual=_sum(r['source_reconciliation'] for r in months)
    return dict(observed_total_change=total_change,cumulative_net_scope=net_scope,
                total_change_minus_net_scope=_sum((total_change,-net_scope)),
                cumulative_source_reconciliation=source_residual,
                identity_residual=_sum((total_change,-net_scope,-source_residual)),months=months,
                identity='observed total change = net scope + sum(origin reconciliation - destination reconciliation)')
