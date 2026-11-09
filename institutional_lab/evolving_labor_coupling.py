"""Explicit alternative transports through the shared evolving-exit engine."""
from fractions import Fraction as F
from .evolving_labor_exit import _evolving_engine
from .labor_coupling import COUPLINGS
from .empirical_exit_game import _hash


def coupled_labor_distribution(residents, *, initial_labor_states, labor_matrix, state_owner_values,
                               destination_capacity,gains_per_resident,coupling='independent',epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(coupling) is not str or coupling not in COUPLINGS:raise ValueError('declared coupling required')
    result=_evolving_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,
        state_owner_values=state_owner_values,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        coupling=coupling,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/evolving-labor-coupling/v1'
    result['coupling']=coupling;result['category_order']=['E','U','N']
    result['inputs']['coupling']=coupling;result['input_sha256']=_hash(result['inputs'])
    result['timing']=result['timing'].replace('independent one-step','declared coupled one-step')
    result['limitations']=[line for line in result['limitations'] if 'conditionally independent' not in line]
    result['limitations']+=['Labor matrix is policy-invariant. Cross-resident coupling is stipulated, not measured from CPS marginals; no causal institutional employment effect is inferred.',
        'Quantile couplings use arbitrary nominal E/U/N ordering; scenarios are not sharp uncertainty bounds or optimized extrema.']
    return result
