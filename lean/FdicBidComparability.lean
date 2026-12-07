import Std.Tactic

namespace FdicBidComparability

/-- g is the rival-minus-winner displayed discount; z is an assumed
    omitted relative term. Lower modeled cost corresponds to g+z<0. -/
theorem always_lower (g b : Int) (hb : 0 ≤ b) :
    (∀ z : Int, -b ≤ z → z ≤ b → g+z < 0) ↔ g+b < 0 := by
  constructor
  · intro h
    exact h b (by omega) (by omega)
  · intro h z _ hz
    omega

theorem can_be_lower (g b : Int) (hb : 0 ≤ b) :
    (∃ z : Int, -b ≤ z ∧ z ≤ b ∧ g+z < 0) ↔ g-b < 0 := by
  constructor
  · rintro ⟨z, hl, hu, hg⟩
    omega
  · intro h
    exact ⟨-b, by omega, by omega, by omega⟩

theorem can_tie (g b : Int) :
    (∃ z : Int, -b ≤ z ∧ z ≤ b ∧ g+z = 0) ↔ -b ≤ g ∧ g ≤ b := by
  constructor
  · rintro ⟨z, hl, hu, hg⟩
    omega
  · intro h
    exact ⟨-g, by omega, by omega, by omega⟩

theorem endpoint_lower_implications (g b z : Int) (hl : -b ≤ z) (hu : z ≤ b) :
    (g+b < 0 → g+z < 0) ∧ (g+z < 0 → g-b < 0) := by omega

theorem comparator_reversal_threshold (g z : Int) :
    (g+z < 0 ↔ z < -g) ∧ (g+z = 0 ↔ z = -g) := by omega

theorem strict_lower_not_inferred_at_tie (g b : Int) (h : g=b) :
    g-b = 0 ∧ ¬ g-b < 0 := by omega

end FdicBidComparability
