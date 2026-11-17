import Std

namespace RosterEnvelope

/-- A completed eligible denominator cannot be positive if its maximum is zero. -/
theorem maximum_denominator_positive (n u m : Nat) (hm : m ≤ u)
    (hne : 0 < n + m) : 0 < n + u := by omega

/-- Cross-multiplied lower ratio bound. Natural counts include zero. -/
theorem lower_envelope (n u l x m y : Nat) (hl : l ≤ x) (hm : m ≤ u) :
    l * (n + m) ≤ (x + y) * (n + u) := by
  exact Nat.mul_le_mul (by omega) (by omega)

/-- Adding optional event cases cannot lower the endpoint upper envelope when
known event count h does not exceed known population n. -/
theorem upper_endpoint_monotone (n h m u : Nat) (hh : h ≤ n) (hm : m ≤ u) :
    (h + m) * (n + u) ≤ (h + u) * (n + m) := by
  have slack : u = m + (u - m) := by omega
  have bound := Nat.mul_le_mul_right (u - m) hh
  rw [slack]
  simp only [Nat.mul_add, Nat.add_mul]
  simp only [Nat.mul_comm, Nat.mul_left_comm, Nat.mul_assoc] at bound ⊢
  omega

/-- Cross-multiplied upper ratio bound for any eligible optional subset. -/
theorem upper_envelope (n u h x m y : Nat)
    (hx : x ≤ h) (hh : h ≤ n) (hy : y ≤ m) (hm : m ≤ u) :
    (x + y) * (n + u) ≤ (h + u) * (n + m) := by
  calc
    (x + y) * (n + u) ≤ (h + m) * (n + u) :=
      Nat.mul_le_mul_right (n + u) (Nat.add_le_add hx hy)
    _ ≤ (h + u) * (n + m) := upper_endpoint_monotone n h m u hh hm

/-- Both cleared inequalities hold for every count completion in the envelope.
To interpret ratios, additionally require n+m > 0; the first theorem then
establishes n+u > 0. This theorem itself performs no division. -/
theorem completion_envelope (n u l h x m y : Nat)
    (hl : l ≤ x) (hx : x ≤ h) (hh : h ≤ n) (hy : y ≤ m) (hm : m ≤ u) :
    l * (n + m) ≤ (x + y) * (n + u) ∧
    (x + y) * (n + u) ≤ (h + u) * (n + m) := by
  exact ⟨lower_envelope n u l x m y hl hm,
         upper_envelope n u h x m y hx hh hy hm⟩

end RosterEnvelope
