import Std

namespace ScoreExitCapacity

/-- In the shared-route stratum, both demand groups can use either destination.
    Actual departures are bounded by the total number of receiving slots. -/
def additional (baseline informed capacity : Nat) : Nat :=
  min capacity (baseline + informed) - min capacity baseline

/-- The exact capacity that matters to deterrence is what remains after
    baseline demand, not capacity or total realized exits in isolation. -/
theorem residual_capacity (q m c : Nat) :
    additional q m c = min m (c - q) := by
  unfold additional
  simp only [Nat.min_def]
  split <;> split <;> split <;> omega

theorem saturated_both_actions (q m c : Nat) (h : c ≤ q) :
    additional q m c = 0 := by
  rw [residual_capacity]
  have hz : c - q = 0 := by omega
  simp [hz]

theorem no_independent_observers (q c : Nat) :
    additional q 0 c = 0 := by
  rw [residual_capacity]
  simp

/-- Display's private score advantage minus the value of the extra departures
    in the shared-route stratum. -/
def displayMargin (premium loss : Int) (q m c : Nat) : Int :=
  premium - loss * (additional q m c : Int)

/-- This margin is the difference between the two full settled payoffs. -/
theorem settled_payoff_difference (base premium loss : Int) (q m c : Nat) :
    (base + premium - loss * ((min c (q + m) : Nat) : Int)) -
      (base - loss * ((min c q : Nat) : Int)) = displayMargin premium loss q m c := by
  have h : min c q ≤ min c (q + m) := by
    simp only [Nat.min_def]
    split <;> split <;> omega
  unfold displayMargin additional
  rw [Int.ofNat_sub h, Int.mul_sub]
  omega

theorem service_weakly_preferred_iff (premium loss : Int) (q m c : Nat) :
    displayMargin premium loss q m c ≤ 0 ↔ premium ≤ loss * ((min m (c - q) : Nat) : Int) := by
  unfold displayMargin
  rw [residual_capacity]
  omega

theorem display_persists_at_saturation (premium loss : Int) (q m c : Nat)
    (h : c ≤ q) (pos : 0 < premium) : 0 < displayMargin premium loss q m c := by
  simpa [displayMargin, saturated_both_actions q m c h] using pos

/-- The pinned parameters switch behavior precisely once two residents can
    respond differentially. No claim is made about the idle comparison here. -/
theorem pinned_switch (q m c : Nat) :
    displayMargin 4 3 q m c ≤ 0 ↔ 2 ≤ m ∧ q + 2 ≤ c := by
  rw [service_weakly_preferred_iff]
  simp only [Nat.min_def]
  split <;> omega

end ScoreExitCapacity
