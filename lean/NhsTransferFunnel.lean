import Lean

namespace InstitutionalLab.NhsTransferFunnel

theorem nested_gaps (n room accepted : Nat)
    (h₁ : accepted ≤ room) (h₂ : room ≤ n) :
    n - accepted = (n - room) + (room - accepted) := by omega

theorem capacity_only_sharp (a k total : Nat) :
    (∃ extra : Nat, extra ≤ k ∧ total = a + extra) ↔
      a ≤ total ∧ total ≤ a+k := by
  constructor
  · rintro ⟨x,hx,rfl⟩
    omega
  · intro h
    exact ⟨total-a, by omega, by omega⟩

theorem joint_sharp (a k w total : Nat) :
    (∃ x y : Nat, x ≤ k ∧ y ≤ w ∧ total = a+x+y) ↔
      a ≤ total ∧ total ≤ a+k+w := by
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    omega
  · intro h
    by_cases h' : total-a ≤ k
    · exact ⟨total-a,0,by omega,by omega,by omega⟩
    · exact ⟨k,total-a-k,by omega,by omega,by omega⟩

theorem target_possible (a k goal : Nat) :
    (∃ extra : Nat, extra ≤ k ∧ goal ≤ a+extra) ↔ goal ≤ a+k := by
  constructor
  · rintro ⟨x,hx,h⟩
    omega
  · intro h
    exact ⟨k,by omega,h⟩

theorem target_guaranteed (a k goal : Nat) :
    (∀ extra : Nat, extra ≤ k → goal ≤ a+extra) ↔ goal ≤ a := by
  constructor
  · intro h
    have h₀ := h 0 (Nat.zero_le k)
    omega
  · intro h extra _
    omega

theorem willingness_ceiling (accepted room goal : Nat) (h : accepted ≤ room) :
    (∃ c : Nat, c ≤ room-accepted ∧ goal ≤ accepted+c) ↔ goal ≤ room := by
  rw [target_possible]
  omega

theorem fixed_half_target_cutoffs (k : Nat) :
    (139 ≤ 70+k ↔ 69 ≤ k) ∧ (139 ≤ 70+k+27 ↔ 42 ≤ k) := by omega

end InstitutionalLab.NhsTransferFunnel
