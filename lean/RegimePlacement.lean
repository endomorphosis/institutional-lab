import Std.Tactic

namespace RegimePlacement

inductive Rule where
  | neo | vote | hereditary
  deriving DecidableEq

abbrev Placement := Fin 3 → Rule

def placement (a b c : Rule) : Placement :=
  fun i => if i.val = 0 then a else if i.val = 1 then b else c

def panel : List Placement :=
  open Rule in
  [placement neo vote hereditary, placement neo hereditary vote,
   placement vote neo hereditary, placement vote hereditary neo,
   placement hereditary neo vote, placement hereditary vote neo]

def countAt (site : Fin 3) (rule : Rule) : Nat :=
  (panel.filter fun p => p site == rule).length

theorem balanced (site : Fin 3) (rule : Rule) : countAt site rule = 2 := by
  have h : site.val = 0 ∨ site.val = 1 ∨ site.val = 2 := by omega
  rcases h with h | h | h <;> cases rule <;> simp [countAt, panel, placement, h] <;> decide

def swapGap (neo vote : Int) : Int := neo - vote

def exitInteraction (neoOff voteOff neoOn voteOn : Int) : Int :=
  swapGap neoOn voteOn - swapGap neoOff voteOff

theorem interaction_eq_differential_exit (neoOff voteOff neoOn voteOn : Int) :
    exitInteraction neoOff voteOff neoOn voteOn =
      (neoOn - neoOff) - (voteOn - voteOff) := by
  simp only [exitInteraction, swapGap]
  omega

theorem interaction_reverses_orientation (neoOff voteOff neoOn voteOn : Int) :
    exitInteraction voteOff neoOff voteOn neoOn =
      -exitInteraction neoOff voteOff neoOn voteOn := by
  simp only [exitInteraction, swapGap]
  omega

end RegimePlacement
