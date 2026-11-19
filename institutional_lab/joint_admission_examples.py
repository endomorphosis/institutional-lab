"""Constructed comparisons of admission rules and feasible loss envelopes."""
import json
from .joint_admission_policy import compare
from .empirical_exit_game import _jsonable


def evaluate():
    cases=[]
    scenarios=[
      ('signed_one_slot',[dict(id='positive',loss=5,destinations=['A']),dict(id='negative',loss=-10,destinations=['A'])],
       {'A':1},{'positive':['A'],'negative':['A']},['positive','negative'],3),
      ('rerouting_gap',[dict(id='flexible',loss=4,destinations=['A','B']),dict(id='restricted',loss=7,destinations=['A'])],
       {'A':1,'B':1},{'flexible':['A','B'],'restricted':['A']},['flexible','restricted'],10),
      ('preferences_remove_gap',[dict(id='flexible',loss=4,destinations=['A','B']),dict(id='restricted',loss=7,destinations=['A'])],
       {'A':1,'B':1},{'flexible':['B','A'],'restricted':['A']},['flexible','restricted'],10),
      ('expected_not_every_draw',[dict(id='low',loss=2,destinations=['A']),dict(id='high',loss=10,destinations=['A'])],
       {'A':1},{'low':['A'],'high':['A']},['low','high'],5)]
    for name,rows,caps,prefs,order,gain in scenarios:
        cases.append(dict(name=name,**compare(rows,caps,prefs,order,gain=gain)))
    return _jsonable(dict(schema='institutional-lab/joint-admission-examples/v1',cases=cases,
        scope='Constructed fixed-priority and exact random-priority policies, no selected empirical allocation rule. '
              'Static unit demand and loss assumptions; current integrated simulator uses dynamic funded household requests and is unchanged.'))


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
