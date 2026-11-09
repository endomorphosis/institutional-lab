"""Finite remaining-horizon valuation in myopic coupled labor/exit dynamics."""
from fractions import Fraction as F
from .empirical_labor_exit_bridge import labor_owner_values
from .evolving_labor_exit import _evolving_engine
from .empirical_exit_game import _jsonable,_hash


def declining_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                           destination_capacity,gains_per_resident,epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(initial_horizon) is not int or not 0<=initial_horizon<=12:raise ValueError('initial horizon requires integer in [0,12]')
    if type(ticks) is not int or not 0<=ticks<=min(3,initial_horizon):raise ValueError('ticks must be integer in [0,min(3,initial_horizon)]')
    calculations=[labor_owner_values(labor_matrix,net_rewards,discount,h) for h in range(initial_horizon,initial_horizon-ticks-1,-1)]
    schedule=[c['state_owner_pv'] for c in calculations]
    result=_evolving_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,
        state_owner_values=schedule[0],state_value_schedule=schedule,destination_capacity=destination_capacity,
        gains_per_resident=gains_per_resident,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/declining-horizon-labor-exit/v1'
    result['valuation_schedule']=_jsonable([dict(opportunity=t,remaining_horizon=initial_horizon-t,state_owner_pv=row) for t,row in enumerate(schedule)])
    result['inputs'].update(_jsonable(dict(net_rewards=calculations[0]['rewards'],discount=calculations[0]['discount'],initial_horizon=initial_horizon)))
    result['input_sha256']=_hash(result['inputs'])
    result['limitations']=[x for x in result['limitations'] if 'Fixed state valuation beliefs' not in x]
    result['limitations']+=['At opportunity t, v_(H-t)=sum k=1..H-t delta^k P^k net_rewards. Terminal current PV uses H-ticks, with no second discount.',
        'Continuation values assume no further exits and fixed labor dynamics, ignoring future endogenous policies/departures: myopic valuation proxy, not Bellman-optimal planning.',
        'No realized or cumulative fiscal receipt ledger, removed-PV conservation or welfare interpretation. Immediate per-current-resident gain remains stipulated.']
    return result
