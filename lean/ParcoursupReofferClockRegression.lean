import ParcoursupReofferClock

open ParcoursupReofferClock

example : (timely 1 0 2, timely 1 1 0, timely 1 3 2, timely 1 4 2) =
    (false, true, true, false) := by decide
example : (countTwo 3 3 4 6 1, countTwo 3 3 6 4 1) = (1, 1) := by decide
example : (countTwo 0 1 2 3 2, countTwo 0 1 3 2 2) = (2, 1) := by decide
