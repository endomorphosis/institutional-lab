import Std

namespace PolicyHintObedience

-- Let a ≥ b ≥ 0 be the likelihood weights for correct and incorrect hints,
-- and x,y the signed mass-weighted gains at the two possible rival actions.
def obey (a b x y : Int) : Prop :=
  0 ≤ a * x + b * y ∧ 0 ≤ b * x + a * y

theorem uninformative_iff (b x y : Int) (hb : 0 < b) :
    obey b b x y ↔ 0 ≤ x + y := by
  unfold obey
  rw [← Int.mul_add]
  constructor
  · intro ⟨h, _⟩
    exact Int.nonneg_of_mul_nonneg_right h hb
  · intro h
    have h' := Int.mul_nonneg (Int.le_of_lt hb) h
    exact ⟨h', h'⟩

theorem full_reveal_iff (a x y : Int) (ha : 0 < a) :
    obey a 0 x y ↔ 0 ≤ x ∧ 0 ≤ y := by
  simp only [obey, Int.zero_mul, Int.add_zero, Int.zero_add]
  exact ⟨fun ⟨hx, hy⟩ => ⟨Int.nonneg_of_mul_nonneg_right hx ha,
      Int.nonneg_of_mul_nonneg_right hy ha⟩,
    fun ⟨hx, hy⟩ => ⟨Int.mul_nonneg (Int.le_of_lt ha) hx,
      Int.mul_nonneg (Int.le_of_lt ha) hy⟩⟩

-- Mixing a hint channel with its label-reversed channel cannot tighten it.
theorem garbling (a b x y c d : Int) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (h : obey a b x y) : obey (c*a+d*b) (c*b+d*a) x y := by
  unfold obey at *
  obtain ⟨h₁, h₂⟩ := h
  constructor
  · have h₃ := Int.add_nonneg (Int.mul_nonneg hc h₁) (Int.mul_nonneg hd h₂)
    simp only [Int.mul_add, Int.add_mul, Int.mul_assoc] at h₃ ⊢
    omega
  · have h₃ := Int.add_nonneg (Int.mul_nonneg hc h₂) (Int.mul_nonneg hd h₁)
    simp only [Int.mul_add, Int.add_mul, Int.mul_assoc] at h₃ ⊢
    omega

end PolicyHintObedience
