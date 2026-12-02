import Std

/-! Matched binary endpoint counts. Each cell describes the same unit at
both stages, so these identities do not interpret a blank endpoint. -/
namespace WaitlistOverlap

def initial (both lost : Nat) : Nat := both + lost

def later (both gained : Nat) : Nat := both + gained

def changed (lost gained : Nat) : Nat := lost + gained

theorem net_gain (both lost gained : Nat) :
    (later both gained : Int) - (initial both lost : Int) =
      (gained : Int) - (lost : Int) := by
  simp [initial, later]
  omega

theorem gross_excess (lost gained : Nat) :
    changed lost gained = (gained - lost) + (lost - gained) + 2 * min lost gained := by
  unfold changed
  omega

theorem strict_gap_if_both_directions (lost gained : Nat)
    (hl : 0 < lost) (hg : 0 < gained) :
    (gained - lost) + (lost - gained) < changed lost gained := by
  unfold changed
  omega

end WaitlistOverlap
