import Std

namespace LevyTargetReset

theorem common_gap_reconciles (benchmark target funded : Nat)
    (h₁ : funded ≤ target) (h₂ : target ≤ benchmark) :
    benchmark-funded = (benchmark-target) + (target-funded) := by
  omega

theorem matching_available_preserves_levy (benchmark available : Nat)
    (h : available ≤ benchmark) :
    min available available = min benchmark available := by
  rw [Nat.min_self, Nat.min_eq_right h]

theorem lowering_rate_cannot_improve_restored_support (target localMax dist lower higher : Nat)
    (h : lower ≤ higher) :
    min target (localMax+dist*lower) ≤ min target (localMax+dist*higher) := by
  have hd := Nat.mul_le_mul_left dist h
  omega

theorem restored_target_iff_rate_covers_residual (target localMax dist applied : Nat) :
    target ≤ localMax+dist*applied ↔ target-localMax ≤ dist*applied := by
  omega

/-- When period one meets its own target, replace its local rate by the
    observed split. The positive base licenses cross multiplication. -/
theorem first_target_threshold_when_funded
    (b d target localMax first priorShared r : Nat)
    (hb : 0 < b) (hs : b*r = first-priorShared) :
    target ≤ localMax+d*r ↔ b*(target-localMax) ≤ d*(first-priorShared) := by
  rw [restored_target_iff_rate_covers_residual, ← hs, Nat.mul_left_comm d b r]
  exact (Nat.mul_le_mul_left_iff hb).symm

theorem cap_already_sufficient_does_not_change_threshold
    (target localMax dist requested cap : Nat)
    (hc : target ≤ localMax+dist*cap) :
    target ≤ localMax+dist*(min requested cap) ↔ target ≤ localMax+dist*requested := by
  by_cases h : requested ≤ cap
  · rw [Nat.min_eq_left h]
  · have h' : cap ≤ requested := by omega
    have hm := Nat.mul_le_mul_left dist h'
    rw [Nat.min_eq_right h']
    exact ⟨fun _ => by omega, fun _ => hc⟩

theorem no_pool_no_rate_carryover (target localMax r₁ r₂ : Nat) :
    min target (localMax+0*r₁) = min target (localMax+0*r₂) := by
  simp

end LevyTargetReset
