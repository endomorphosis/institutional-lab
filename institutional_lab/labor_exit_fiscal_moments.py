"""Exact path-risk moments for synthetic discounted fiscal totals."""
from fractions import Fraction as F
from .labor_exit_fiscal import _fiscal_engine


def fiscal_moment_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                               destination_capacity,gains_per_resident,valuation_mode='rolling',epsilon=F(1,10),initial_profile='HH',ticks=3):
    """Rewards exclude extraction; moments exclude terminal continuation PV."""
    result=_fiscal_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,net_rewards=net_rewards,
        discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        valuation_mode=valuation_mode,_moments=True,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/labor-exit-fiscal-moments/v1'
    result['limitations']+=['Fiscal variance/covariance are exact conditional path variation under stipulated rules, not empirical uncertainty, confidence intervals or measured fiscal risk.',
        'Cross-time and cross-owner dependence is preserved through merged states; step variances are not summed as independent.',
        'Only total gains-plus-net-receipts moments are computed; separate component variances or terminal-value uncertainty are not supplied.']
    return result
