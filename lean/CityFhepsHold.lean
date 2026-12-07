import Lean

namespace CityFhepsHold

def collectible (face cash : Nat) (timely : Bool) : Nat :=
  if timely then min face cash else 0

def outstanding (face cash : Nat) (timely : Bool) : Nat :=
  face - collectible face cash timely

theorem advance_enables_hold_iff (w k i : Nat) :
    (k ≤ w+i ∧ ¬k ≤ w) ↔ (w < k ∧ k ≤ w+i) := by
  omega

theorem matched_post_signing_cash (w k i x : Nat) (holds : k ≤ w) :
    w+i-k+x = w-k+i+x := by
  omega

theorem collection_cannot_exceed_face_or_cash (face cash : Nat) (timely : Bool) :
    collectible face cash timely ≤ face ∧ collectible face cash timely ≤ cash := by
  cases timely <;> simp [collectible, Nat.min_le_left, Nat.min_le_right]

theorem principal_conservation (face cash : Nat) (timely : Bool) :
    outstanding face cash timely + collectible face cash timely = face := by
  have h := (collection_cannot_exceed_face_or_cash face cash timely).1
  unfold outstanding
  omega

theorem extra_hold_failure_gap (w k i x : Nat) (funded : k ≤ w+i) :
    outstanding i (w+i-k+x) true = k-(w+x) := by
  simp [outstanding, collectible]
  omega

theorem full_recovery_iff (w k i x : Nat) (funded : k ≤ w+i) :
    outstanding i (w+i-k+x) true = 0 ↔ k ≤ w+x := by
  rw [extra_hold_failure_gap w k i x funded]
  omega

theorem late_gate_preserves_principal (face cash : Nat) :
    collectible face cash false = 0 ∧ outstanding face cash false = face := by
  simp [collectible, outstanding]

end CityFhepsHold
