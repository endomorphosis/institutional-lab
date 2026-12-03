import Lean

/-! Integer-scaled arithmetic for three survey frequency bins. The theorems
concern admissible allocations, not any particular survey sample. -/
namespace HouseholdDayEnvelope

def score (x y z a b c : Int) : Int := x*a + y*b + z*c

/-- With equal total mass, favoring earlier bins in both cumulative shares
cannot increase a score whose per-bin day values are ordered. -/
theorem cumulative_order (x y z u v w a b c : Int)
    (hTotal : x + y + z = u + v + w)
    (hFirst : u ≤ x) (hSecond : u + v ≤ x + y)
    (hAB : a ≤ b) (hBC : b ≤ c) :
    score x y z a b c ≤ score u v w a b c := by
  have h₁ := Int.mul_nonneg (show 0 ≤ x - u by omega) (show 0 ≤ b - a by omega)
  have h₂ := Int.mul_nonneg (show 0 ≤ x + y - (u + v) by omega) (show 0 ≤ c - b by omega)
  have hSum : x + y - (u + v) = w - z := by omega
  have hConserve : (x + y + z) * b = (u + v + w) * b := congrArg (· * b) hTotal
  rw [hSum] at h₂
  simp only [Int.sub_mul, Int.mul_sub] at h₁ h₂
  simp only [Int.add_mul] at hConserve
  unfold score
  omega

/-- Splitting a fixed household cohort into event-day counts always puts its
total event-day count between the bin-endpoint totals. -/
theorem day_totals (x y z a b c : Int)
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (ha : 1 ≤ a ∧ a ≤ 7) (hb : 8 ≤ b ∧ b ≤ 14) (hc : 15 ≤ c ∧ c ≤ 30) :
    score x y z 1 8 15 ≤ score x y z a b c ∧
      score x y z a b c ≤ score x y z 7 14 30 := by
  have l₁ := Int.mul_le_mul_of_nonneg_left ha.1 hx
  have l₂ := Int.mul_le_mul_of_nonneg_left hb.1 hy
  have l₃ := Int.mul_le_mul_of_nonneg_left hc.1 hz
  have u₁ := Int.mul_le_mul_of_nonneg_left ha.2 hx
  have u₂ := Int.mul_le_mul_of_nonneg_left hb.2 hy
  have u₃ := Int.mul_le_mul_of_nonneg_left hc.2 hz
  unfold score
  omega

end HouseholdDayEnvelope
