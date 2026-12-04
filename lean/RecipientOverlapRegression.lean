import RecipientOverlap

open RecipientOverlap

example : lower 145798 41812 110551 = 6565 := by decide
example : upper 145798 41812 110551 327 13469 = 20361 := by decide
example : min (41812 : Int) 110551 = 41812 := by decide
example : lower 125301 21543 101043 = 0 := by decide
example : upper 125301 21543 101043 60 10651 = 7996 := by decide
