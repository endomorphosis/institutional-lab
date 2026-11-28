import Std.Tactic

namespace BilateralSuppression

/-- Each entry pairs an off-diagonal observed value (if published) with a completion value. -/
def publishedMass : List (Option Nat × Nat) → Nat
  | [] => 0
  | (seen, _) :: rest => seen.getD 0 + publishedMass rest

def suppressedMass : List (Option Nat × Nat) → Nat
  | [] => 0
  | (none, n) :: rest => n + suppressedMass rest
  | (some _, _) :: rest => suppressedMass rest

def completedMass : List (Option Nat × Nat) → Nat
  | [] => 0
  | (_, n) :: rest => n + completedMass rest

def agrees : List (Option Nat × Nat) → Prop
  | [] => True
  | (none, _) :: rest => agrees rest
  | (some k, n) :: rest => k = n ∧ agrees rest

/-- Fixed published entries, including numeric zeros, leave all residual mass to suppressed entries. -/
theorem mass_partition (rows : List (Option Nat × Nat)) (h : agrees rows) :
    completedMass rows = publishedMass rows + suppressedMass rows := by
  induction rows with
  | nil => rfl
  | cons head rest ih =>
    obtain ⟨seen, n⟩ := head
    cases seen with
    | none =>
      have hh : agrees rest := h
      simp [completedMass, publishedMass, suppressedMass, ih hh]
      omega
    | some k =>
      have hh : k = n ∧ agrees rest := h
      simp [completedMass, publishedMass, suppressedMass, ih hh.2, hh.1]
      omega

theorem residual_mass (rows : List (Option Nat × Nat)) (total : Nat)
    (h : agrees rows) (ht : completedMass rows = total) :
    suppressedMass rows = total - publishedMass rows := by
  have hp := mass_partition rows h
  omega

theorem published_zero_fixes_cell (n : Nat) (rest : List (Option Nat × Nat))
    (h : agrees ((some 0, n) :: rest)) : n = 0 := by
  exact (show 0 = n ∧ agrees rest from h).1.symm

theorem suppressed_preserves_agreement (n : Nat) (rest : List (Option Nat × Nat)) :
    agrees ((none, n) :: rest) ↔ agrees rest := by
  rfl

end BilateralSuppression
