"""Constructed allocation witnesses, not estimated exit behavior."""
import json
from .joint_exit_allocation import analyze,verify


def evaluate():
    scenarios=[
        ('one_shared_slot',[dict(id='positive',loss=5,destinations=['A']),dict(id='negative',loss=-10,destinations=['A'])],{'A':1},3),
        ('two_shared_slots',[dict(id='positive',loss=5,destinations=['A']),dict(id='negative',loss=-10,destinations=['A'])],{'A':2},3),
        ('bottleneck_not_total_capacity',[dict(id='one',loss=4,destinations=['A']),dict(id='two',loss=7,destinations=['A']),dict(id='three',loss=9,destinations=['A'])],{'A':1,'B':2},6),
        ('rerouting_needed',[dict(id='flexible',loss=4,destinations=['A','B']),dict(id='restricted',loss=7,destinations=['A'])],{'A':1,'B':1},10),
        ('guaranteed_at_max_count',[dict(id='one',loss=4,destinations=['A','B']),dict(id='two',loss=7,destinations=['A']),dict(id='three',loss=9,destinations=['B'])],{'A':1,'B':1},10)]
    cases=[]
    for name,rows,caps,gain in scenarios:
        result=analyze(rows,caps)
        if not verify(rows,caps,result):raise ArithmeticError('Certificate rejected')
        endpoint=result['frontier'][-1];low=endpoint['minimum']['loss'];high=endpoint['maximum']['loss']
        cases.append(dict(name=name,gain=gain,certificate=result,
            maximum_count_conclusion='restraint_for_every_allocation' if gain<=low else
                ('extraction_for_every_allocation' if gain>high else 'allocation_dependent_or_tied')))
    return dict(schema='institutional-lab/joint-exit-examples/v1',cases=cases,
        scope='Constructed identity/eligibility/capacity/signed-loss witnesses. Incentive classification assumes maximum-cardinality departure and baseline+gain-loss. '
              'No empirical population, causal effect, endogenous admission mechanism or Lean refinement claim.')


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
