import PairedBallotOption

open PairedBallotOption

example : alwaysSum 42378 0 0 21126 1 3 = 63504 := by decide
example : informedSum 21252 21126 21126 0 1 3 = 105756 := by decide
example : informedSum 21252 21126 21126 0 1 3 - alwaysSum 21252 21126 21126 0 1 3
    = 42252 := by decide
example : informedSum 0 1 0 0 3 3 = alwaysSum 0 1 0 0 3 3 := by decide
