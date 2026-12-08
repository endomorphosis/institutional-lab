import PlebisciteAgenda
open PlebisciteAgenda

example : tally [(0,2,20),(1,0,23),(2,1,5)] = (48,33,45,20,0,28) := by decide
example : tally [(0,1,27),(1,2,9),(2,0,12)] = (48,33,45,36,0,12) := by decide
