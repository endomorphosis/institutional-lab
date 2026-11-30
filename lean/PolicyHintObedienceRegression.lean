import PolicyHintObedience
open PolicyHintObedience

-- A recommendation can be weakly obedient before any informative hint,
-- yet fail under even a hint with a 3:2 likelihood ratio.
example : obey 1 1 2 (-2) ∧ ¬ obey 3 2 2 (-2) := by unfold obey; decide

example : obey 3 2 3 (-2) ∧ ¬ obey 1 0 3 (-2) := by unfold obey; decide

example : obey 3 2 3 (-2) → obey 5 5 3 (-2) :=
  garbling 3 2 3 (-2) 1 1 (by decide) (by decide)
