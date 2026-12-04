import Std.Tactic

/-! Direction checks for rounded rates. Displayed values are integer
basis points; latent values here are expressed in half-basis-point units.
This is a deterministic display sensitivity, not a sampling interval. -/
namespace SnapFrameDirection

def compatible (displayed latent : Int) : Prop :=
  2 * displayed - 1 ≤ latent ∧ latent ≤ 2 * displayed + 1

theorem difference_bounds (old new a b : Int)
    (ha : compatible old a) (hb : compatible new b) :
    2 * (new - old) - 2 ≤ b - a ∧ b - a ≤ 2 * (new - old) + 2 := by
  unfold compatible at *
  omega

theorem robust_decline_iff (old new : Int) :
    (∀ a b, compatible old a → compatible new b → b < a) ↔ new - old < -1 := by
  constructor
  · intro h
    have hw := h (2 * old - 1) (2 * new + 1) (by unfold compatible; omega)
      (by unfold compatible; omega)
    omega
  · intro hd a b ha hb
    have h := difference_bounds old new a b ha hb
    omega

theorem robust_increase_iff (old new : Int) :
    (∀ a b, compatible old a → compatible new b → a < b) ↔ 1 < new - old := by
  constructor
  · intro h
    have hw := h (2 * old + 1) (2 * new - 1) (by unfold compatible; omega)
      (by unfold compatible; omega)
    omega
  · intro hd a b ha hb
    have h := difference_bounds old new a b ha hb
    omega

/-- If the two displayed contrasts are robustly opposed, then independently
perturbing all four displayed cells does not produce a common direction. -/
theorem opposed_frames (x₀ x₁ y₀ y₁ : Int)
    (hx : x₁ - x₀ < -1) (hy : 1 < y₁ - y₀)
    (a b c d : Int) (ha : compatible x₀ a) (hb : compatible x₁ b)
    (hc : compatible y₀ c) (hd : compatible y₁ d) :
    b < a ∧ c < d :=
  ⟨(robust_decline_iff x₀ x₁).2 hx a b ha hb,
   (robust_increase_iff y₀ y₁).2 hy c d hc hd⟩

end SnapFrameDirection
