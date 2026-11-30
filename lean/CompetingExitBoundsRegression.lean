import CompetingExitBounds
open CompetingExitBounds

example : Completion [[-3, 1], [2, 5]] [-3, 2] :=
  .cons (by decide) (.cons (by decide) .nil)

example : Completion [[-3, 1], [2, 5]] [1, 5] :=
  .cons (by decide) (.cons (by decide) .nil)

example : ¬ Completion [[-3, 1], [2, 5]] [-3, 6] := by
  intro h
  cases h with
  | cons _ rest =>
      cases rest with
      | cons hbad _ => simp at hbad
