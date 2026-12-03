import FounderPhaseReceipt

open FounderPhaseReceipt

example : streak observedZero [some 1, some 0, some 0, none, none] = true := by decide
example : streak observedZero [none, none, some 0, some 1] = false := by decide
example : streak observedZero [some 0, some 1, some 0] = false := by decide
