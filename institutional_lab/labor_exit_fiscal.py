"""Expected realized-flow ledger, separate from myopic continuation values."""
from fractions import Fraction as F
from .empirical_labor_exit_bridge import labor_owner_values
from .evolving_labor_exit import _evolving_engine
from .empirical_exit_game import _hash,_jsonable


def _fiscal_engine(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                        destination_capacity,gains_per_resident,valuation_mode='rolling',_moments=False,_admission_rule='priority',_revision_rule='asynchronous',epsilon=F(1,10),initial_profile='HH',ticks=3):
    """net_rewards are stipulated net receipts EXCLUDING extraction gains.

    Both realized D policies collect from pre-exit current residents at t;
    only survivors collect state rewards at t+1 after labor transitions.
    """
    if type(valuation_mode) is not str or valuation_mode not in ('rolling','declining'):raise ValueError('rolling or declining valuation mode required')
    if type(initial_horizon) is not int or not 0<=initial_horizon<=12:raise ValueError('initial horizon in [0,12] required')
    if type(ticks) is not int or not 0<=ticks<=3 or (valuation_mode=='declining' and ticks>initial_horizon):raise ValueError('bounded ticks and nonnegative remaining horizon required')
    horizons=[initial_horizon-t if valuation_mode=='declining' else initial_horizon for t in range(ticks+1)]
    calculations=[labor_owner_values(labor_matrix,net_rewards,discount,h) for h in horizons]
    schedule=[c['state_owner_pv'] for c in calculations]
    result=_evolving_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,state_owner_values=schedule[0],
        state_value_schedule=schedule,admission_rule=_admission_rule,revision_rule=_revision_rule,fiscal_moments=_moments,fiscal_spec=(calculations[0]['rewards'],calculations[0]['discount']),
        destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/labor-exit-fiscal/v1'
    result['inputs'].update(_jsonable(dict(net_rewards=calculations[0]['rewards'],discount=calculations[0]['discount'],initial_horizon=initial_horizon,valuation_mode=valuation_mode)))
    result['input_sha256']=_hash(result['inputs']);result['valuation_schedule']=_jsonable([dict(opportunity=t,remaining_horizon=h,state_owner_pv=v) for t,(h,v) in enumerate(zip(horizons,schedule))])
    result['limitations']=[line for line in result['limitations'] if 'Fixed state valuation beliefs' not in line]
    result['limitations']+=['Continuation values determine myopic decisions and ignore future endogenous exits/policies; they are not Bellman-optimal realized receipts.',
        'Net state rewards exclude extraction. Realized D gains use pre-exit resident counts and may be collected from residents departing in the same opportunity.',
        'Opportunity t extraction discounted by delta^t; survivor next-period reward after labor transition discounted by delta^(t+1). Initial opportunity is t=0.',
        'Ledger totals exclude terminal continuation PV, destination benefit and resident welfare. They are exact expected conditional synthetic flows, not observed revenue or causal effects.']
    return result


def fiscal_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                        destination_capacity,gains_per_resident,valuation_mode='rolling',epsilon=F(1,10),initial_profile='HH',ticks=3):
    """Expected flows; net_rewards excludes the separately stipulated extraction."""
    return _fiscal_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,net_rewards=net_rewards,
        discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        valuation_mode=valuation_mode,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
