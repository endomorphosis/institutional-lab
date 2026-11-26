import Std

namespace CappedLaggedLevy

/-- Relation for the exact capped choice in common scaled units:
    either the target is met, or the cap is applied. -/
def Step (base dist target cap prior applied : Nat) : Prop :=
  applied ≤ cap ∧ base * applied + dist * prior ≤ target ∧
    (applied = cap ∨ base * applied + dist * prior = target)

def gap (base dist target prior applied : Nat) : Nat :=
  target - (base * applied + dist * prior)

theorem step_rate_within_cap (b d t c q r : Nat) (h : Step b d t c q r) : r ≤ c :=
  h.1

theorem shortfall_forces_cap (b d t c q r : Nat) (h : Step b d t c q r)
    (hshort : 0 < gap b d t q r) : r = c := by
  obtain ⟨_, _, hcap | hfull⟩ := h
  · exact hcap
  · simp [gap, hfull] at hshort

theorem limit_at_cap_recovers_iff (b d t c : Nat) :
    t ≤ b * c + d * c ↔ t ≤ (b + d) * c := by
  rw [Nat.add_mul]

theorem below_steady_requirement_forces_cap (b d t c q r : Nat)
    (h : Step b d t c q r) (hq : q ≤ c) (hcap : (b + d) * c < t) :
    r = c ∧ 0 < gap b d t q r := by
  revert hcap
  rw [Nat.add_mul]
  intro hcap
  have hb := Nat.mul_le_mul_left b h.1
  have hd := Nat.mul_le_mul_left d hq
  have hg : 0 < gap b d t q r := by
    unfold gap
    omega
  exact ⟨shortfall_forces_cap _ _ _ _ _ _ h hg, hg⟩

theorem persistent_gap_fixed_after_first (b d t c r : Nat)
    (h : Step b d t c c r) (hcap : (b+d)*c < t) :
    r = c ∧ gap b d t c r = t - (b+d)*c := by
  have hc := (below_steady_requirement_forces_cap _ _ _ _ _ _ h (Nat.le_refl c) hcap).1
  exact ⟨hc, by simp [gap, hc, Nat.add_mul]⟩

theorem next_ceiling_suffices_after_step (b d t c q r : Nat)
    (h : Step b d t c q r) (hq : q ≤ c) (hd : d ≤ b)
    (hsteady : t ≤ (b+d)*c) : t ≤ b*c + d*r := by
  obtain ⟨hr, _, hcap | hfull⟩ := h
  · rw [hcap, ← Nat.add_mul]
    exact hsteady
  · have h1 := Nat.mul_le_mul_right (c-r) hd
    have h2 := Nat.mul_le_mul_left d hq
    rw [Nat.mul_sub, Nat.mul_sub] at h1
    have h3 := Nat.mul_le_mul_left b hr
    have h4 := Nat.mul_le_mul_left d hr
    omega

theorem full_when_ceiling_suffices (b d t c q r : Nat) (h : Step b d t c q r)
    (hlimit : t ≤ b*c + d*q) : gap b d t q r = 0 := by
  obtain ⟨_, _, hcap | hfull⟩ := h
  · unfold gap
    rw [hcap]
    omega
  · simp [gap, hfull]

theorem no_second_or_later_gap (b d t c q r s : Nat)
    (step : Step b d t c q r) (next : Step b d t c r s)
    (hq : q ≤ c) (hd : d ≤ b) (hc : t ≤ (b+d)*c) :
    gap b d t r s = 0 :=
  full_when_ceiling_suffices _ _ _ _ _ _ next
    (next_ceiling_suffices_after_step _ _ _ _ _ _ step hq hd hc)

end CappedLaggedLevy
