import Std

namespace RoutedLevySupport

/-- Support is bounded by the fixed target and by the levy limit. -/
def supported (target limit : Nat) : Nat := min target limit

/-- Incremental support loss is relative to the matched restraint baseline. -/
def incremental (target baseline limitLoss : Nat) : Nat :=
  supported target baseline - supported target (baseline - limitLoss)

theorem shortfall_increase (target baseline loss : Nat) :
    (target - supported target (baseline - loss)) -
      (target - supported target baseline) = incremental target baseline loss := by
  have h : supported target (baseline - loss) ≤ supported target baseline := by
    unfold supported
    omega
  have hb : supported target baseline ≤ target := Nat.min_le_left ..
  unfold incremental
  omega

theorem no_loss_iff (target baseline loss : Nat) (hl : loss ≤ baseline) :
    incremental target baseline loss = 0 ↔ loss = 0 ∨ target ≤ baseline - loss := by
  unfold incremental supported
  omega

theorem incremental_is_loss_above_available_headroom
    (target baseline loss : Nat) (hl : loss ≤ baseline) :
    incremental target baseline loss = loss - (baseline - target) := by
  unfold incremental supported
  omega

theorem incremental_monotone (target baseline low high : Nat) (h : low ≤ high) :
    incremental target baseline low ≤ incremental target baseline high := by
  unfold incremental supported
  omega

/-- Nonnegative rate-weighted outside capacity preserves sharp endpoints
    when the local capacity lost is fixed for the departure cohort. -/
theorem bounded_by_attainable_extrema
    (target baseline localLevyLoss priorRate outsideLo outside outsideHi : Nat)
    (hlo : outsideLo ≤ outside) (hhi : outside ≤ outsideHi) :
    incremental target baseline (localLevyLoss + priorRate * outsideLo) ≤
      incremental target baseline (localLevyLoss + priorRate * outside) ∧
    incremental target baseline (localLevyLoss + priorRate * outside) ≤
      incremental target baseline (localLevyLoss + priorRate * outsideHi) := by
  exact ⟨incremental_monotone _ _ _ _ (Nat.add_le_add_left (Nat.mul_le_mul_left _ hlo) _),
    incremental_monotone _ _ _ _ (Nat.add_le_add_left (Nat.mul_le_mul_left _ hhi) _)⟩

/-- The fiscal channel enters private incentives only through an explicit
    nonnegative owner exposure. Both fiscal endpoints yield payoff endpoints. -/
theorem private_gain_bounds
    (immediate other exposure lossLo loss lossHi : Nat)
    (hlo : lossLo ≤ loss) (hhi : loss ≤ lossHi) :
    (immediate : Int) - (other + exposure * lossHi : Nat) ≤
      (immediate : Int) - (other + exposure * loss : Nat) ∧
    (immediate : Int) - (other + exposure * loss : Nat) ≤
      (immediate : Int) - (other + exposure * lossLo : Nat) := by
  have h₁ := Nat.mul_le_mul_left exposure hlo
  have h₂ := Nat.mul_le_mul_left exposure hhi
  omega

end RoutedLevySupport
